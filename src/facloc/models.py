"""Classic discrete location models as MILPs (OR-Tools linear solver, SCIP backend).

* p-median   : minimise population-weighted distance.
* p-center   : minimise the maximum distance from any province to its depot.
* MCLP       : maximise population within a coverage radius (Church & ReVelle 1974).
* Two-scenario p-median: one set of depots must serve both normal operations and a
  disaster scenario in which depots inside the affected area are unusable and relief
  demand there is multiplied.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from ortools.linear_solver import pywraplp

from .data import Network


@dataclass
class Solution:
    model: str
    open: list[int]
    assign: np.ndarray         # assign[i] = depot index serving i (normal scenario)
    objective: float
    status: str

    def names(self, net: Network) -> list[str]:
        return [net.names[j] for j in self.open]


def _solver(time_limit: float):
    s = pywraplp.Solver.CreateSolver("SCIP") or pywraplp.Solver.CreateSolver("CBC")
    s.SetTimeLimit(int(time_limit * 1000))
    return s


def _status(code) -> str:
    names = {pywraplp.Solver.OPTIMAL: "OPTIMAL", pywraplp.Solver.FEASIBLE: "FEASIBLE"}
    return names.get(code, "FAILED")


def assign_nearest(net: Network, open_sites, dist: np.ndarray | None = None) -> np.ndarray:
    d = net.dist if dist is None else dist
    open_sites = list(open_sites)
    return np.array([open_sites[int(np.argmin(d[i, open_sites]))] for i in range(net.n)])


def weighted_distance(net: Network, open_sites, demand=None) -> float:
    w = net.demand if demand is None else demand
    a = assign_nearest(net, open_sites)
    return float(sum(w[i] * net.dist[i, a[i]] for i in range(net.n)))


def max_distance(net: Network, open_sites) -> float:
    a = assign_nearest(net, open_sites)
    return float(max(net.dist[i, a[i]] for i in range(net.n)))


def covered_population(net: Network, open_sites, radius: float) -> float:
    open_sites = list(open_sites)
    return float(sum(net.demand[i] for i in range(net.n)
                     if net.dist[i, open_sites].min() <= radius))


def p_median(net: Network, p: int, candidates=None, demand=None,
             time_limit: float = 60) -> Solution:
    n, w = net.n, (net.demand if demand is None else demand)
    cand = list(range(n)) if candidates is None else list(candidates)
    s = _solver(time_limit)
    y = {j: s.BoolVar(f"y{j}") for j in cand}
    x = {(i, j): s.NumVar(0, 1, f"x{i}_{j}") for i in range(n) for j in cand}
    for i in range(n):
        s.Add(sum(x[i, j] for j in cand) == 1)
        for j in cand:
            s.Add(x[i, j] <= y[j])
    s.Add(sum(y.values()) == p)
    s.Minimize(sum(w[i] * net.dist[i, j] * x[i, j] for i in range(n) for j in cand))
    st = _status(s.Solve())
    opened = [j for j in cand if y[j].solution_value() > 0.5]
    return Solution("p-median", opened, assign_nearest(net, opened), s.Objective().Value(), st)


def p_center(net: Network, p: int, candidates=None, time_limit: float = 60) -> Solution:
    n = net.n
    cand = list(range(n)) if candidates is None else list(candidates)
    s = _solver(time_limit)
    y = {j: s.BoolVar(f"y{j}") for j in cand}
    x = {(i, j): s.NumVar(0, 1, f"x{i}_{j}") for i in range(n) for j in cand}
    z = s.NumVar(0, float(net.dist.max()), "z")
    for i in range(n):
        s.Add(sum(x[i, j] for j in cand) == 1)
        s.Add(sum(net.dist[i, j] * x[i, j] for j in cand) <= z)
        for j in cand:
            s.Add(x[i, j] <= y[j])
    s.Add(sum(y.values()) == p)
    s.Minimize(z)
    st = _status(s.Solve())
    opened = [j for j in cand if y[j].solution_value() > 0.5]
    return Solution("p-center", opened, assign_nearest(net, opened), max_distance(net, opened), st)


def mclp(net: Network, p: int, radius: float, candidates=None, time_limit: float = 60) -> Solution:
    n = net.n
    cand = list(range(n)) if candidates is None else list(candidates)
    s = _solver(time_limit)
    y = {j: s.BoolVar(f"y{j}") for j in cand}
    c = [s.NumVar(0, 1, f"c{i}") for i in range(n)]
    for i in range(n):
        s.Add(c[i] <= sum(y[j] for j in cand if net.dist[i, j] <= radius))
    s.Add(sum(y.values()) == p)
    s.Maximize(sum(net.demand[i] * c[i] for i in range(n)))
    st = _status(s.Solve())
    opened = [j for j in cand if y[j].solution_value() > 0.5]
    return Solution(f"MCLP(R={radius:.0f})", opened, assign_nearest(net, opened),
                    s.Objective().Value(), st)


def scenario_p_median(net: Network, p: int, affected, surge: float = 3.0,
                      disaster_weight: float = 0.5, time_limit: float = 120) -> Solution:
    """Choose p depots minimising (1-a)*normal_cost + a*disaster_cost.

    In the disaster scenario depots located in `affected` provinces cannot be used, and
    demand in affected provinces is multiplied by `surge`. Assignments are scenario-specific.
    """
    n = net.n
    aff = set(affected)
    w_dis = np.array([net.demand[i] * (surge if i in aff else 1.0) for i in range(n)])
    usable = [j for j in range(n) if j not in aff]
    s = _solver(time_limit)
    y = {j: s.BoolVar(f"y{j}") for j in range(n)}
    x0 = {(i, j): s.NumVar(0, 1, "") for i in range(n) for j in range(n)}
    x1 = {(i, j): s.NumVar(0, 1, "") for i in range(n) for j in usable}
    for i in range(n):
        s.Add(sum(x0[i, j] for j in range(n)) == 1)
        s.Add(sum(x1[i, j] for j in usable) == 1)
        for j in range(n):
            s.Add(x0[i, j] <= y[j])
        for j in usable:
            s.Add(x1[i, j] <= y[j])
    s.Add(sum(y.values()) == p)
    normal = sum(net.demand[i] * net.dist[i, j] * x0[i, j] for i in range(n) for j in range(n))
    disaster = sum(w_dis[i] * net.dist[i, j] * x1[i, j] for i in range(n) for j in usable)
    s.Minimize((1 - disaster_weight) * normal + disaster_weight * disaster)
    st = _status(s.Solve())
    opened = [j for j in range(n) if y[j].solution_value() > 0.5]
    return Solution("scenario-p-median", opened, assign_nearest(net, opened),
                    s.Objective().Value(), st)


def disaster_cost(net: Network, open_sites, affected, surge: float = 3.0) -> tuple[float, float]:
    """(weighted distance, max distance) when depots in `affected` are lost and demand surges."""
    aff = set(affected)
    surviving = [j for j in open_sites if j not in aff]
    if not surviving:
        return float("inf"), float("inf")
    w = np.array([net.demand[i] * (surge if i in aff else 1.0) for i in range(net.n)])
    a = assign_nearest(net, surviving)
    return (float(sum(w[i] * net.dist[i, a[i]] for i in range(net.n))),
            float(max(net.dist[i, a[i]] for i in range(net.n))))
