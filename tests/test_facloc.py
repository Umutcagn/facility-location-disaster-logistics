from itertools import combinations

import numpy as np
import pytest

from facloc import (
    EARTHQUAKE_2023,
    covered_population,
    disaster_cost,
    haversine_matrix,
    load_network,
    map_svg,
    max_distance,
    mclp,
    p_center,
    p_median,
    scenario_p_median,
    weighted_distance,
)


@pytest.fixture(scope="module")
def net():
    return load_network()


@pytest.fixture(scope="module")
def small(net):
    names = ["İstanbul", "Ankara", "İzmir", "Bursa", "Antalya", "Konya", "Adana",
             "Gaziantep", "Hatay", "Diyarbakır", "Samsun", "Trabzon", "Erzurum", "Van"]
    return net.subset([net.index(n) for n in names])


def test_dataset(net):
    assert net.n == 81
    assert 84e6 < net.demand.sum() < 87e6
    assert all(n in net.names for n in EARTHQUAKE_2023)


def test_haversine_known_distance():
    # Ankara - İstanbul great-circle distance is ~350 km
    d = haversine_matrix(np.array([39.93, 41.01]), np.array([32.86, 28.98]))
    assert d[0, 1] == pytest.approx(350, abs=10)
    assert d[0, 0] == 0 and d[0, 1] == d[1, 0]


@pytest.mark.parametrize("p", [1, 2, 3])
def test_p_median_matches_brute_force(small, p):
    sol = p_median(small, p)
    best = min(weighted_distance(small, c) for c in combinations(range(small.n), p))
    assert sol.status == "OPTIMAL"
    assert sol.objective == pytest.approx(best, rel=1e-6)
    assert weighted_distance(small, sol.open) == pytest.approx(best, rel=1e-6)


def test_p_center_matches_brute_force(small):
    sol = p_center(small, 3)
    best = min(max_distance(small, c) for c in combinations(range(small.n), 3))
    assert sol.objective == pytest.approx(best, rel=1e-6)


def test_mclp_matches_brute_force(small):
    sol = mclp(small, 3, radius=300)
    best = max(covered_population(small, c, 300) for c in combinations(range(small.n), 3))
    assert sol.objective == pytest.approx(best, rel=1e-6)


def test_more_depots_never_hurt(small):
    costs = [p_median(small, p).objective for p in (1, 2, 3, 4)]
    assert costs == sorted(costs, reverse=True)


def test_scenario_weight_zero_equals_p_median(small):
    aff = [small.index("Hatay"), small.index("Gaziantep"), small.index("Adana")]
    a = scenario_p_median(small, 3, aff, disaster_weight=0.0)
    b = p_median(small, 3)
    assert weighted_distance(small, a.open) == pytest.approx(b.objective, rel=1e-6)


def test_scenario_model_is_more_resilient(small):
    aff = [small.index("Hatay"), small.index("Gaziantep"), small.index("Adana")]
    plain = p_median(small, 3)
    robust = scenario_p_median(small, 3, aff, disaster_weight=0.5)
    assert disaster_cost(small, robust.open, aff)[0] <= disaster_cost(small, plain.open, aff)[0]
    assert weighted_distance(small, robust.open) >= plain.objective - 1e-6


def test_disaster_cost_all_depots_lost(small):
    assert disaster_cost(small, [small.index("Hatay")], [small.index("Hatay")])[0] == float("inf")


def test_map_svg(small):
    sol = p_median(small, 2)
    svg = map_svg(small, sol.open, sol.assign, "test")
    assert svg.startswith("<svg") and svg.count("<circle") == small.n
