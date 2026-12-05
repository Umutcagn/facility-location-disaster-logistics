"""District (ilçe) level demand: 973 districts, served from depots at the 81 province centres.

Data (see data/SOURCES_districts.md):
- data/districts.csv: plate, province, district, lat, lon, population (TÜİK ADNKS 31.12.2025).
  Per-province sums equal data/provinces.csv exactly.
- data/road_district_km.csv / road_district_hours.csv: OSRM driving distance / time FROM each
  province centre (columns, in data/provinces.csv order) TO each district centre
  (rows, id "plate:district").

One district has no road connection: Adalar (İstanbul's Princes' Islands, 17,489 people).
Its row is NaN in the CSVs; by default the loader substitutes the row of the nearest
district that has road values (a ferry leg is not modelled).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from .data import DATA_DIR, load_network

DISTRICTS = DATA_DIR / "districts.csv"


@dataclass(frozen=True)
class DistrictNetwork:
    ids: list[str]  # "plate:district"
    province: np.ndarray  # province name of each district
    lat: np.ndarray
    lon: np.ndarray
    demand: np.ndarray  # population
    depots: list[str]  # candidate depot sites = province names (data/provinces.csv order)
    km: np.ndarray  # km[i, j] = road km from depot j to district i
    hours: np.ndarray  # same orientation, driving hours
    filled: tuple[str, ...]  # district ids whose unreachable row was substituted

    @property
    def n(self) -> int:
        return len(self.ids)

    def depot_index(self, name: str) -> int:
        return self.depots.index(name)


def load_districts(path: Path = DISTRICTS) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.insert(0, "id", df["plate"].astype(str) + ":" + df["district"])
    return df


def _haversine(lat1, lon1, lat2, lon2):
    la1, lo1, la2, lo2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def load_district_matrices(fill_unreachable: bool = True) -> DistrictNetwork:
    df = load_districts()
    provinces = pd.read_csv(DATA_DIR / "provinces.csv")["name"].tolist()
    km_df = pd.read_csv(DATA_DIR / "road_district_km.csv", index_col=0)
    hr_df = pd.read_csv(DATA_DIR / "road_district_hours.csv", index_col=0)
    ids = df["id"].tolist()
    km = km_df.loc[ids, provinces].to_numpy(float)
    hr = hr_df.loc[ids, provinces].to_numpy(float)
    lat, lon = df["lat"].to_numpy(float), df["lon"].to_numpy(float)
    filled = []
    if fill_unreachable:
        bad = np.where(np.isnan(km).any(axis=1) | np.isnan(hr).any(axis=1))[0]
        good = np.setdiff1d(np.arange(len(ids)), bad)
        for i in bad:
            j = good[np.argmin(_haversine(lat[i], lon[i], lat[good], lon[good]))]
            km[i], hr[i] = km[j], hr[j]
            filled.append(ids[i])
    return DistrictNetwork(
        ids,
        df["province"].to_numpy(),
        lat,
        lon,
        df["population"].to_numpy(float),
        provinces,
        km,
        hr,
        tuple(filled),
    )


@dataclass(frozen=True)
class DistrictResult:
    depots_lost: int
    avg_km: float  # population-weighted, all districts, nearest surviving depot
    avg_hours: float
    max_hours: float
    affected_pop: float
    affected_avg_km: float  # population-weighted over districts of affected provinces
    affected_avg_hours: float
    affected_pop_beyond_h: float
    affected_share_beyond_h: float


def _metrics(
    km: np.ndarray,
    hr: np.ndarray,
    w: np.ndarray,
    aff_mask: np.ndarray,
    open_idx: list[int],
    lost: int,
    hours: float,
) -> DistrictResult:
    if not open_idx:
        inf = float("inf")
        ap = float(w[aff_mask].sum())
        return DistrictResult(lost, inf, inf, inf, ap, inf, inf, ap, 1.0 if ap else 0.0)
    sub = km[:, open_idx]
    a = np.asarray(open_idx)[np.argmin(sub, axis=1)]  # nearest surviving depot by road km
    rows = np.arange(len(w))
    d, t = km[rows, a], hr[rows, a]
    out = dict(
        depots_lost=lost,
        avg_km=float(w @ d / w.sum()),
        avg_hours=float(w @ t / w.sum()),
        max_hours=float(t.max()),
    )
    if aff_mask.any():
        wa = w[aff_mask]
        beyond = float(wa[t[aff_mask] > hours].sum())
        out.update(
            affected_pop=float(wa.sum()),
            affected_avg_km=float(wa @ d[aff_mask] / wa.sum()),
            affected_avg_hours=float(wa @ t[aff_mask] / wa.sum()),
            affected_pop_beyond_h=beyond,
            affected_share_beyond_h=beyond / float(wa.sum()),
        )
    else:
        nan = float("nan")
        out.update(
            affected_pop=0.0,
            affected_avg_km=nan,
            affected_avg_hours=nan,
            affected_pop_beyond_h=0.0,
            affected_share_beyond_h=nan,
        )
    return DistrictResult(**out)


def _check_names(names, valid):
    unknown = [n for n in names if n not in valid]
    if unknown:
        raise ValueError(f"unknown province name(s): {unknown}")


def evaluate_districts(
    open_depot_names,
    affected_province_names=(),
    hours: float = 6.0,
    net: DistrictNetwork | None = None,
) -> DistrictResult:
    """Every district is served from its nearest (road km) open depot. Depots located in an affected
    province are lost. Normal-day metrics: call with no affected provinces."""
    net = load_district_matrices() if net is None else net
    _check_names(list(open_depot_names) + list(affected_province_names), net.depots)
    aff = set(affected_province_names)
    open_idx = [net.depot_index(n) for n in open_depot_names if n not in aff]
    lost = len(list(open_depot_names)) - len(open_idx)
    mask = np.isin(net.province, list(aff))
    return _metrics(net.km, net.hours, net.demand, mask, open_idx, lost, hours)


def evaluate_provinces(
    open_depot_names, affected_province_names=(), hours: float = 6.0, pnet=None
) -> DistrictResult:
    """The same metrics on the 81-province network (one point per province), for comparison."""
    pnet = load_network() if pnet is None else pnet
    _check_names(list(open_depot_names) + list(affected_province_names), pnet.names)
    aff = set(affected_province_names)
    open_idx = [pnet.index(n) for n in open_depot_names if n not in aff]
    lost = len(list(open_depot_names)) - len(open_idx)
    mask = np.isin(np.array(pnet.names), list(aff))
    return _metrics(pnet.dist, pnet.hours, pnet.demand, mask, open_idx, lost, hours)


def compare_levels(
    open_depot_names,
    affected_province_names=(),
    hours: float = 6.0,
    net: DistrictNetwork | None = None,
    pnet=None,
) -> pd.DataFrame:
    """Province-level vs district-level metrics for one depot set (rows = metrics)."""
    p = evaluate_provinces(open_depot_names, affected_province_names, hours, pnet)
    d = evaluate_districts(open_depot_names, affected_province_names, hours, net)
    df = pd.DataFrame(
        {"province_level": pd.Series(p.__dict__), "district_level": pd.Series(d.__dict__)}
    )
    df["change_pct"] = 100 * (df["district_level"] / df["province_level"] - 1)
    return df
