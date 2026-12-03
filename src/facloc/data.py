"""Province data and distance matrices."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
DATA = DATA_DIR / "provinces.csv"

# Provinces declared disaster areas after the 6 February 2023 Kahramanmaraş earthquakes.
EARTHQUAKE_2023 = ("Kahramanmaraş", "Hatay", "Adıyaman", "Malatya", "Gaziantep", "Osmaniye",
                   "Kilis", "Diyarbakır", "Şanlıurfa", "Adana", "Elazığ")

ROAD_FACTOR = 1.3  # great-circle -> approximate road distance (circuity factor)


@dataclass(frozen=True)
class Network:
    names: list[str]
    lat: np.ndarray
    lon: np.ndarray
    demand: np.ndarray       # weights (population)
    dist: np.ndarray         # km; dist[i, j] = travel from depot j to province i, zero diagonal
    hours: np.ndarray | None = None   # driving time, same orientation as dist

    @property
    def n(self) -> int:
        return len(self.names)

    def index(self, name: str) -> int:
        return self.names.index(name)

    def subset(self, idx) -> Network:
        idx = list(idx)
        sub = np.ix_(idx, idx)
        return Network([self.names[i] for i in idx], self.lat[idx], self.lon[idx],
                       self.demand[idx], self.dist[sub],
                       None if self.hours is None else self.hours[sub])


def haversine_matrix(lat: np.ndarray, lon: np.ndarray) -> np.ndarray:
    la, lo = np.radians(lat)[:, None], np.radians(lon)[:, None]
    dlat, dlon = la - la.T, lo - lo.T
    a = np.sin(dlat / 2) ** 2 + np.cos(la) * np.cos(la.T) * np.sin(dlon / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def _road_matrix(fname: str, names: list[str]) -> np.ndarray:
    """OSRM table (rows = origin depot, cols = destination).

    Returns dist[i, j] = depot j to province i."""
    m = pd.read_csv(DATA_DIR / fname, index_col=0)
    return m.loc[names, names].to_numpy(float).T


def load_network(path: Path = DATA, distance: str = "road",
                 road_factor: float = ROAD_FACTOR) -> Network:
    """distance="road": OSRM driving distances (data/road_km.csv) and times (road_hours.csv).
    distance="haversine": great-circle distance x road_factor (the v1 approximation)."""
    df = pd.read_csv(path)
    names = df["name"].tolist()
    lat, lon = df["lat"].to_numpy(float), df["lon"].to_numpy(float)
    if distance == "road":
        dist, hours = _road_matrix("road_km.csv", names), _road_matrix("road_hours.csv", names)
    elif distance == "haversine":
        dist, hours = haversine_matrix(lat, lon) * road_factor, None
    else:
        raise ValueError(f"unknown distance {distance!r}")
    return Network(names, lat, lon, df["population"].to_numpy(float), dist, hours)


def load_afad_depots(active_regional_only: bool = True) -> list[str]:
    """AFAD regional logistics depots, read off the depot maps in AFAD's 2024 and 2025 annual
    activity reports (data/afad_depots_verified.csv, one source URL per row)."""
    df = pd.read_csv(DATA_DIR / "afad_depots_verified.csv")
    if active_regional_only:
        df = df[(df["type"] == "bölge lojistik deposu") & (df["status"] == "active")]
    return df["province"].tolist()
