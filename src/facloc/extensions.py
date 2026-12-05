"""Planning extensions for an EXISTING depot network.

AFAD planners rarely design a network from scratch. This module answers three questions
on top of the scenario-robust p-median in ``robust.py``:

1. Expansion and relocation
   * ``expand_network``: best k additional depots, existing depots kept open.
   * ``marginal_value_curve``: what each additional depot buys (k = 0..K).
   * ``relocate``: best "close m existing depots, open m new ones" moves.
2. Post-earthquake road degradation
   * ``degraded_hours``: driving times inflated for trips into / out of the damaged area.
   * ``evaluate_degraded``: access times and people beyond 6 / 12 / 24 / 72 h.
3. 72-hour supply feasibility
   * ``supply_feasibility``: a transportation LP that ships each surviving depot's stock to
     the affected provinces within a time window, subject to stock and fleet limits.

All parameters are explicit. Default values for stock, fleet and degradation are
ILLUSTRATIVE assumptions (see the docstrings), not AFAD figures.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

from .data import Network
from .robust import _Objective, robust_local_search
from .scenarios import SURGE, Scenario

THRESHOLDS = (6.0, 12.0, 24.0, 72.0)

# --- illustrative relief parameters ---------------------------------------------------------
# Sphere Handbook (2018), shelter standard 3: at least 3.5 m2 covered living space per person;
# "Sphere in Practice" uses a 3.5 m x 5 m tent for a family of five as its example. Hence one
# family tent per 5 people. Water: Sphere water supply standard 2.1, indicator 15 L/person/day.
TENTS_PER_PERSON = 1 / 5  # Sphere-based (1 family tent per 5 people)
WATER_L_PER_PERSON_DAY = 15.0  # Sphere indicator (not used by default, kept for users)
# Share of the affected population that needs a tent. 2023: OCHA reported >= 3 million people
# relocated and the Shelter Cluster ~2.6 million living in tents (April 2023), against ~14
# million people in the 11 provinces -> roughly 0.2. ILLUSTRATIVE.
NEED_SHARE = 0.2
TRUCK_CAPACITY_TENTS = 200  # ILLUSTRATIVE (one articulated lorry load; not sourced)
TRUCKS_PER_DEPOT = 20  # ILLUSTRATIVE (not an AFAD figure)
LOAD_UNLOAD_HOURS = 2.0  # ILLUSTRATIVE handling time per round trip
# Degradation factors: ILLUSTRATIVE, used as a sensitivity range rather than a calibrated value.
FACTOR_INSIDE = 2.0
FACTOR_BOUNDARY = 1.2


# =============================================================================================
# 1. Expansion and relocation
# =============================================================================================


@dataclass
class PlanResult:
    open: list[int]  # all open depots (sorted)
    added: list[int]  # newly opened depots
    closed: list[int]  # existing depots that are closed (relocation only)
    objective: float  # (1-alpha)*normal + alpha*disaster
    normal_avg_km: float  # population-weighted km on a normal day
    disaster: float  # expected or worst scenario cost (avg km per person)

    def names(self, net: Network, which: str = "open") -> list[str]:
        return [net.names[j] for j in getattr(self, which)]


def plan_metrics(
    net: Network,
    open_sites,
    scenarios: list[Scenario],
    alpha: float = 0.5,
    criterion: str = "worst",
    surge: float = SURGE,
    scope: str = "affected",
) -> tuple[float, float, float]:
    """(objective, normal avg km, disaster component) for one depot set."""
    s = np.array([sorted(open_sites)])
    normal = float(_Objective(net, scenarios, 0.0, criterion, surge, scope)(s)[0])
    dis = float(_Objective(net, scenarios, 1.0, criterion, surge, scope)(s)[0])
    return (1 - alpha) * normal + alpha * dis, normal, dis


def _result(net, open_sites, existing, scenarios, alpha, criterion, surge, scope) -> PlanResult:
    open_sites = sorted(int(j) for j in open_sites)
    ex = set(existing)
    obj, normal, dis = plan_metrics(net, open_sites, scenarios, alpha, criterion, surge, scope)
    return PlanResult(
        open_sites, sorted(set(open_sites) - ex), sorted(ex - set(open_sites)), obj, normal, dis
    )


def expand_network(
    net: Network,
    existing,
    k: int,
    scenarios: list[Scenario],
    alpha: float = 0.5,
    criterion: str = "worst",
    scope: str = "affected",
    restarts: int = 20,
    surge: float = SURGE,
    forbidden=(),
    seed: int = 0,
) -> PlanResult:
    """Best k additional depots, all `existing` depots kept open.

    Uses robust_local_search with fixed=existing (vertex substitution over the k free slots,
    random restarts). Heuristic; tests compare it with brute force on a small instance."""
    existing = sorted(int(j) for j in existing)
    if k == 0:
        return _result(net, existing, existing, scenarios, alpha, criterion, surge, scope)
    sol = robust_local_search(
        net,
        len(existing) + k,
        scenarios,
        alpha,
        criterion,
        surge,
        fixed=existing,
        forbidden=forbidden,
        restarts=restarts,
        seed=seed,
        scope=scope,
    )
    return _result(net, sol.open, existing, scenarios, alpha, criterion, surge, scope)


def marginal_value_curve(
    net: Network,
    existing,
    K: int,
    scenarios: list[Scenario],
    alpha: float = 0.5,
    criterion: str = "worst",
    scope: str = "affected",
    restarts: int = 20,
    surge: float = SURGE,
    hist=None,
    seed: int = 0,
) -> pd.DataFrame:
    """Best expansion for every k = 0..K (each k solved independently, so the sets need not be
    nested). If `hist` (historical scenarios) is given, also reports the historical yardstick."""
    rows = []
    for k in range(K + 1):
        r = expand_network(
            net, existing, k, scenarios, alpha, criterion, scope, restarts, surge, seed=seed
        )
        row = dict(
            k=k,
            added=", ".join(r.names(net, "added")),
            objective=r.objective,
            normal_avg_km=r.normal_avg_km,
            disaster=r.disaster,
        )
        if hist is not None:
            row.update(
                {f"hist_{a}": b for a, b in historical_score(net, r.open, hist, surge).items()}
            )
        rows.append(row)
    df = pd.DataFrame(rows)
    df["disaster_gain_vs_k0_pct"] = 100 * (df.disaster / df.disaster.iloc[0] - 1)
    df["marginal_disaster_gain"] = -df.disaster.diff()
    return df


def relocate(
    net: Network,
    existing,
    m: int,
    scenarios: list[Scenario],
    alpha: float = 0.5,
    criterion: str = "worst",
    scope: str = "affected",
    surge: float = SURGE,
    candidates=None,
    restarts: int = 10,
    seed: int = 0,
) -> dict:
    """Close r existing depots and open r new ones (r = 1..m), keeping the count fixed.

    Decision: a set C of closed existing depots and a set N of new sites, |C| = |N| = r.
    Local search (best improvement) over two move types:
      * swap which existing depot is closed  (c in C  <->  e in existing \\ C)
      * swap which new site is opened        (n in N  <->  v in candidates \\ N)
    Starts: the best (r-1)-solution plus the best single extra relocation (greedy), and
    `restarts` random (C, N) pairs. Returns {"by_moves": [PlanResult for r = 0..m],
    "best": the best PlanResult with at most m moves}. Because r = 0 (do nothing) is
    included, "best" is never worse than the current network."""
    existing = sorted(int(j) for j in existing)
    E = np.array(existing)
    cand = np.array(sorted(set(range(net.n) if candidates is None else candidates) - set(existing)))
    f = _Objective(net, scenarios, alpha, criterion, surge, scope)
    rng = np.random.default_rng(seed)

    def sets_of(pairs):
        """pairs: list of (C, N) tuples -> (len, p) array of open sets."""
        return np.array([sorted(set(existing) - set(C) | set(N)) for C, N in pairs])

    def local_search(C, N):
        C, N = list(C), list(N)
        val = f(sets_of([(C, N)]))[0]
        while True:
            moves = []
            for a, _c in enumerate(C):
                for e in E:
                    if e not in C:
                        moves.append((C[:a] + [int(e)] + C[a + 1 :], N))
            for b, _v0 in enumerate(N):
                for v in cand:
                    if v not in N:
                        moves.append((C, N[:b] + [int(v)] + N[b + 1 :]))
            if not moves:
                break
            vals = f(sets_of(moves))
            k = int(vals.argmin())
            if vals[k] >= val - 1e-9:
                break
            (C, N), val = moves[k], vals[k]
        return C, N, val

    out = [_result(net, existing, existing, scenarios, alpha, criterion, surge, scope)]
    prev = ([], [])
    for r in range(1, m + 1):
        starts = []
        # greedy: extend the previous best by the best single extra relocation
        pairs = [
            (prev[0] + [int(e)], prev[1] + [int(v)])
            for e in E
            if e not in prev[0]
            for v in cand
            if v not in prev[1]
        ]
        vals = f(sets_of(pairs))
        starts.append(pairs[int(vals.argmin())])
        for _ in range(restarts):
            starts.append(
                (
                    rng.choice(E, r, replace=False).tolist(),
                    rng.choice(cand, r, replace=False).tolist(),
                )
            )
        best = None
        for C, N in starts:
            C, N, val = local_search(C, N)
            if best is None or val < best[2] - 1e-9:
                best = (C, N, val)
        prev = (best[0], best[1])
        out.append(
            _result(net, sets_of([prev])[0], existing, scenarios, alpha, criterion, surge, scope)
        )
    best = min(out, key=lambda r: r.objective)
    return dict(by_moves=out, best=best)


def brute_force_relocation(
    net: Network,
    existing,
    m: int,
    scenarios,
    alpha=0.5,
    criterion="worst",
    scope="affected",
    surge=SURGE,
) -> PlanResult:
    """Exhaustive search over exactly m relocations (small instances / tests only)."""
    existing = sorted(int(j) for j in existing)
    cand = sorted(set(range(net.n)) - set(existing))
    f = _Objective(net, scenarios, alpha, criterion, surge, scope)
    sets = np.array(
        [
            sorted(set(existing) - set(C) | set(N))
            for C in combinations(existing, m)
            for N in combinations(cand, m)
        ]
    )
    vals = f(sets)
    return _result(
        net, sets[int(vals.argmin())], existing, scenarios, alpha, criterion, surge, scope
    )


def historical_score(
    net: Network, open_sites, hist: list[Scenario], surge: float = SURGE, hours: float = 6.0
) -> dict:
    """Same yardstick as scripts/run_study.py (Yardstick.score, without the p-median ratio):
    affected person-km summed over events and affected people beyond `hours`."""
    from .robust import evaluate

    pk = late = aff = 0.0
    lost = 0
    for s in hist:
        r = evaluate(net, list(open_sites), s, surge, hours)
        a = float(net.demand[list(s.affected)].sum())
        pk += r.avg_km_affected * a
        late += r.pop_beyond_h
        aff += a
        lost += r.depots_lost > 0
    return dict(personkm=pk, late_pop=late, late_pct=100 * late / aff, events_with_loss=lost)


# =============================================================================================
# 2. Post-earthquake road degradation
# =============================================================================================


def exit_hours(net: Network, affected) -> np.ndarray:
    """e[i] = driving time from province i to the nearest province OUTSIDE the affected area
    (0 for unaffected provinces). Used as the length of the in-zone part of a trip."""
    aff = np.zeros(net.n, bool)
    aff[list(affected)] = True
    H = net.hours if net.hours is not None else net.dist / 70.0
    e = np.zeros(net.n)
    if aff.all():
        e[:] = np.inf
    elif aff.any():
        # trips into i come from outside: hours[i, k] = from k to i
        e[aff] = H[np.ix_(aff, ~aff)].min(axis=1)
    return e


def degraded_hours(
    net: Network,
    scen: Scenario,
    factor_inside: float = FACTOR_INSIDE,
    factor_boundary: float = FACTOR_BOUNDARY,
) -> np.ndarray:
    """Driving-time matrix (same orientation as net.hours) after an earthquake.

    Assumption (a simple, transparent proxy; not a traffic or damage model):
      * Only trips that start or end in an affected province are slowed down.
      * Such a trip has an in-zone part of length t_in = min(t_ij, e_i + e_j), where e_i is the
        normal driving time from province i to the nearest unaffected province (exit_hours).
        The in-zone part is multiplied by `factor_inside` (collapsed bridges, debris,
        detours, convoy queues, checkpoints).
      * The rest of such a trip (approach corridors outside the zone) is multiplied by
        `factor_boundary` (congestion from relief convoys and evacuees).
      * Trips between two unaffected provinces keep their normal time.
    The factors are not calibrated: no published figure for province-to-province travel-time
    inflation in Türkiye was found. Use them as a sensitivity range. Literature showing that
    post-quake road damage materially changes access: Chang & Nojima (2001, Transp. Res. A
    35(6):475-494, Kobe 1995); Salman & Yücel (2015, Comput. Oper. Res. 62:266-281, Istanbul).
    """
    if factor_inside < 1 or factor_boundary < 1:
        raise ValueError("degradation factors must be >= 1")
    H = net.hours if net.hours is not None else net.dist / 70.0
    aff = np.zeros(net.n, bool)
    aff[list(scen.affected)] = True
    if not aff.any():
        return H.copy()
    e = exit_hours(net, scen.affected)
    touched = aff[:, None] | aff[None, :]
    t_in = np.minimum(H, e[:, None] + e[None, :])
    out = np.where(touched, t_in * factor_inside + (H - t_in) * factor_boundary, H)
    np.fill_diagonal(out, 0.0)
    return out


@dataclass
class DegradedResult:
    scenario: str
    depots_lost: int
    affected_pop: float
    avg_km_affected: float
    mean_hours_normal: float  # population-weighted, affected provinces
    mean_hours_degraded: float
    max_hours_normal: float
    max_hours_degraded: float
    beyond_normal: dict = field(default_factory=dict)  # threshold -> affected people
    beyond_degraded: dict = field(default_factory=dict)


def evaluate_degraded(
    net: Network,
    open_sites,
    scen: Scenario,
    factor_inside: float = FACTOR_INSIDE,
    factor_boundary: float = FACTOR_BOUNDARY,
    thresholds=THRESHOLDS,
) -> DegradedResult:
    """Access of the affected provinces from the surviving depots, on normal and on degraded
    roads. Each affected province is served by the surviving depot with the shortest time
    (normal time for the "normal" columns, degraded time for the "degraded" ones)."""
    ai = np.array(sorted(scen.affected), int)
    pop = net.demand[ai]
    surviving = [j for j in open_sites if j not in scen.affected]
    if not surviving:
        allp = {h: float(pop.sum()) for h in thresholds}
        inf = float("inf")
        return DegradedResult(
            scen.name, len(open_sites), float(pop.sum()), inf, inf, inf, inf, inf, allp, dict(allp)
        )
    H = net.hours if net.hours is not None else net.dist / 70.0
    Hd = degraded_hours(net, scen, factor_inside, factor_boundary)
    S = np.array(surviving)
    tn = H[np.ix_(ai, S)].min(axis=1)
    jd = S[Hd[np.ix_(ai, S)].argmin(axis=1)]
    td = Hd[ai, jd]
    km = net.dist[ai, jd]
    W = pop.sum()
    return DegradedResult(
        scen.name,
        len(open_sites) - len(surviving),
        float(W),
        float((pop * km).sum() / W),
        float((pop * tn).sum() / W),
        float((pop * td).sum() / W),
        float(tn.max()),
        float(td.max()),
        {h: float(pop[tn > h].sum()) for h in thresholds},
        {h: float(pop[td > h].sum()) for h in thresholds},
    )


# =============================================================================================
# 3. 72-hour supply feasibility
# =============================================================================================


@dataclass
class FeasibilityResult:
    covered_share: float  # delivered / demand, in [0, 1]
    demand: float  # units (e.g. tents) needed in the affected area
    delivered: float
    min_province_share: float  # lowest delivered/demand over affected provinces
    stock_available: float  # stock in surviving depots
    surviving: list[int]
    by_province: pd.DataFrame  # province, demand, delivered, unmet, share, fastest_h
    flows: pd.DataFrame  # depot, province, units, hours
    status: str


def supply_feasibility(
    net: Network,
    open_sites,
    scen: Scenario,
    stock_per_depot=20_000.0,
    demand_per_person: float = TENTS_PER_PERSON,
    need_share: float = NEED_SHARE,
    hours_limit: float = 72.0,
    truck_capacity: float | None = TRUCK_CAPACITY_TENTS,
    trucks_per_depot=TRUCKS_PER_DEPOT,
    load_unload_hours: float = LOAD_UNLOAD_HOURS,
    factor_inside: float = FACTOR_INSIDE,
    factor_boundary: float = FACTOR_BOUNDARY,
    objective: str = "coverage",
) -> FeasibilityResult:
    """Transportation LP: can the surviving depots supply the affected provinces in time?

    Units are whatever `demand_per_person` counts (default: family tents, 1 per 5 people).
      demand D_i = population_i * need_share * demand_per_person       (affected i only)
      x_ij >= 0  units shipped from surviving depot j to affected province i, allowed only if
                 the degraded one-way time t_ij + load_unload_hours <= hours_limit
      stock:     sum_i x_ij <= S_j
      demand:    sum_j x_ij + u_i = D_i,  u_i >= 0 (unmet)
      fleet:     sum_i x_ij * c_ij / truck_capacity <= trucks_j * hours_limit, with
                 c_ij = min(2 t_ij + load_unload_hours, hours_limit) truck-hours per load
                 (round trip; a reachable province always allows at least one load per truck).
                 truck_capacity=None or trucks_per_depot=None drops the fleet constraint.
    objective="coverage": minimise total unmet demand (tie-break: fewer unit-hours).
    objective="equity":   maximise the minimum delivered share over provinces, then coverage.
    The LP relaxes integer truck loads and ignores intra-province distribution, sequencing and
    depot handling capacity. stock_per_depot and trucks_per_depot may be scalars or dicts
    {depot index: value}."""
    if objective not in ("coverage", "equity"):
        raise ValueError(objective)
    ai = np.array(sorted(scen.affected), int)
    D = net.demand[ai] * need_share * demand_per_person
    S = [j for j in open_sites if j not in scen.affected]
    get = lambda v, j: float(v[j]) if isinstance(v, dict) else float(v)  # noqa: E731
    stock = np.array([get(stock_per_depot, j) for j in S])
    Hd = degraded_hours(net, scen, factor_inside, factor_boundary)
    nI, nJ = len(ai), len(S)
    T = Hd[np.ix_(ai, S)] if nJ else np.zeros((nI, 0))
    ok = T + load_unload_hours <= hours_limit
    pairs = [(i, j) for i in range(nI) for j in range(nJ) if ok[i, j]]
    nx = len(pairs)
    use_fleet = truck_capacity is not None and trucks_per_depot is not None and nJ > 0
    # variables: x (nx), u (nI), [lam]
    nv = nx + nI + (1 if objective == "equity" else 0)
    tmax = max(float(T.max()) if T.size else 1.0, 1.0)
    c = np.zeros(nv)
    c[nx : nx + nI] = 1.0 / max(D.sum(), 1e-9)
    for k, (i, j) in enumerate(pairs):
        c[k] = 1e-6 * T[i, j] / tmax / max(D.sum(), 1e-9)
    if objective == "equity":
        c[-1] = -10.0  # lambda dominates coverage
    rows, cols, vals, b_ub = [], [], [], []
    r = 0
    for j in range(nJ):  # stock
        for k, (_i, jj) in enumerate(pairs):
            if jj == j:
                rows.append(r)
                cols.append(k)
                vals.append(1.0)
        b_ub.append(stock[j])
        r += 1
    if use_fleet:
        for j in range(nJ):
            for k, (i, jj) in enumerate(pairs):
                if jj == j:
                    cij = min(2 * T[i, j] + load_unload_hours, hours_limit)
                    rows.append(r)
                    cols.append(k)
                    vals.append(cij / truck_capacity)
            b_ub.append(get(trucks_per_depot, S[j]) * hours_limit)
            r += 1
    if objective == "equity":  # lam*D_i - delivered_i <= 0
        for i in range(nI):
            for k, (ii, _j) in enumerate(pairs):
                if ii == i:
                    rows.append(r)
                    cols.append(k)
                    vals.append(-1.0)
            rows.append(r)
            cols.append(nv - 1)
            vals.append(D[i])
            b_ub.append(0.0)
            r += 1
    A_ub = coo_matrix((vals, (rows, cols)), shape=(r, nv)).tocsr() if r else None
    er, ec, ev = [], [], []
    for k, (i, _j) in enumerate(pairs):
        er.append(i)
        ec.append(k)
        ev.append(1.0)
    for i in range(nI):
        er.append(i)
        ec.append(nx + i)
        ev.append(1.0)
    A_eq = coo_matrix((ev, (er, ec)), shape=(nI, nv)).tocsr()
    bounds = [(0, None)] * (nx + nI) + ([(0, 1)] if objective == "equity" else [])
    res = linprog(
        c, A_ub=A_ub, b_ub=b_ub if r else None, A_eq=A_eq, b_eq=D, bounds=bounds, method="highs"
    )
    if res.status != 0:
        raise RuntimeError(f"LP failed: {res.message}")
    x = res.x[:nx]
    delivered = D - res.x[nx : nx + nI]
    delivered = np.clip(delivered, 0, D)
    share = np.divide(delivered, D, out=np.ones_like(D), where=D > 0)
    fastest = T.min(axis=1) if nJ else np.full(nI, np.inf)
    byp = pd.DataFrame(
        dict(
            province=[net.names[i] for i in ai],
            population=net.demand[ai],
            demand=D,
            delivered=delivered,
            unmet=D - delivered,
            share=share,
            fastest_hours=fastest,
        )
    )
    flows = pd.DataFrame(
        [
            dict(depot=net.names[S[j]], province=net.names[ai[i]], units=x[k], hours=T[i, j])
            for k, (i, j) in enumerate(pairs)
            if x[k] > 1e-6
        ]
    )
    return FeasibilityResult(
        float(delivered.sum() / D.sum()) if D.sum() > 0 else 1.0,
        float(D.sum()),
        float(delivered.sum()),
        float(share.min()),
        float(stock.sum()),
        S,
        byp,
        flows,
        res.message,
    )
