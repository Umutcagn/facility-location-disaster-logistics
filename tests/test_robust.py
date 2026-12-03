from itertools import combinations

import numpy as np
import pandas as pd
import pytest

from facloc import (
    EARTHQUAKE_2023,
    K_FOOTPRINT,
    Scenario,
    evaluate,
    footprint,
    historical_scenarios,
    jaccard,
    load_network,
    named_scenario,
    p_median,
    robust_local_search,
    robust_objective,
    robust_p_median,
    rupture_length_km,
    scenario_demand,
    synthetic_scenarios,
    weighted_distance,
)
from facloc.data import DATA_DIR
from facloc.scenarios import CALIBRATION_TRUTH, load_catalogue


@pytest.fixture(scope="module")
def net():
    return load_network()


@pytest.fixture(scope="module")
def small(net):
    names = ["İstanbul", "Ankara", "İzmir", "Bursa", "Antalya", "Konya", "Adana",
             "Gaziantep", "Hatay", "Diyarbakır", "Samsun", "Trabzon", "Erzurum", "Van"]
    idx = [net.index(n) for n in names]
    pos = {g: k for k, g in enumerate(idx)}
    scen = [Scenario(s.name, frozenset(pos[a] for a in s.affected if a in pos))
            for s in historical_scenarios(net)]
    return net.subset(idx), [s for s in scen if s.affected]


# --- data -------------------------------------------------------------------

def test_population_matches_tuik_totals():
    df = pd.read_csv(DATA_DIR / "provinces.csv")
    assert len(df) == 81 and df.plate.tolist() == list(range(1, 82))
    assert df.population.sum() == 86_092_168          # ADNKS 31.12.2025
    assert df.pop_2022.sum() == 85_279_553            # ADNKS 31.12.2022
    assert df.set_index("name").loc["İstanbul", "population"] == 15_754_053


def test_road_matrix_is_plausible(net):
    d, h = net.dist, net.hours
    assert d.shape == (81, 81) and np.allclose(np.diag(d), 0)
    ank, ist = net.index("Ankara"), net.index("İstanbul")
    assert 400 < d[ist, ank] < 480 and 4 < h[ist, ank] < 6
    off = ~np.eye(81, dtype=bool)
    great_circle = load_network(distance="haversine", road_factor=1.0).dist
    ratio = d[off] / great_circle[off]
    assert ratio.min() >= 1.0                          # road never shorter than straight line
    assert 1.2 < np.median(ratio) < 1.45


# --- scenarios ----------------------------------------------------------------

def test_rupture_length_regression():
    # Wells & Coppersmith (1994) strike-slip: M7 -> ~43 km, M7.8 -> ~167 km
    assert rupture_length_km(7.0) == pytest.approx(43.4, rel=0.02)
    assert rupture_length_km(7.8) == pytest.approx(167, rel=0.02)


def test_footprint_reproduces_official_lists(net):
    cat = load_catalogue()
    for ev, truth in CALIBRATION_TRUTH.items():
        g = cat[cat.event == ev]
        got = {net.names[i] for i in footprint(net, g.lat, g.lon, g.mag, K_FOOTPRINT)}
        assert jaccard(got, truth) >= 0.65, ev


def test_historical_scenarios(net):
    scen = historical_scenarios(net)
    assert len(scen) == load_catalogue().event.nunique()
    assert all(s.affected for s in scen)
    q = {s.name: s for s in scen}["2023-kahramanmaras"]
    assert net.index("Hatay") in q.affected and net.index("Kahramanmaraş") in q.affected


# --- models -------------------------------------------------------------------

@pytest.mark.parametrize("scope", ["all", "affected"])
@pytest.mark.parametrize("criterion", ["expected", "worst"])
@pytest.mark.parametrize("p", [2, 3, 4])
def test_milp_and_heuristic_match_brute_force(small, criterion, p, scope):
    sm, scen = small
    obj = lambda c: robust_objective(sm, c, scen, 0.5, criterion, scope=scope)  # noqa: E731
    best = min(obj(c) for c in combinations(range(sm.n), p))
    milp = robust_p_median(sm, p, scen, 0.5, criterion, scope=scope)
    heur = robust_local_search(sm, p, scen, 0.5, criterion, restarts=10, scope=scope)
    assert milp.status == "OPTIMAL"
    assert obj(milp.open) == pytest.approx(best, rel=1e-6)
    assert heur.objective == pytest.approx(best, rel=1e-6)


def test_synthetic_scenarios(net):
    syn = synthetic_scenarios(net, 7.0)
    assert len(syn) == net.n
    assert all(i in s.affected for i, s in enumerate(syn))
    assert np.mean([len(s.affected) for s in syn]) < np.mean(
        [len(s.affected) for s in synthetic_scenarios(net, 7.5)])


def test_scope_affected_demand(net):
    q = named_scenario(net, "2023", EARTHQUAKE_2023)
    w = scenario_demand(net, q, 3.0, "affected")
    aff = sorted(q.affected)
    assert w[aff] == pytest.approx(3.0 * net.demand[aff])
    assert w.sum() == pytest.approx(3.0 * net.demand[aff].sum())


def test_alpha_zero_is_p_median(small):
    sm, scen = small
    a = robust_local_search(sm, 3, scen, alpha=0.0, restarts=10)
    assert weighted_distance(sm, a.open) == pytest.approx(p_median(sm, 3).objective, rel=1e-6)


def test_fixed_and_forbidden(small):
    sm, scen = small
    ank, ist = sm.index("Ankara"), sm.index("İstanbul")
    s = robust_local_search(sm, 3, scen, fixed=[ank], forbidden=[ist], restarts=5)
    assert ank in s.open and ist not in s.open
    m = robust_p_median(sm, 3, scen, fixed=[ank], forbidden=[ist])
    assert ank in m.open and ist not in m.open


def test_evaluate_counts_lost_depots(net):
    q = named_scenario(net, "2023", EARTHQUAKE_2023)
    depots = [net.index(n) for n in ("Hatay", "Ankara", "İstanbul")]
    r = evaluate(net, depots, q)
    assert r.depots_lost == 1
    assert r.max_hours > 0 and r.avg_km_affected > 0
    lost_all = evaluate(net, [net.index("Hatay")], q)
    assert lost_all.avg_km == float("inf")
