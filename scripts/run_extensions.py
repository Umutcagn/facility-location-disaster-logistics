"""Planning extensions demo: expansion / relocation of an existing network, post-quake road
degradation and 72-hour supply feasibility. Writes results/extensions/*.csv, summary.md and
extensions.json. Runtime: a few minutes.

All stock, fleet and degradation parameters are ILLUSTRATIVE (see src/facloc/extensions.py).
The AFAD list is read from data/afad_depots_verified.csv (AFAD 2024/2025 activity reports).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from facloc import (  # noqa: E402
    EARTHQUAKE_2023,
    historical_scenarios,
    load_afad_depots,
    load_network,
    named_scenario,
    synthetic_scenarios,
)
from facloc.extensions import (  # noqa: E402
    LOAD_UNLOAD_HOURS,
    NEED_SHARE,
    TENTS_PER_PERSON,
    THRESHOLDS,
    TRUCK_CAPACITY_TENTS,
    evaluate_degraded,
    historical_score,
    marginal_value_curve,
    relocate,
    supply_feasibility,
)

OUT = ROOT / "results" / "extensions"
ALPHA, SCOPE, SYN_MAG = 0.5, "affected", 7.0
K_MAX, M_MAX = 5, 3

# AFAD regional logistics depots from AFAD's 2024/2025 activity reports (verified list).
AFAD_REPORTED = load_afad_depots()
NETWORKS = {
    "pmedian5": ["Adana", "Ankara", "Diyarbakır", "İstanbul", "İzmir"],
    "anyworst5": ["Adıyaman", "Afyonkarahisar", "İstanbul", "Muş", "Tokat"],
    "afad27": AFAD_REPORTED,
}
DEGRADATION = {   # label -> (factor_inside, factor_boundary); ILLUSTRATIVE sensitivity range
    "normal": (1.0, 1.0), "mild": (1.5, 1.0), "moderate": (2.0, 1.2), "severe": (3.0, 1.5)}
BASE_DEG = "moderate"
BASE_STOCK, BASE_TRUCKS = 20_000, 20


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    net = load_network()
    hist = historical_scenarios(net)
    syn = synthetic_scenarios(net, SYN_MAG)
    q2023 = named_scenario(net, "2023 (official 11 provinces)", EARTHQUAKE_2023)
    idx = {k: [net.index(n) for n in v] for k, v in NETWORKS.items()}
    afad = idx["afad27"]
    pm_personkm = historical_score(net, idx["pmedian5"], hist)["personkm"]
    J: dict = dict(meta=dict(alpha=ALPHA, scope=SCOPE, syn_mag=SYN_MAG, n_hist=len(hist),
                             n_syn=len(syn),
                             afad_list_status="AFAD 2024/2025 activity reports (depot maps)",
                             degradation=DEGRADATION, base_degradation=BASE_DEG,
                             tents_per_person=TENTS_PER_PERSON, need_share=NEED_SHARE,
                             truck_capacity_tents=TRUCK_CAPACITY_TENTS,
                             load_unload_hours=LOAD_UNLOAD_HOURS, base_stock=BASE_STOCK,
                             base_trucks=BASE_TRUCKS,
                             networks={k: v for k, v in NETWORKS.items()}))

    # ---- (a) expansion and relocation of the reported AFAD network -------------------------
    log("a) expansion of AFAD-27 (k = 0..5)")
    exp_rows = []
    for crit in ("worst", "expected"):
        df = marginal_value_curve(net, afad, K_MAX, syn, ALPHA, crit, SCOPE, restarts=10, hist=hist)
        df.insert(0, "criterion", crit)
        exp_rows.append(df)
    exp = pd.concat(exp_rows, ignore_index=True)
    exp["hist_personkm_vs_pm5_pct"] = 100 * (exp.hist_personkm / pm_personkm - 1)
    exp.to_csv(OUT / "afad_expansion.csv", index=False)
    J["expansion"] = exp.to_dict("records")

    log("a) relocation of AFAD-27 (1..3 moves)")
    rel_rows = []
    for crit in ("worst", "expected"):
        rr = relocate(net, afad, M_MAX, syn, ALPHA, crit, SCOPE, restarts=6)
        base = rr["by_moves"][0]
        for m, r in enumerate(rr["by_moves"]):
            h = historical_score(net, r.open, hist)
            rel_rows.append(dict(criterion=crit, moves=m, closed=", ".join(r.names(net, "closed")),
                                 opened=", ".join(r.names(net, "added")), objective=r.objective,
                                 objective_vs_now_pct=100 * (r.objective / base.objective - 1),
                                 normal_avg_km=r.normal_avg_km, disaster=r.disaster,
                                 disaster_vs_now_pct=100 * (r.disaster / base.disaster - 1),
                                 hist_personkm_vs_pm5_pct=100 * (h["personkm"] / pm_personkm - 1),
                                 hist_late_pct=h["late_pct"]))
    rel = pd.DataFrame(rel_rows)
    rel.to_csv(OUT / "afad_relocation.csv", index=False)
    J["relocation"] = rel.to_dict("records")

    # ---- (b) degraded roads --------------------------------------------------------------
    log("b) degraded-road evaluation")
    d23, dh = [], []
    for key, o in idx.items():
        for lab, (fi, fb) in DEGRADATION.items():
            r = evaluate_degraded(net, o, q2023, fi, fb)
            d23.append(dict(network=key, degradation=lab, factor_inside=fi, factor_boundary=fb,
                            depots_lost=r.depots_lost, mean_hours=r.mean_hours_degraded,
                            max_hours=r.max_hours_degraded, avg_km=r.avg_km_affected,
                            **{f"pct_beyond_{int(h)}h": 100 * r.beyond_degraded[h] / r.affected_pop
                               for h in THRESHOLDS}))
            aff = mh = 0.0
            beyond = {h: 0.0 for h in THRESHOLDS}
            worst = 0.0
            for s in hist:
                r = evaluate_degraded(net, o, s, fi, fb)
                aff += r.affected_pop
                mh += r.mean_hours_degraded * r.affected_pop
                worst = max(worst, r.max_hours_degraded)
                for h in THRESHOLDS:
                    beyond[h] += r.beyond_degraded[h]
            dh.append(dict(network=key, degradation=lab, factor_inside=fi, factor_boundary=fb,
                           mean_hours=mh / aff, max_hours=worst,
                           **{f"pct_beyond_{int(h)}h": 100 * beyond[h] / aff for h in THRESHOLDS}))
    d23, dh = pd.DataFrame(d23), pd.DataFrame(dh)
    d23.to_csv(OUT / "degraded_2023.csv", index=False)
    dh.to_csv(OUT / "degraded_historical.csv", index=False)
    J["degraded_2023"], J["degraded_hist"] = d23.to_dict("records"), dh.to_dict("records")

    # ---- (c) 72-hour supply feasibility, 2023 -------------------------------------------
    log("c) 72-hour supply feasibility (2023)")
    fi, fb = DEGRADATION[BASE_DEG]
    feas = []

    def run(key, sweep, value, **kw):
        args = dict(stock_per_depot=BASE_STOCK, trucks_per_depot=BASE_TRUCKS, hours_limit=72.0,
                    factor_inside=fi, factor_boundary=fb)
        args.update(kw)
        r = supply_feasibility(net, idx[key], q2023, **args)
        feas.append(dict(network=key, sweep=sweep, value=value, covered_pct=100 * r.covered_share,
                         min_province_pct=100 * r.min_province_share, demand_tents=r.demand,
                         delivered_tents=r.delivered, stock_in_surviving=r.stock_available,
                         surviving_depots=len(r.surviving)))
        return r

    for key in idx:
        n = len(idx[key])
        for s in (5_000, 10_000, 20_000, 40_000, 80_000, 160_000):
            run(key, "stock per depot (20 trucks/depot)", s, stock_per_depot=s)
        for t in (20, 50, 100, 200, None):
            run(key, "trucks per depot (stock 40k/depot)", "unlimited" if t is None else t,
                stock_per_depot=40_000, trucks_per_depot=t)
        for T in (150_000, 300_000, 600_000, 1_200_000):   # same national stock and fleet
            run(key, "national stock split evenly (540 trucks total)", T,
                stock_per_depot=T / n, trucks_per_depot=540 / n)
        for T in (150_000, 300_000, 600_000, 1_200_000):
            run(key, "national stock split evenly (unlimited fleet)", T,
                stock_per_depot=T / n, trucks_per_depot=None)
        for H in (24.0, 48.0, 72.0):
            run(key, "time window h (base stock & fleet)", H, hours_limit=H)
        for lab, (a, b) in DEGRADATION.items():
            run(key, "road degradation (base stock & fleet)", lab, factor_inside=a,
                factor_boundary=b)
        r = run(key, "equity objective (base)", "equity", objective="equity")
    feas = pd.DataFrame(feas)
    feas.to_csv(OUT / "feasibility_2023.csv", index=False)
    J["feasibility"] = feas.to_dict("records")
    byp = []
    for key in idx:
        r = supply_feasibility(net, idx[key], q2023, BASE_STOCK, trucks_per_depot=BASE_TRUCKS,
                               factor_inside=fi, factor_boundary=fb)
        b = r.by_province.assign(network=key)
        byp.append(b)
    byp = pd.concat(byp, ignore_index=True)
    byp.to_csv(OUT / "feasibility_2023_by_province.csv", index=False)
    J["feasibility_by_province"] = byp.to_dict("records")

    J["meta"]["runtime_s"] = round(time.time() - t0)
    (OUT / "extensions.json").write_text(json.dumps(J, ensure_ascii=False, indent=1, default=str),
                                         encoding="utf-8")
    write_summary(J, exp, rel, d23, dh, feas, byp)
    log(f"done in {J['meta']['runtime_s']} s")


def write_summary(J, exp, rel, d23, dh, feas, byp) -> None:
    f = lambda x, d=0: f"{x:,.{d}f}"  # noqa: E731
    md = ["# Planning extensions", "",
          f"Synthetic M{SYN_MAG} quake-anywhere scenarios (81), alpha = {ALPHA}, disaster cost = "
          "average road km from surviving depots to the affected provinces. AFAD-27 = the "
          "27 regional depots read off the depot maps of AFAD's 2024/2025 activity reports. "
          "Stock, fleet and "
          "degradation parameters are **illustrative**, not AFAD data.", "",
          "## a) Adding depots to AFAD-27", "",
          "| criterion | k | added | normal avg km | disaster km | disaster vs k=0 | "
          "hist person-km vs p-median(5) | hist people > 6 h |",
          "|---|---:|---|---:|---:|---:|---:|---:|"]
    for r in exp.itertuples():
        md.append(f"| {r.criterion} | {r.k} | {r.added or '-'} | {f(r.normal_avg_km, 1)} | "
                  f"{f(r.disaster, 1)} | {r.disaster_gain_vs_k0_pct:+.1f}% | "
                  f"{r.hist_personkm_vs_pm5_pct:+.1f}% | {f(r.hist_late_pct, 2)}% |")
    md += ["", "## a) Relocating AFAD-27 depots (close m, open m)", "",
           "| criterion | moves | closed | opened | normal avg km | disaster km | "
           "disaster vs now | "
           "objective vs now | hist person-km vs p-median(5) |",
           "|---|---:|---|---|---:|---:|---:|---:|---:|"]
    for r in rel.itertuples():
        md.append(f"| {r.criterion} | {r.moves} | {r.closed or '-'} | {r.opened or '-'} | "
                  f"{f(r.normal_avg_km, 1)} | {f(r.disaster, 1)} | {r.disaster_vs_now_pct:+.1f}% | "
                  f"{r.objective_vs_now_pct:+.1f}% | {r.hist_personkm_vs_pm5_pct:+.1f}% |")
    md += ["", "Exactly m moves are forced in each row; if a row is worse than m-1 moves, the "
           "extra move does not pay off.", "",
           "## b) Degraded roads: 2023 (official 11 provinces)", "",
           "Factors (inside zone / approach corridors): " +
           ", ".join(f"{k} {a}/{b}" for k, (a, b) in DEGRADATION.items()) + ".", "",
           "| network | roads | depots lost | mean h | max h | > 6 h | > 12 h | > 24 h | > 72 h |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in d23.itertuples():
        md.append(f"| {r.network} | {r.degradation} | {r.depots_lost} | {f(r.mean_hours, 1)} | "
                  f"{f(r.max_hours, 1)} | {f(r.pct_beyond_6h, 1)}% | {f(r.pct_beyond_12h, 1)}% | "
                  f"{f(r.pct_beyond_24h, 1)}% | {f(r.pct_beyond_72h, 1)}% |")
    md += ["", "## b) Degraded roads: 33 historical earthquakes (affected people, summed)", "",
           "| network | roads | mean h | max h | > 6 h | > 12 h | > 24 h | > 72 h |",
           "|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in dh.itertuples():
        md.append(f"| {r.network} | {r.degradation} | {f(r.mean_hours, 1)} | {f(r.max_hours, 1)} | "
                  f"{f(r.pct_beyond_6h, 1)}% | {f(r.pct_beyond_12h, 1)}% | "
                  f"{f(r.pct_beyond_24h, 1)}% | {f(r.pct_beyond_72h, 1)}% |")
    m = J["meta"]
    md += ["", "## c) 72-hour tent supply, 2023 (illustrative)", "",
           f"Need: {m['need_share']:.0%} of the affected population needs a family tent "
           f"(1 tent per {1 / m['tents_per_person']:.0f} people) -> "
           f"{f(feas.demand_tents.iloc[0])} tents. Truck = {m['truck_capacity_tents']} tents, "
           f"{m['load_unload_hours']} h handling per round trip, roads '{BASE_DEG}'. "
           f"Base case: {f(BASE_STOCK)} tents and {BASE_TRUCKS} trucks per depot.", "",
           "| sweep | value | p-median 5 | quake-anywhere 5 | AFAD-27 |",
           "|---|---|---:|---:|---:|"]
    for (sw, v), g in feas.groupby(["sweep", "value"], sort=False):
        cells = {r.network: r for r in g.itertuples()}
        md.append(f"| {sw} | {v if isinstance(v, str) else f(v)} | " + " | ".join(
            f"{f(cells[k].covered_pct, 1)}% (min {f(cells[k].min_province_pct, 0)}%)"
            for k in ("pmedian5", "anyworst5", "afad27")) + " |")
    md += ["", "Cells: share of tent demand delivered within the window (lowest province share "
           "in brackets).", "", "### Base case by province", "",
           "| network | province | tents needed | delivered | share | fastest h |",
           "|---|---|---:|---:|---:|---:|"]
    for r in byp.itertuples():
        md.append(f"| {r.network} | {r.province} | {f(r.demand)} | {f(r.delivered)} | "
                  f"{f(100 * r.share, 0)}% | {f(r.fastest_hours, 1)} |")
    (OUT / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
