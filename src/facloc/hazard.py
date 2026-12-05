"""Seismic-hazard weighting of the synthetic "quake anywhere" scenarios.

Data: data/hazard_provinces.csv, built from the European Seismic Hazard Model 2020 (ESHM20,
Danciu et al. 2021, doi:10.12686/a15; NHESS 24:3049-3073, 2024) through the EFEHR hazard web
service (CC BY 4.0), one query per province centre. See data/SOURCES_hazard.md.
Values are for reference rock (Vs30 = 800 m/s), mean hazard over the logic tree.

Why weight scenarios at all: `synthetic_scenarios` puts one M7 quake on every province centre with
equal weight, i.e. a quake in Konya is as likely as one in Kocaeli. In the expected-cost criterion
the scenario weights are the scenario probabilities (two-stage stochastic programming, Rawls &
Turnquist 2010), so they should follow how often damaging shaking actually happens there.

Weighting methods (`hazard_weights`):
  "rate"    (default) pi_i proportional to lambda_i(a*), the annual rate at which PGA at province i
            exceeds a damaging threshold a* (default 0.2 g, about Modified Mercalli intensity VII:
            the Wald et al. 1999 regression Imm = 3.66 log10(PGA[cm/s2]) - 1.66 gives 0.24 g for
            VII and 0.13 g for VI). lambda = -ln(1 - PoE50) / 50 from the ESHM20
            hazard curve (Poisson assumption, as in the hazard model itself). This is the quantity a
            scenario-based risk study would use to weight scenario events
            (cf. Jayaram & Baker 2010).
  "power"   pi_i proportional to PGA475_i ** b. If hazard curves are locally linear in log-log
            space, lambda(a) = k0 * a**(-k) (Cornell et al. 2002), then for a fixed threshold a*
            lambda_i(a*) = (1/475) * (PGA475_i / a*)**k, i.e. pi_i ~ PGA475_i**k. So b = k (the
            hazard-curve slope, typically 2-4) approximates "rate"; b = 1 is a mild weighting.
  "uniform" all weights 1 (the original hazard-agnostic set).

Weights are normalised to mean 1, so sum(weights) = number of scenarios; robust.py normalises again.

Caveat: the hazard at a province centre measures how often that place shakes, not how often an M7
rupture is centred there. It is a defensible proxy, not a source model.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .data import DATA_DIR, Network, haversine_matrix
from .scenarios import K_FOOTPRINT, Scenario, load_catalogue, synthetic_scenarios

HAZARD_CSV = DATA_DIR / "hazard_provinces.csv"
INVESTIGATION_YEARS = 50.0
POE_475 = 0.10  # 10 % in 50 years  <=> return period 475 years
RATE_COLUMNS = {0.1: "rate_0p1g", 0.2: "rate_0p2g", 0.4: "rate_0p4g"}
METHODS = ("rate", "power", "uniform")


# ---------------------------------------------------------------- hazard-curve helpers
def annual_rate(poe, years: float = INVESTIGATION_YEARS):
    """Poisson: probability of exceedance in `years` -> mean annual exceedance rate."""
    poe = np.clip(np.asarray(poe, float), 0.0, 1 - 1e-15)
    return -np.log1p(-poe) / years


def return_period(poe, years: float = INVESTIGATION_YEARS):
    return 1.0 / annual_rate(poe, years)


def iml_at_poe(iml, poe, target: float = POE_475) -> float:
    """Ground-motion level whose exceedance probability equals `target` (log-log interpolation)."""
    iml, poe = np.asarray(iml, float), np.asarray(poe, float)
    ok = poe > 0
    iml, poe = iml[ok], poe[ok]
    if not (poe.min() <= target <= poe.max()):
        return float("nan")
    # poe decreases with iml; np.interp needs increasing x
    x, y = np.log(poe[::-1]), np.log(iml[::-1])
    return float(np.exp(np.interp(np.log(target), x, y)))


def poe_at_iml(iml, poe, level: float) -> float:
    """Exceedance probability of `level` (log-log interpolation)."""
    iml, poe = np.asarray(iml, float), np.asarray(poe, float)
    ok = poe > 0
    iml, poe = iml[ok], poe[ok]
    if not (iml.min() <= level <= iml.max()):
        return float("nan")
    return float(np.exp(np.interp(np.log(level), np.log(iml), np.log(poe))))


def curve_slope(iml, poe, target: float = POE_475) -> float:
    """Local log-log slope k of the annual-rate curve, lambda ~ a**(-k), around `target`."""
    iml, lam = np.asarray(iml, float), annual_rate(poe)
    ok = lam > 0
    iml, lam = iml[ok], lam[ok]
    lt = annual_rate(target)
    j = int(np.searchsorted(-lam, -lt))  # first point with lam < lt
    j = min(max(j, 1), len(lam) - 1)
    return float(-(np.log(lam[j]) - np.log(lam[j - 1])) / (np.log(iml[j]) - np.log(iml[j - 1])))


# ---------------------------------------------------------------- data access
def load_hazard(path: Path = HAZARD_CSV) -> pd.DataFrame:
    """Province hazard table (one row per province, see data/SOURCES_hazard.md)."""
    df = pd.read_csv(path)
    need = {"plate", "name", "lat", "lon", "pga475_g", "source"}
    missing = need - set(df.columns)
    if missing:
        raise ValueError(f"{path} lacks columns {sorted(missing)}")
    if df["pga475_g"].isna().any() or (df["pga475_g"] <= 0).any():
        raise ValueError(f"{path}: pga475_g must be positive for every province")
    return df


def hazard_vector(
    net: Network, column: str = "pga475_g", hz: pd.DataFrame | None = None
) -> np.ndarray:
    """Values of `column` in the order of net.names."""
    hz = load_hazard() if hz is None else hz
    s = hz.set_index("name")[column]
    missing = [n for n in net.names if n not in s.index]
    if missing:
        raise KeyError(f"no hazard value for {missing}")
    return s.loc[net.names].to_numpy(float)


# ---------------------------------------------------------------- weights and scenarios
def hazard_weights(
    net: Network,
    method: str = "rate",
    pga=None,
    b: float = 1.0,
    threshold_g: float = 0.2,
    hz: pd.DataFrame | None = None,
) -> np.ndarray:
    """Scenario weight per province (mean 1). `pga` overrides the PGA475 column (method="power")."""
    if method not in METHODS:
        raise ValueError(f"method must be one of {METHODS}, got {method!r}")
    if method == "uniform":
        w = np.ones(net.n)
    elif method == "power":
        a = hazard_vector(net, "pga475_g", hz) if pga is None else np.asarray(pga, float)
        if a.shape != (net.n,) or (a <= 0).any():
            raise ValueError("pga must be a positive vector with one value per province")
        w = a**b
    else:
        if pga is not None:
            raise ValueError(
                "method='rate' uses the hazard curves; pass pga only with method='power'"
            )
        col = RATE_COLUMNS.get(threshold_g)
        if col is None:
            raise ValueError(f"threshold_g must be one of {sorted(RATE_COLUMNS)}")
        w = hazard_vector(net, col, hz)
        if (w <= 0).any():
            raise ValueError(f"{col} has non-positive rates")
    return w / w.mean()


def hazard_weighted_synthetic(
    net: Network,
    mag: float = 7.0,
    pga=None,
    method: str = "rate",
    b: float = 1.0,
    threshold_g: float = 0.2,
    k: float = K_FOOTPRINT,
    hz: pd.DataFrame | None = None,
) -> list[Scenario]:
    """`synthetic_scenarios` (one M`mag` quake per province centre) with hazard-based weights."""
    w = hazard_weights(net, method, pga, b, threshold_g, hz)
    tag = {"rate": f"rate>{threshold_g:g}g", "power": f"pga^{b:g}", "uniform": "uniform"}[method]
    return [
        Scenario(f"{s.name}[{tag}]", s.affected, float(wi), s.year, s.mag)
        for s, wi in zip(synthetic_scenarios(net, mag, k), w, strict=False)
    ]


# ---------------------------------------------------------------- validation
def epicentre_provinces(net: Network, catalogue: pd.DataFrame | None = None) -> pd.DataFrame:
    """For each historical event, the province whose centre is nearest its largest shock."""
    cat = load_catalogue() if catalogue is None else catalogue
    rows = []
    for ev, g in cat.groupby("event", sort=False):
        r = g.loc[g["mag"].idxmax()]
        h = haversine_matrix(np.r_[net.lat, r.lat], np.r_[net.lon, r.lon])[: net.n, net.n]
        i = int(h.argmin())
        rows.append(
            dict(
                event=ev,
                mag=float(r.mag),
                lat=float(r.lat),
                lon=float(r.lon),
                province=net.names[i],
                idx=i,
                dist_km=float(h[i]),
            )
        )
    return pd.DataFrame(rows)


def validate_epicentres(
    net: Network,
    pga=None,
    catalogue: pd.DataFrame | None = None,
    n_perm: int = 20000,
    seed: int = 0,
) -> dict:
    """Do the historical epicentres fall in higher-hazard provinces than a random province?

    Statistic: mean PGA475 of the nearest province of each event (33 events).
    Baselines: (a) mean over the 81 provinces (each province equally likely),
               (b) population-weighted mean (quake where people live).
    p-values: share of random draws (33 provinces with replacement, uniform resp.
    population-proportional) whose mean PGA is >= the observed one.
    Not an independent test: ESHM20 itself was built from an earthquake catalogue that
    contains these events."""
    a = hazard_vector(net) if pga is None else np.asarray(pga, float)
    ep = epicentre_provinces(net, catalogue)
    obs = a[ep.idx.to_numpy()]
    m = len(obs)
    rng = np.random.default_rng(seed)
    pop = net.demand / net.demand.sum()
    draws_u = a[rng.integers(0, net.n, (n_perm, m))].mean(axis=1)
    draws_p = a[rng.choice(net.n, (n_perm, m), p=pop)].mean(axis=1)
    med = np.median(a)
    return dict(
        n_events=m,
        mean_pga_epicentral=float(obs.mean()),
        median_pga_epicentral=float(np.median(obs)),
        mean_pga_all_provinces=float(a.mean()),
        mean_pga_pop_weighted=float((a * pop).sum()),
        share_above_national_median=float((obs > med).mean()),
        n_distinct_provinces=int(ep.idx.nunique()),
        p_uniform=float(((draws_u >= obs.mean()).sum() + 1) / (n_perm + 1)),
        p_population=float(((draws_p >= obs.mean()).sum() + 1) / (n_perm + 1)),
        epicentres=ep.assign(pga475_g=obs),
    )
