"""Earthquake disaster scenarios built from the historical catalogue (data/earthquakes.csv).

Footprint rule: a province is "affected" by an event if its centre lies within
    R(M) = K_FOOTPRINT * L(M)
of any of the event's epicentres, where L(M) = 10**(-3.55 + 0.74 M) km is the strike-slip
surface-rupture-length regression of Wells & Coppersmith (1994). The province whose centre
is nearest the epicentre is always affected. K_FOOTPRINT = 1.3 was calibrated against the two
events with official province lists (2023 Kahramanmaraş: 11 declared disaster provinces;
1999 İzmit: provinces with deaths, Bolu+Düzce as Düzce was part of Bolu at the time),
see step 1 of scripts/run_study.py and results/calibration.csv. This is a coarse proxy for a
damage footprint, not a seismic hazard model.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .data import DATA_DIR, EARTHQUAKE_2023, Network, haversine_matrix

K_FOOTPRINT = 1.3
SURGE = 3.0   # relief demand multiplier inside the affected area

CALIBRATION_TRUTH = {
    "2023-kahramanmaras": set(EARTHQUAKE_2023),
    "1999-izmit": {"Kocaeli", "Sakarya", "Yalova", "İstanbul", "Bolu", "Düzce", "Bursa",
                   "Eskişehir", "Zonguldak", "Tekirdağ"},
}


@dataclass(frozen=True)
class Scenario:
    name: str
    affected: frozenset = field(default_factory=frozenset)  # province indices
    weight: float = 1.0
    year: int | None = None
    mag: float | None = None


def rupture_length_km(mag) -> np.ndarray:
    return 10 ** (-3.55 + 0.74 * np.asarray(mag, float))


def load_catalogue() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "earthquakes.csv")


def footprint(net: Network, lat, lon, mag, k: float = K_FOOTPRINT) -> frozenset:
    lat, lon, mag = map(np.atleast_1d, (lat, lon, mag))
    h = haversine_matrix(np.r_[net.lat, lat], np.r_[net.lon, lon])[:net.n, net.n:]
    hit = (h <= k * rupture_length_km(mag)[None, :]).any(axis=1)
    hit[int(h.min(axis=1).argmin())] = True
    return frozenset(np.flatnonzero(hit).tolist())


def historical_scenarios(net: Network, k: float = K_FOOTPRINT,
                         catalogue: pd.DataFrame | None = None) -> list[Scenario]:
    """One equally weighted scenario per historical event (multi-shock events are merged)."""
    cat = load_catalogue() if catalogue is None else catalogue
    out = []
    for ev, g in cat.groupby("event", sort=False):
        out.append(Scenario(ev, footprint(net, g.lat, g.lon, g.mag, k), 1.0,
                            int(str(g.date.iloc[0])[:4]), float(g.mag.max())))
    return out


def synthetic_scenarios(net: Network, mag: float = 7.0, k: float = K_FOOTPRINT) -> list[Scenario]:
    """Hazard-agnostic set: one equally weighted earthquake of magnitude `mag` centred on every
    province centre. Uses no historical event, so the historical catalogue stays a clean test
    set."""
    return [Scenario(f"synthetic-{net.names[i]}", footprint(net, net.lat[i], net.lon[i], mag, k),
                     1.0, None, mag) for i in range(net.n)]


def named_scenario(net: Network, name: str, provinces) -> Scenario:
    return Scenario(name, frozenset(net.index(p) for p in provinces))


def jaccard(a, b) -> float:
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if a | b else 1.0
