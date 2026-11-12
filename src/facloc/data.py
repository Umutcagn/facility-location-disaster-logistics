"""Province data and distance matrix."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[2] / "data" / "provinces.csv"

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
    dist: np.ndarray         # km, symmetric, zero diagonal

    @property
    def n(self) -> int:
        return len(self.names)

    def index(self, name: str) -> int:
        return self.names.index(name)

    def subset(self, idx) -> "Network":
        idx = list(idx)
        return Network([self.names[i] for i in idx], self.lat[idx], self.lon[idx],
                       self.demand[idx], self.dist[np.ix_(idx, idx)])


def haversine_matrix(lat: np.ndarray, lon: np.ndarray) -> np.ndarray:
    la, lo = np.radians(lat)[:, None], np.radians(lon)[:, None]
    dlat, dlon = la - la.T, lo - lo.T
    a = np.sin(dlat / 2) ** 2 + np.cos(la) * np.cos(la.T) * np.sin(dlon / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def load_network(path: Path = DATA, road_factor: float = ROAD_FACTOR) -> Network:
    df = pd.read_csv(path)
    lat, lon = df["lat"].to_numpy(float), df["lon"].to_numpy(float)
    return Network(df["name"].tolist(), lat, lon, df["population"].to_numpy(float),
                   haversine_matrix(lat, lon) * road_factor)
