import numpy as np
import pandas as pd
import pytest

from facloc.data import DATA_DIR, EARTHQUAKE_2023, load_network
from facloc.districts import (
    compare_levels,
    evaluate_districts,
    evaluate_provinces,
    load_district_matrices,
    load_districts,
)

PMEDIAN = ["Adana", "Ankara", "Diyarbakır", "İstanbul", "İzmir"]


@pytest.fixture(scope="module")
def net():
    return load_district_matrices()


@pytest.fixture(scope="module")
def pnet():
    return load_network()


def test_districts_table():
    df = load_districts()
    prov = pd.read_csv(DATA_DIR / "provinces.csv")
    assert len(df) == 973
    assert df["id"].is_unique
    assert set(df["province"]) == set(prov["name"])
    # per-province sums equal the TÜİK 2025 province totals exactly
    sums = df.groupby("province")["population"].sum()
    assert (sums.reindex(prov["name"]).to_numpy() == prov["population"].to_numpy()).all()
    assert df["population"].sum() == 86_092_168
    assert df["lat"].between(35.8, 42.2).all() and df["lon"].between(25.5, 44.9).all()
    assert not df.duplicated(["lat", "lon"]).any()


def test_districts_near_their_province_centre():
    df = load_districts()
    prov = pd.read_csv(DATA_DIR / "provinces.csv").set_index("name")
    la1, lo1 = np.radians(df["lat"]), np.radians(df["lon"])
    la2, lo2 = (
        np.radians(prov.loc[df["province"], "lat"].to_numpy()),
        np.radians(prov.loc[df["province"], "lon"].to_numpy()),
    )
    a = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    km = 2 * 6371 * np.arcsin(np.sqrt(a))
    assert km.max() < 200


def test_matrices(net):
    assert net.km.shape == (973, 81) and net.hours.shape == (973, 81)
    assert np.isfinite(net.km).all() and np.isfinite(net.hours).all()
    assert net.filled == ("34:Adalar",)  # islands: no road connection
    raw = pd.read_csv(DATA_DIR / "road_district_km.csv", index_col=0)
    assert int(raw.isna().any(axis=1).sum()) == 1
    # the central district of a province is close to its own province centre
    for did, prov in [("6:Çankaya", "Ankara"), ("34:Fatih", "İstanbul"), ("35:Konak", "İzmir")]:
        assert net.km[net.ids.index(did), net.depot_index(prov)] < 15
    # speeds are plausible
    ok = net.km > 50
    v = net.km[ok] / net.hours[ok]
    assert 40 < np.median(v) < 110


def test_district_vs_province_matrix_consistent(net, pnet):
    # a central district should see roughly the same distance to other depots as its province point
    i = net.ids.index("6:Çankaya")
    for dep in ["İstanbul", "İzmir", "Adana"]:
        a = net.km[i, net.depot_index(dep)]
        b = pnet.dist[pnet.index("Ankara"), pnet.index(dep)]
        assert abs(a - b) / b < 0.05


def test_evaluate_matches_brute_force(net):
    r = evaluate_districts(PMEDIAN, net=net)
    idx = [net.depot_index(n) for n in PMEDIAN]
    d = net.km[:, idx].min(axis=1)
    assert r.avg_km == pytest.approx(net.demand @ d / net.demand.sum())
    assert r.depots_lost == 0 and r.affected_pop == 0
    # district view adds intra-province travel -> never below the province-level figure here
    assert r.avg_km > evaluate_provinces(PMEDIAN).avg_km


def test_disaster_loses_depots(net):
    r = evaluate_districts(PMEDIAN, EARTHQUAKE_2023, hours=6.0, net=net)
    assert r.depots_lost == 2  # Adana and Diyarbakır
    assert r.affected_pop == pytest.approx(
        pd.read_csv(DATA_DIR / "provinces.csv")
        .set_index("name")
        .loc[list(EARTHQUAKE_2023), "population"]
        .sum()
    )
    assert 0 <= r.affected_pop_beyond_h <= r.affected_pop
    r_loose = evaluate_districts(PMEDIAN, EARTHQUAKE_2023, hours=24.0, net=net)
    assert r_loose.affected_pop_beyond_h == 0
    all_lost = evaluate_districts(["Hatay"], ["Hatay"], net=net)
    assert all_lost.depots_lost == 1 and all_lost.avg_km == float("inf")


def test_compare_levels(net, pnet):
    df = compare_levels(PMEDIAN, net=net, pnet=pnet)
    assert df.loc["avg_km", "province_level"] == pytest.approx(161.1, abs=0.5)  # README figure
    assert {"province_level", "district_level", "change_pct"} <= set(df.columns)


def test_unknown_name(net):
    with pytest.raises(ValueError):
        evaluate_districts(["Atlantis"], net=net)
