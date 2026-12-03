import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pytest

from facloc import (EARTHQUAKE_2023, Scenario, evaluate, historical_scenarios, load_network,
                    named_scenario, robust_objective, synthetic_scenarios)
from facloc.extensions import (brute_force_relocation, degraded_hours, evaluate_degraded,
                               expand_network, marginal_value_curve, plan_metrics, relocate,
                               supply_feasibility)

NAMES = ["İstanbul", "Ankara", "İzmir", "Bursa", "Antalya", "Konya", "Adana",
         "Gaziantep", "Hatay", "Diyarbakır", "Samsun", "Trabzon", "Erzurum", "Van"]


@pytest.fixture(scope="module")
def net():
    return load_network()


@pytest.fixture(scope="module")
def small(net):
    idx = [net.index(n) for n in NAMES]
    pos = {g: k for k, g in enumerate(idx)}
    scen = [Scenario(s.name, frozenset(pos[a] for a in s.affected if a in pos))
            for s in historical_scenarios(net)]
    return net.subset(idx), [s for s in scen if s.affected]


@pytest.fixture(scope="module")
def q2023(net):
    return named_scenario(net, "2023", EARTHQUAKE_2023)


PM5 = ["Adana", "Ankara", "Diyarbakır", "İstanbul", "İzmir"]


# --- expansion / relocation -------------------------------------------------------------

def test_expansion_k0_returns_existing(small):
    sn, sc = small
    r = expand_network(sn, [0, 5], 0, sc)
    assert r.open == [0, 5] and r.added == [] and r.closed == []


@pytest.mark.parametrize("criterion", ["expected", "worst"])
def test_expansion_matches_brute_force(small, criterion):
    sn, sc = small
    existing = [1, 6]
    r = expand_network(sn, existing, 2, sc, criterion=criterion, restarts=15)
    free = [j for j in range(sn.n) if j not in existing]
    best = min(robust_objective(sn, existing + list(c), sc, 0.5, criterion, scope="affected")
               for c in combinations(free, 2))
    assert set(existing) <= set(r.open) and len(r.open) == 4
    assert r.objective == pytest.approx(best, rel=1e-9)


def test_marginal_curve_monotone(small):
    sn, sc = small
    df = marginal_value_curve(sn, [1, 6], 3, sc, criterion="expected", restarts=10)
    assert list(df.k) == [0, 1, 2, 3]
    assert (np.diff(df.objective) <= 1e-9).all()      # extra depots never hurt the objective


@pytest.mark.parametrize("criterion", ["expected", "worst"])
def test_relocation_never_worse_and_matches_brute_force(small, criterion):
    sn, sc = small
    existing = [1, 5, 9]
    rr = relocate(sn, existing, 2, sc, criterion=criterion, restarts=8)
    base = rr["by_moves"][0]
    assert base.open == existing
    assert rr["best"].objective <= base.objective + 1e-12
    for m, r in enumerate(rr["by_moves"]):
        assert len(r.open) == len(existing) and len(r.closed) == m == len(r.added)
        assert set(r.closed) <= set(existing) and not set(r.added) & set(existing)
    for m in (1, 2):
        bf = brute_force_relocation(sn, existing, m, sc, criterion=criterion)
        assert rr["by_moves"][m].objective == pytest.approx(bf.objective, rel=1e-9)


def test_plan_metrics_consistent(small):
    sn, sc = small
    obj, normal, dis = plan_metrics(sn, [0, 6, 12], sc, 0.3, "expected")
    assert obj == pytest.approx(0.7 * normal + 0.3 * dis)
    assert obj == pytest.approx(robust_objective(sn, [0, 6, 12], sc, 0.3, "expected", scope="affected"))


# --- degraded roads ---------------------------------------------------------------------

def test_degraded_hours_not_below_normal(net, q2023):
    for fi, fb in ((1.0, 1.0), (1.5, 1.0), (2.0, 1.2), (3.0, 1.5)):
        H = degraded_hours(net, q2023, fi, fb)
        assert (H >= net.hours - 1e-9).all()
    assert np.allclose(degraded_hours(net, q2023, 1.0, 1.0), net.hours)


def test_degraded_only_touches_affected_trips(net, q2023):
    H = degraded_hours(net, q2023, 2.0, 1.5)
    aff = np.zeros(net.n, bool)
    aff[list(q2023.affected)] = True
    untouched = ~(aff[:, None] | aff[None, :])
    assert np.allclose(H[untouched], net.hours[untouched])


def test_evaluate_degraded_matches_normal(net):
    o = [net.index(n) for n in PM5]
    for s in historical_scenarios(net)[:10]:
        r = evaluate_degraded(net, o, s, 1.0, 1.0, thresholds=(6.0,))
        e = evaluate(net, o, s, hours=6.0)
        assert r.depots_lost == e.depots_lost
        assert r.beyond_degraded[6.0] == pytest.approx(r.beyond_normal[6.0])
        rd = evaluate_degraded(net, o, s, 2.0, 1.2)
        assert all(rd.beyond_degraded[h] >= rd.beyond_normal[h] for h in rd.beyond_normal)
        assert rd.mean_hours_degraded >= rd.mean_hours_normal - 1e-9


# --- supply feasibility LP --------------------------------------------------------------

def test_feasibility_share_bounds_and_full_coverage(net, q2023):
    o = [net.index(n) for n in PM5]
    r = supply_feasibility(net, o, q2023, stock_per_depot=1e4)
    assert 0.0 <= r.covered_share <= 1.0
    assert (r.by_province.delivered <= r.by_province.demand + 1e-6).all()
    assert r.delivered <= r.stock_available + 1e-6
    big = supply_feasibility(net, o, q2023, stock_per_depot=1e9, hours_limit=1e4,
                             truck_capacity=None)
    assert big.covered_share == pytest.approx(1.0)
    assert big.min_province_share == pytest.approx(1.0)


def test_feasibility_monotone_in_stock_and_time(net, q2023):
    o = [net.index(n) for n in ["Adıyaman", "Afyonkarahisar", "İstanbul", "Muş", "Tokat"]]
    prev = -1
    for s in (1e3, 1e4, 1e5, 1e6):
        c = supply_feasibility(net, o, q2023, stock_per_depot=s).covered_share
        assert c >= prev - 1e-9
        prev = c
    prev = -1
    for h in (12, 24, 48, 72):
        c = supply_feasibility(net, o, q2023, stock_per_depot=1e5, hours_limit=h).covered_share
        assert c >= prev - 1e-9
        prev = c


def test_feasibility_stock_bound_exact(net, q2023):
    """Unlimited fleet and time: delivered = min(total surviving stock, demand)."""
    o = [net.index(n) for n in PM5]
    r = supply_feasibility(net, o, q2023, stock_per_depot=5e4, hours_limit=1e4,
                           truck_capacity=None)
    assert r.delivered == pytest.approx(min(r.stock_available, r.demand), rel=1e-6)
    assert len(r.surviving) == 3          # Adana and Diyarbakır are in the 2023 area


def test_feasibility_equity_levels_shares(net, q2023):
    o = [net.index(n) for n in PM5]
    eq = supply_feasibility(net, o, q2023, stock_per_depot=2e4, objective="equity")
    cov = supply_feasibility(net, o, q2023, stock_per_depot=2e4, objective="coverage")
    assert eq.min_province_share > 0
    assert eq.min_province_share >= cov.min_province_share - 1e-9
    assert eq.covered_share <= cov.covered_share + 1e-9
