"""Scenario-robust p-median (HiGHS via scipy.optimize.milp) and scenario evaluation.

One depot set y must serve a normal-operations scenario and a set of disaster scenarios.
In disaster scenario s, depots inside the affected area are lost and demand there is
multiplied by `surge`; every province is re-assigned to its nearest surviving depot.
Each scenario cost is expressed as average km per unit of (surged) demand, so scenarios
of different size are comparable.

    criterion="expected":  min (1-a) * normal + a * sum_s pi_s * cost_s
    criterion="worst":     min (1-a) * normal + a * max_s cost_s

The expected-value version is the deterministic equivalent of a two-stage stochastic
p-median (first stage: locations; second stage: scenario-specific assignment), cf.
Rawls & Turnquist (2010) and Döyen et al. (2012); the loss of depots follows the
facility-disruption idea of Snyder & Daskin (2005).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

from .data import Network
from .models import Solution, assign_nearest
from .scenarios import SURGE, Scenario


def scenario_demand(net: Network, scen: Scenario, surge: float = SURGE,
                    scope: str = "all") -> np.ndarray:
    """Relief demand in a disaster scenario.

    scope="all":      every province, affected ones multiplied by `surge` (system-wide cost).
    scope="affected": only the affected provinces (how far relief travels to the victims)."""
    if scope not in ("all", "affected"):
        raise ValueError(scope)
    w = net.demand.copy()
    if scen.affected:
        w[list(scen.affected)] *= surge
        if scope == "affected":
            mask = np.zeros(net.n, bool)
            mask[list(scen.affected)] = True
            w[~mask] = 0.0
    return w


def robust_p_median(net: Network, p: int, scenarios: list[Scenario], alpha: float = 0.5,
                    criterion: str = "expected", surge: float = SURGE, fixed=(), forbidden=(),
                    time_limit: float = 600, gap: float = 1e-6, scope: str = "all") -> Solution:
    n = net.n
    scen = [Scenario("normal")] + list(scenarios)
    tot = sum(s.weight for s in scenarios) or 1.0
    coef_w = [1 - alpha] + [alpha * s.weight / tot for s in scenarios]

    rows, cols, vals = [], [], []
    nvar = n                                    # y_0..y_{n-1}
    r = 0
    blocks = []
    for k, s in enumerate(scen):
        usable = [j for j in range(n) if j not in s.affected] if k else list(range(n))
        w = scenario_demand(net, s, surge, scope) if k else net.demand
        W = w.sum()
        idx = {}
        for i in range(n):
            for j in usable:
                idx[i, j] = nvar
                nvar += 1
        blocks.append((usable, w / W, idx))
    z = None
    if criterion == "worst":
        z, nvar = nvar, nvar + 1
    elif criterion != "expected":
        raise ValueError(criterion)

    c = np.zeros(nvar)
    for k, (_usable, wn, idx) in enumerate(blocks):
        weight = coef_w[k] if (criterion == "expected" or k == 0) else 0.0
        for (i, j), v in idx.items():
            c[v] = weight * wn[i] * net.dist[i, j]
    if z is not None:
        c[z] = alpha

    b_lo, b_hi = [], []
    # sum_j y_j = p
    rows += [r] * n
    cols += list(range(n))
    vals += [1.0] * n
    b_lo.append(p)
    b_hi.append(p)
    r += 1
    for k, (usable, wn, idx) in enumerate(blocks):
        for i in range(n):                      # each province assigned once
            for j in usable:
                rows.append(r)
                cols.append(idx[i, j])
                vals.append(1.0)
            b_lo.append(1)
            b_hi.append(1)
            r += 1
        for (_i, j), v in idx.items():          # x_ij <= y_j
            rows += [r, r]
            cols += [v, j]
            vals += [1.0, -1.0]
            b_lo.append(-np.inf)
            b_hi.append(0)
            r += 1
        if z is not None and k > 0:             # cost_s <= z
            for (i, j), v in idx.items():
                rows.append(r)
                cols.append(v)
                vals.append(wn[i] * net.dist[i, j])
            rows.append(r)
            cols.append(z)
            vals.append(-1.0)
            b_lo.append(-np.inf)
            b_hi.append(0)
            r += 1

    A = coo_matrix((vals, (rows, cols)), shape=(r, nvar)).tocsr()
    lb, ub = np.zeros(nvar), np.ones(nvar)
    lb[list(fixed)] = 1
    ub[list(forbidden)] = 0
    if z is not None:
        ub[z] = np.inf
    integrality = np.zeros(nvar)
    integrality[:n] = 1
    res = milp(c, constraints=LinearConstraint(A, b_lo, b_hi), integrality=integrality,
               bounds=Bounds(lb, ub),
               options={"time_limit": time_limit, "mip_rel_gap": gap, "disp": False})
    if res.x is None:
        raise RuntimeError(f"no solution: {res.message}")
    opened = [j for j in range(n) if res.x[j] > 0.5]
    status = "OPTIMAL" if res.status == 0 else "FEASIBLE"
    name = f"robust-{criterion}(a={alpha:g})"
    return Solution(name, opened, assign_nearest(net, opened), float(res.fun), status)


class _Objective:
    """Vectorised robust objective for many candidate depot sets at once."""

    def __init__(self, net: Network, scenarios: list[Scenario], alpha: float, criterion: str,
                 surge: float, scope: str = "all"):
        if criterion not in ("expected", "worst"):
            raise ValueError(criterion)
        self.d = net.dist
        scen = [Scenario("normal")] + list(scenarios)
        w = np.array([scenario_demand(net, s, surge, scope if k else "all")
                      for k, s in enumerate(scen)])
        self.w = w / w.sum(axis=1, keepdims=True)                # (S+1, n)
        self.lost = np.zeros((len(scen), net.n), bool)            # lost[s, j]
        for k, s in enumerate(scen):
            self.lost[k, list(s.affected)] = True
        self.lost[0] = False
        tot = sum(s.weight for s in scenarios) or 1.0
        self.pi = np.array([s.weight / tot for s in scenarios])
        self.alpha, self.criterion = alpha, criterion

    def __call__(self, sets: np.ndarray) -> np.ndarray:
        """sets: (m, p) int array of depot indices -> (m,) objective values."""
        step = max(1, 4_000_000 // (self.w.size * sets.shape[1]))
        if len(sets) > step:
            return np.concatenate([self(sets[k:k + step]) for k in range(0, len(sets), step)])
        dsub = self.d[:, sets].transpose(1, 0, 2)                 # (m, n, p)
        lost = self.lost[:, sets].transpose(1, 0, 2)              # (m, S+1, p)
        dd = np.where(lost[:, :, None, :], np.inf, dsub[:, None, :, :])  # (m, S+1, n, p)
        with np.errstate(invalid="ignore"):                       # inf * 0 when all depots lost
            cost = (dd.min(axis=3) * self.w[None]).sum(axis=2)   # (m, S+1)
        cost = np.nan_to_num(cost, nan=np.inf, posinf=1e12)
        dis = cost[:, 1:] @ self.pi if self.criterion == "expected" else cost[:, 1:].max(axis=1)
        return (1 - self.alpha) * cost[:, 0] + self.alpha * dis


def robust_local_search(net: Network, p: int, scenarios: list[Scenario], alpha: float = 0.5,
                        criterion: str = "expected", surge: float = SURGE, fixed=(),
                        forbidden=(), restarts: int = 50, seed: int = 0,
                        scope: str = "all") -> Solution:
    """Best-improvement vertex substitution (Teitz & Bart 1968) from random starts.

    Heuristic: no optimality proof. tests/ checks it against brute force and the MILP."""
    f = _Objective(net, scenarios, alpha, criterion, surge, scope)
    fixed, forbidden = list(fixed), set(forbidden)
    free = np.array([j for j in range(net.n) if j not in forbidden and j not in fixed])
    rng = np.random.default_rng(seed)
    best_set, best_val = None, np.inf
    for _ in range(restarts):
        cur = np.array(fixed + list(rng.choice(free, p - len(fixed), replace=False)))
        val = f(cur[None])[0]
        while True:
            outside = np.setdiff1d(free, cur)
            movable = np.arange(len(fixed), p)
            cand = np.repeat(cur[None], len(movable) * len(outside), axis=0)
            swap_pos = np.repeat(movable, len(outside))
            cand[np.arange(len(cand)), swap_pos] = np.tile(outside, len(movable))
            vals = f(cand)
            k = int(vals.argmin())
            if vals[k] >= val - 1e-9:
                break
            cur, val = cand[k], vals[k]
        if val < best_val - 1e-9:
            best_set, best_val = np.sort(cur), val
    opened = best_set.tolist()
    return Solution(f"robust-{criterion}(a={alpha:g})", opened, assign_nearest(net, opened),
                    float(best_val), "HEURISTIC")


def robust_objective(net: Network, open_sites, scenarios: list[Scenario], alpha: float = 0.5,
                     criterion: str = "expected", surge: float = SURGE,
                     scope: str = "all") -> float:
    f = _Objective(net, scenarios, alpha, criterion, surge, scope)
    return float(f(np.array([list(open_sites)]))[0])


@dataclass
class ScenarioResult:
    scenario: str
    depots_lost: int
    avg_km: float           # demand-weighted average km to nearest surviving depot
    avg_km_affected: float  # same, restricted to the affected provinces
    max_km: float
    max_hours: float
    pop_beyond_h: float     # affected population farther than `hours` driving time


def evaluate(net: Network, open_sites, scen: Scenario, surge: float = SURGE,
             hours: float = 6.0) -> ScenarioResult:
    aff = scen.affected
    surviving = [j for j in open_sites if j not in aff]
    if not surviving:
        inf = float("inf")
        return ScenarioResult(scen.name, len(open_sites), inf, inf, inf, inf,
                              float(net.demand[list(aff)].sum()))
    w = scenario_demand(net, scen, surge)
    a = assign_nearest(net, surviving)
    d = net.dist[np.arange(net.n), a]
    t = net.hours[np.arange(net.n), a] if net.hours is not None else d / 70.0
    ai = np.array(sorted(aff), int) if aff else np.arange(net.n)
    return ScenarioResult(
        scen.name, len(open_sites) - len(surviving),
        float((w * d).sum() / w.sum()),
        float((net.demand[ai] * d[ai]).sum() / net.demand[ai].sum()),
        float(d.max()), float(t.max()),
        float(net.demand[ai][t[ai] > hours].sum()))


def expected_cost(net: Network, open_sites, scenarios: list[Scenario],
                  surge: float = SURGE) -> float:
    tot = sum(s.weight for s in scenarios)
    return sum(s.weight * evaluate(net, open_sites, s, surge).avg_km for s in scenarios) / tot
