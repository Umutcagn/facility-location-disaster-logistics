import numpy as np
import pandas as pd
import pytest

from facloc import load_network, synthetic_scenarios
from facloc.hazard import (
    METHODS,
    annual_rate,
    curve_slope,
    epicentre_provinces,
    hazard_vector,
    hazard_weighted_synthetic,
    hazard_weights,
    iml_at_poe,
    load_hazard,
    poe_at_iml,
    return_period,
    validate_epicentres,
)


@pytest.fixture(scope="module")
def net():
    return load_network(distance="haversine")


@pytest.fixture(scope="module")
def hz():
    return load_hazard()


def _power_curve(k=3.0, a475=0.3):
    """Synthetic hazard curve lambda(a) = (1/475) (a/a475)^-k, expressed as PoE in 50 years."""
    iml = np.geomspace(0.01, 3.0, 40)
    lam = (1 / 475) * (iml / a475) ** (-k)
    return iml, 1 - np.exp(-50 * lam)


def test_return_period_475():
    assert return_period(0.10) == pytest.approx(474.6, abs=0.1)
    assert return_period(0.02) == pytest.approx(2475, abs=1)
    assert annual_rate(0.0) == 0.0


def test_curve_helpers_recover_power_law():
    iml, poe = _power_curve(k=3.0, a475=0.3)
    assert iml_at_poe(iml, poe, 1 - np.exp(-50 / 475)) == pytest.approx(0.3, rel=1e-3)
    assert curve_slope(iml, poe, 0.10) == pytest.approx(3.0, rel=1e-3)
    p = poe_at_iml(iml, poe, 0.3)
    assert annual_rate(p) == pytest.approx(1 / 475, rel=1e-3)
    assert np.isnan(iml_at_poe(iml, poe, 1e-12))  # outside the curve


def test_hazard_table_complete(net, hz):
    assert len(hz) == 81 and hz["name"].is_unique
    assert set(hz["name"]) == set(net.names)
    a = hazard_vector(net, hz=hz)
    assert (a > 0.01).all() and (a < 2.0).all()  # plausible PGA in g
    # the point map service and our curve interpolation agree
    assert np.allclose(hz["pga475_g"], hz["pga475_curve_g"], rtol=0.07)
    # 2475-year motion exceeds 475-year motion; rates fall with the threshold
    assert (hz["pga2475_g"] > hz["pga475_g"]).all()
    assert (hz["rate_0p1g"] >= hz["rate_0p2g"]).all() and (hz["rate_0p2g"] >= hz["rate_0p4g"]).all()


def test_known_hazard_ordering(net, hz):
    """Sanity: North Anatolian Fault provinces have higher hazard than the central plateau."""
    a = dict(zip(net.names, hazard_vector(net, hz=hz), strict=False))
    assert a["Düzce"] > a["Konya"] and a["Sakarya"] > a["Karaman"]
    assert a["Erzincan"] > a["Ankara"]


@pytest.mark.parametrize("method", METHODS)
def test_weights_normalised(net, hz, method):
    w = hazard_weights(net, method, hz=hz)
    assert w.shape == (net.n,) and (w > 0).all()
    assert w.mean() == pytest.approx(1.0)


def test_power_weights_formula(net):
    pga = np.linspace(0.1, 0.5, net.n)
    w = hazard_weights(net, "power", pga=pga, b=2.0)
    assert w[-1] / w[0] == pytest.approx(25.0)
    with pytest.raises(ValueError):
        hazard_weights(net, "power", pga=-pga)
    with pytest.raises(ValueError):
        hazard_weights(net, "rate", pga=pga)
    with pytest.raises(ValueError):
        hazard_weights(net, "bogus")


def test_weighted_scenarios_keep_footprints(net, hz):
    base = synthetic_scenarios(net)
    sc = hazard_weighted_synthetic(net, hz=hz)
    assert len(sc) == len(base)
    assert all(a.affected == b.affected and a.mag == b.mag for a, b in zip(sc, base, strict=False))
    assert sum(s.weight for s in sc) == pytest.approx(net.n)
    uni = hazard_weighted_synthetic(net, method="uniform", hz=hz)
    assert all(s.weight == pytest.approx(1.0) for s in uni)


def test_validation_runs(net, hz):
    ep = epicentre_provinces(net)
    assert len(ep) == 33 and (ep.dist_km < 200).all()
    v = validate_epicentres(net, n_perm=2000)
    assert v["n_events"] == 33
    assert 0 < v["p_uniform"] <= 1 and 0 < v["p_population"] <= 1
    # with a flat hazard map the epicentres cannot look special
    flat = validate_epicentres(net, pga=np.full(net.n, 0.3), n_perm=500)
    assert flat["p_uniform"] == pytest.approx(1.0)


def test_load_hazard_rejects_bad_file(tmp_path):
    p = tmp_path / "h.csv"
    pd.DataFrame(
        dict(plate=[1], name=["X"], lat=[0], lon=[0], pga475_g=[0.0], source=["s"])
    ).to_csv(p)
    with pytest.raises(ValueError):
        load_hazard(p)
