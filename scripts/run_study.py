"""Relief-depot location study for Türkiye (81 provinces), v2.

Road distances (OSRM), TÜİK 2025 populations, 33 historical earthquakes (1939-2023) as the
test set. Writes results/*.csv, results/results.json (dashboard input), results/summary.md
and SVG maps. Runtime ~10 min on a laptop.

Design of the study
  * Every network is scored on the same yardstick: the 33 historical earthquakes. In each one
    depots inside the footprint are lost and every affected province is served from its
    nearest surviving depot. The headline number is affected person-km (population x road km)
    summed over the 33 events, reported relative to the plain p-median.
  * "History-trained" robust models see the historical events while choosing depots, so their
    scores on those events are in-sample. Leave-one-earthquake-out and a 1998 cut-off test
    measure how much of that survives on unseen events.
  * The "anywhere" model is trained only on synthetic earthquakes centred on every province,
    so its score on the historical events is fully out-of-sample.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from facloc import (EARTHQUAKE_2023, K_FOOTPRINT, Scenario, covered_population, evaluate,  # noqa: E402
                    footprint, historical_scenarios, jaccard, load_network, map_svg, mclp,
                    named_scenario, p_center, p_median, robust_local_search, scenario_p_median,
                    synthetic_scenarios, weighted_distance)
from facloc.scenarios import CALIBRATION_TRUTH, SURGE, load_catalogue  # noqa: E402

P = 5
ALPHA = 0.5
SYN_MAG = 7.0         # magnitude of the synthetic "anywhere" earthquakes
BIG_MAG = 7.4         # "major" historical events for the sub-total
RADIUS = 250          # km road distance, roughly 3-3.5 h truck drive
HOURS = 6.0           # same-day threshold
RESTARTS = 30
SCOPE = "affected"    # disaster cost = distance from surviving depots to the affected provinces
OUT = ROOT / "results"

# AFAD logistics depots as reported in secondary sources (2014-2019 news / blog lists).
# NOT an official, current list - see README. Used only as a reference network.
AFAD_REPORTED = ["Adana", "Adıyaman", "Afyonkarahisar", "Aksaray", "Ankara", "Antalya", "Bursa",
                 "Denizli", "Diyarbakır", "Düzce", "Elazığ", "Erzincan", "Erzurum", "Manisa",
                 "Kahramanmaraş", "Kastamonu", "Kırıkkale", "Kocaeli", "Muğla", "Muş", "Samsun",
                 "Sivas", "Tekirdağ", "Van", "Balıkesir", "Hatay", "Yalova"]


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


class Yardstick:
    """Scores depot sets on the historical earthquakes (affected provinces only)."""

    def __init__(self, net, hist):
        self.net, self.hist = net, hist
        self.aff_pop = np.array([net.demand[list(s.affected)].sum() for s in hist])
        self.big = np.array([s.mag >= BIG_MAG for s in hist])
        self.base = None

    def per_event(self, open_sites):
        rs = [evaluate(self.net, open_sites, s, SURGE, HOURS) for s in self.hist]
        return pd.DataFrame(dict(event=[s.name for s in self.hist],
                                 year=[s.year for s in self.hist], mag=[s.mag for s in self.hist],
                                 aff_pop=self.aff_pop, aff_km=[r.avg_km_affected for r in rs],
                                 lost=[r.depots_lost for r in rs],
                                 late_pop=[r.pop_beyond_h for r in rs],
                                 max_hours=[r.max_hours for r in rs]))

    def score(self, open_sites):
        e = self.per_event(open_sites)
        pk = float((e.aff_km * e.aff_pop).sum())
        big = float((e.aff_km * e.aff_pop)[self.big].sum())
        out = dict(personkm=pk, personkm_big=big, late_pop=float(e.late_pop.sum()),
                   late_pct=float(100 * e.late_pop.sum() / self.aff_pop.sum()),
                   events_with_loss=int((e.lost > 0).sum()), worst_aff_km=float(e.aff_km.max()),
                   mean_aff_km=float(e.aff_km.mean()))
        if self.base is not None:
            out["personkm_vs_pm_pct"] = 100 * (pk / self.base["personkm"] - 1)
            out["big_vs_pm_pct"] = 100 * (big / self.base["personkm_big"] - 1)
            out["late_vs_pm_pct"] = 100 * (out["late_pop"] / self.base["late_pop"] - 1)
        return out


def describe(net, ys, key, label, group, open_sites, q2023):
    pop = net.demand.sum()
    a = np.array([min(open_sites, key=lambda j: net.dist[i, j]) for i in range(net.n)])
    e23 = evaluate(net, open_sites, q2023, SURGE, HOURS)
    return dict(key=key, label=label, group=group, depots=[net.names[j] for j in open_sites],
                normal_avg_km=weighted_distance(net, open_sites) / pop,
                normal_max_h=float(net.hours[np.arange(net.n), a].max()),
                pct_pop_within_radius=100 * covered_population(net, open_sites, RADIUS) / pop,
                hist=ys.score(open_sites),
                q2023=dict(lost=e23.depots_lost, aff_km=e23.avg_km_affected,
                           max_h=e23.max_hours,
                           late_pct=100 * e23.pop_beyond_h / net.demand[list(q2023.affected)].sum()))


def main() -> None:
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    net = load_network()
    pop = net.demand.sum()
    cat = load_catalogue()
    hist = historical_scenarios(net)
    syn = synthetic_scenarios(net, SYN_MAG)
    q2023 = named_scenario(net, "2023 (official 11 provinces)", EARTHQUAKE_2023)
    ys = Yardstick(net, hist)
    R: dict = dict(meta=dict(p=P, alpha=ALPHA, surge=SURGE, k_footprint=K_FOOTPRINT,
                             syn_mag=SYN_MAG, big_mag=BIG_MAG, radius_km=RADIUS,
                             hours_threshold=HOURS, n_hist=len(hist), n_syn=len(syn),
                             population_total=int(pop), population_year=2025,
                             distance="OSRM road network (OpenStreetMap)"))
    R["provinces"] = [dict(name=n, lat=float(a), lon=float(o), pop=int(w))
                      for n, a, o, w in zip(net.names, net.lat, net.lon, net.demand)]
    R["scenarios"] = [dict(name=s.name, year=s.year, mag=s.mag,
                           affected=[net.names[i] for i in sorted(s.affected)],
                           deaths=float(cat[cat.event == s.name].deaths.max()))
                      for s in hist]

    # 1. footprint calibration
    log("1/8 footprint calibration")
    cal = []
    for k in np.round(np.arange(0.8, 2.01, 0.1), 2):
        row = dict(k=float(k))
        for ev, truth in CALIBRATION_TRUTH.items():
            g = cat[cat.event == ev]
            got = {net.names[i] for i in footprint(net, g.lat, g.lon, g.mag, k)}
            row[f"jaccard_{ev}"] = jaccard(got, truth)
            if abs(k - K_FOOTPRINT) < 1e-9:
                R.setdefault("calibration", {})[ev] = dict(
                    official=sorted(truth), model=sorted(got),
                    missed=sorted(truth - got), extra=sorted(got - truth))
        row["mean_jaccard"] = float(np.mean([v for c, v in row.items() if c.startswith("jaccard_")]))
        cal.append(row)
    pd.DataFrame(cal).to_csv(OUT / "calibration.csv", index=False)
    R["calibration_curve"] = cal

    # 2. model comparison on the historical yardstick
    log("2/8 model comparison")
    pm = p_median(net, P).open
    ys.base = ys.score(pm)
    rl = lambda sc, crit, **kw: robust_local_search(net, P, sc, ALPHA, crit, restarts=RESTARTS,  # noqa: E731
                                                     scope=SCOPE, **kw).open
    models = [
        ("pmedian", "p-median (efficiency)", "classic", pm),
        ("pcenter", "p-center (worst-case distance)", "classic", p_center(net, P).open),
        ("mclp", f"MCLP ({RADIUS} km coverage)", "classic", mclp(net, P, RADIUS).open),
        ("v1_2023", "v1: tuned to 2023 only", "hindsight",
         scenario_p_median(net, P, sorted(q2023.affected), SURGE, ALPHA).open),
        ("hist_exp", "robust, history-trained, expected", "history", rl(hist, "expected")),
        ("hist_worst", "robust, history-trained, worst case", "history", rl(hist, "worst")),
        ("any_exp", "robust, quake-anywhere, expected", "anywhere", rl(syn, "expected")),
        ("any_worst", "robust, quake-anywhere, worst case", "anywhere", rl(syn, "worst")),
    ]
    R["models"] = [describe(net, ys, *m, q2023) for m in models]
    R["per_event"] = {k: ys.per_event(o).to_dict("records") for k, _, _, o in models
                      if k in ("pmedian", "any_worst", "hist_exp")}
    flat = [{**{k: v for k, v in r.items() if k not in ("hist", "q2023", "depots")},
             "depots": ", ".join(r["depots"]), **{f"hist_{k}": v for k, v in r["hist"].items()},
             **{f"q2023_{k}": v for k, v in r["q2023"].items()}} for r in R["models"]]
    pd.DataFrame(flat).to_csv(OUT / "model_comparison.csv", index=False)
    for key, label, _, o in models:
        a = np.array([min(o, key=lambda j: net.dist[i, j]) for i in range(net.n)])
        (OUT / f"map_{key}.svg").write_text(map_svg(net, o, a, f"{label}, p={P}",
                                                    affected=sorted(q2023.affected)),
                                            encoding="utf-8")

    # 3. leave-one-earthquake-out for the history-trained models
    log("3/8 leave-one-earthquake-out")
    pm_e = ys.per_event(pm)
    loo = []
    for crit in ("expected", "worst"):
        for k, s in enumerate(hist):
            o = robust_local_search(net, P, hist[:k] + hist[k + 1:], ALPHA, crit, restarts=12,
                                    seed=k, scope=SCOPE).open
            r = evaluate(net, o, s, SURGE, HOURS)
            loo.append(dict(criterion=crit, event=s.name, year=s.year, mag=s.mag,
                            aff_pop=float(ys.aff_pop[k]), robust_aff_km=r.avg_km_affected,
                            pm_aff_km=float(pm_e.aff_km[k]), robust_lost=r.depots_lost,
                            pm_lost=int(pm_e.lost[k]), robust_late=r.pop_beyond_h,
                            pm_late=float(pm_e.late_pop[k]),
                            depots=", ".join(net.names[j] for j in o)))
    loo = pd.DataFrame(loo)
    loo.to_csv(OUT / "validation_leave_one_out.csv", index=False)
    loo_sum = {}
    for crit, g in loo.groupby("criterion"):
        rk, pk = (g.robust_aff_km * g.aff_pop).sum(), (g.pm_aff_km * g.aff_pop).sum()
        d = g.robust_aff_km - g.pm_aff_km
        loo_sum[crit] = dict(personkm_vs_pm_pct=float(100 * (rk / pk - 1)),
                             better=int((d < -1).sum()), equal=int((d.abs() <= 1).sum()),
                             worse=int((d > 1).sum()),
                             late_vs_pm_pct=float(100 * (g.robust_late.sum() / g.pm_late.sum() - 1)))
    R["loo"] = dict(rows=loo.to_dict("records"), summary=loo_sum)

    # 4. cut-off test: plan with events up to 1998 only, test on 1999-2023
    log("4/8 cut-off test (train <= 1998)")
    train = [s for s in hist if s.year <= 1998]
    test_idx = [k for k, s in enumerate(hist) if s.year > 1998]
    fo = robust_local_search(net, P, train, ALPHA, "expected", restarts=RESTARTS, scope=SCOPE).open
    any_w = dict((k, o) for k, _, _, o in models)["any_worst"]
    rows = []
    for k in test_idx:
        s = hist[k]
        a, b = evaluate(net, fo, s, SURGE, HOURS), evaluate(net, any_w, s, SURGE, HOURS)
        rows.append(dict(event=s.name, aff_pop=float(ys.aff_pop[k]),
                         hist1998_aff_km=a.avg_km_affected, anywhere_aff_km=b.avg_km_affected,
                         pm_aff_km=float(pm_e.aff_km[k]), hist1998_lost=a.depots_lost,
                         anywhere_lost=b.depots_lost, pm_lost=int(pm_e.lost[k])))
    fore = pd.DataFrame(rows)
    fore.to_csv(OUT / "validation_cutoff_1998.csv", index=False)
    tot = lambda c: float((fore[c] * fore.aff_pop).sum())  # noqa: E731
    R["cutoff"] = dict(depots=[net.names[j] for j in fo], n_train=len(train),
                       normal_avg_km=weighted_distance(net, fo) / pop, rows=fore.to_dict("records"),
                       hist1998_vs_pm_pct=100 * (tot("hist1998_aff_km") / tot("pm_aff_km") - 1),
                       anywhere_vs_pm_pct=100 * (tot("anywhere_aff_km") / tot("pm_aff_km") - 1))

    # 5. out-of-sample frontier: quake-anywhere models over alpha
    log("5/8 frontier over alpha (quake-anywhere)")
    front = []
    for crit in ("expected", "worst"):
        for a in np.round(np.arange(0, 1.01, 0.1), 2):
            o = robust_local_search(net, P, syn, a, crit, restarts=15, scope=SCOPE).open
            front.append(dict(criterion=crit, alpha=float(a), depots=", ".join(net.names[j] for j in o),
                              normal_avg_km=weighted_distance(net, o) / pop, **ys.score(o)))
    front = pd.DataFrame(front)
    front.to_csv(OUT / "frontier.csv", index=False)
    R["frontier"] = front.to_dict("records")

    # 6. sensitivity: synthetic magnitude, footprint factor, number of depots
    log("6/8 sensitivity")
    sens = []
    for m in (6.8, 7.0, 7.2, 7.5):
        o = robust_local_search(net, P, synthetic_scenarios(net, m), ALPHA, "worst", restarts=15,
                                scope=SCOPE).open
        sens.append(dict(kind="synthetic magnitude", value=m, depots=", ".join(net.names[j] for j in o),
                         normal_avg_km=weighted_distance(net, o) / pop, **ys.score(o)))
    for kf in (1.0, 1.3, 1.6):
        o = robust_local_search(net, P, synthetic_scenarios(net, SYN_MAG, kf), ALPHA, "worst",
                                restarts=15, scope=SCOPE).open
        ys_k = Yardstick(net, historical_scenarios(net, kf))
        ys_k.base = ys_k.score(pm)
        sens.append(dict(kind="footprint factor", value=kf, depots=", ".join(net.names[j] for j in o),
                         normal_avg_km=weighted_distance(net, o) / pop, **ys_k.score(o)))
    for p in range(3, 11):
        for name, o in (("p-median", p_median(net, p).open),
                        ("quake-anywhere worst", robust_local_search(net, p, syn, ALPHA, "worst",
                                                                     restarts=12, scope=SCOPE).open)):
            sens.append(dict(kind=f"depots: {name}", value=p, depots=", ".join(net.names[j] for j in o),
                             normal_avg_km=weighted_distance(net, o) / pop, **ys.score(o)))
    sens = pd.DataFrame(sens)
    sens.to_csv(OUT / "sensitivity.csv", index=False)
    R["sensitivity"] = sens.to_dict("records")

    # 7. bootstrap stability of the quake-anywhere worst-case choice
    log("7/8 bootstrap stability")
    rng = np.random.default_rng(42)
    freq = np.zeros(net.n)
    B = 40
    for b in range(B):
        idx = rng.integers(0, len(syn), len(syn))
        bs = [Scenario(f"{syn[i].name}#{n}", syn[i].affected) for n, i in enumerate(idx)]
        for j in robust_local_search(net, P, bs, ALPHA, "worst", restarts=8, seed=b, scope=SCOPE).open:
            freq[j] += 1
    boot = pd.DataFrame(dict(province=net.names, selected_pct=100 * freq / B))
    boot = boot[boot.selected_pct > 0].sort_values("selected_pct", ascending=False)
    boot.to_csv(OUT / "bootstrap_selection.csv", index=False)
    R["bootstrap"] = dict(B=B, rows=boot.to_dict("records"))

    # 8. reported AFAD network (27 depots)
    log("8/8 reported AFAD network")
    afad = [net.index(n) for n in AFAD_REPORTED]
    p27 = p_median(net, len(afad)).open
    r27 = robust_local_search(net, len(afad), syn, ALPHA, "worst", restarts=4, scope=SCOPE).open
    R["afad"] = [describe(net, ys, k, lab, "afad", o, q2023) for k, lab, o in
                 (("afad", "AFAD as reported (27)", afad), ("pm27", "p-median (27)", p27),
                  ("any27", "quake-anywhere worst case (27)", r27))]
    pd.DataFrame([{**{k: v for k, v in r.items() if k not in ("hist", "q2023", "depots")},
                   "depots": ", ".join(r["depots"]), **{f"hist_{k}": v for k, v in r["hist"].items()},
                   **{f"q2023_{k}": v for k, v in r["q2023"].items()}} for r in R["afad"]]).to_csv(
        OUT / "afad_network.csv", index=False)

    R["meta"]["runtime_s"] = round(time.time() - t0)
    (OUT / "results.json").write_text(json.dumps(R, ensure_ascii=False, indent=1, default=float),
                                      encoding="utf-8")
    write_summary(R)
    log(f"done in {R['meta']['runtime_s']} s")


def write_summary(R: dict) -> None:
    f = lambda x, d=0: f"{x:,.{d}f}"  # noqa: E731
    s = lambda x: f"{x:+.1f}%"  # noqa: E731
    m = R["meta"]
    md = ["# Results", "",
          f"p = {m['p']} depots, alpha = {m['alpha']}. Test set: {m['n_hist']} historical earthquakes "
          f"(1939-2023, M >= 6.5). OSRM road distances, TÜİK 2025 population ({f(m['population_total'])}). "
          f"Disaster cost = road km from the nearest surviving depot to the affected provinces, "
          f"population-weighted, summed over all {m['n_hist']} events (\"person-km\").", "",
          "## Model comparison", "",
          "| model | depots | normal avg km | person-km vs p-median | major quakes (M>=7.4) | "
          "affected people > 6 h | events with depot loss | 2023: depots lost | 2023: max h |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in R["models"]:
        h = r["hist"]
        md.append(f"| {r['label']} | {', '.join(r['depots'])} | {f(r['normal_avg_km'])} | "
                  f"{s(h['personkm_vs_pm_pct'])} | {s(h['big_vs_pm_pct'])} | {f(h['late_pct'], 1)}% | "
                  f"{h['events_with_loss']} | {r['q2023']['lost']} | {f(r['q2023']['max_h'], 1)} |")
    md += ["", "History-trained rows are in-sample (they saw these events). Quake-anywhere rows "
           "never saw a historical event.", "",
           "## Leave-one-earthquake-out (history-trained models)", "",
           "| criterion | person-km vs p-median on unseen events | better / equal / worse (±1 km) | "
           "people > 6 h vs p-median |", "|---|---:|---:|---:|"]
    for crit, v in R["loo"]["summary"].items():
        md.append(f"| {crit} | {s(v['personkm_vs_pm_pct'])} | {v['better']} / {v['equal']} / "
                  f"{v['worse']} | {s(v['late_vs_pm_pct'])} |")
    c = R["cutoff"]
    md += ["", "## Cut-off test: plan with 1939-1998 only, score on 1999-2023", "",
           f"History-1998 depots: {', '.join(c['depots'])}. Person-km on later events vs p-median: "
           f"history-1998 {s(c['hist1998_vs_pm_pct'])}, quake-anywhere {s(c['anywhere_vs_pm_pct'])}.", "",
           "| event | history-1998 km | quake-anywhere km | p-median km | depots lost (h / a / p) |",
           "|---|---:|---:|---:|---:|"]
    for r in c["rows"]:
        md.append(f"| {r['event']} | {f(r['hist1998_aff_km'])} | {f(r['anywhere_aff_km'])} | "
                  f"{f(r['pm_aff_km'])} | {r['hist1998_lost']} / {r['anywhere_lost']} / {r['pm_lost']} |")
    md += ["", "## Out-of-sample frontier (quake-anywhere, worst case)", "",
           "| alpha | depots | normal avg km | person-km vs p-median | people > 6 h |",
           "|---:|---|---:|---:|---:|"]
    for r in R["frontier"]:
        if r["criterion"] == "worst":
            md.append(f"| {r['alpha']:.1f} | {r['depots']} | {f(r['normal_avg_km'])} | "
                      f"{s(r['personkm_vs_pm_pct'])} | {f(r['late_pct'], 1)}% |")
    md += ["", "## Number of depots", "", "| model | p | normal avg km | person-km vs p-median(5) | "
           "people > 6 h |", "|---|---:|---:|---:|---:|"]
    for r in R["sensitivity"]:
        if r["kind"].startswith("depots"):
            md.append(f"| {r['kind'][8:]} | {int(r['value'])} | {f(r['normal_avg_km'])} | "
                      f"{s(r['personkm_vs_pm_pct'])} | {f(r['late_pct'], 1)}% |")
    md += ["", "## Bootstrap stability (quake-anywhere worst case, 40 resamples)", "",
           "| province | selected in % of resamples |", "|---|---:|"]
    md += [f"| {r['province']} | {f(r['selected_pct'])}% |" for r in R["bootstrap"]["rows"]]
    md += ["", "## Reported AFAD network (27 depots) vs optimised 27-depot networks", "",
           "| network | normal avg km | normal max h | person-km vs p-median(5) | affected people > 6 h "
           "| 2023 depots lost |", "|---|---:|---:|---:|---:|---:|"]
    for r in R["afad"]:
        md.append(f"| {r['label']} | {f(r['normal_avg_km'])} | {f(r['normal_max_h'], 1)} | "
                  f"{s(r['hist']['personkm_vs_pm_pct'])} | {f(r['hist']['late_pct'], 1)}% | "
                  f"{r['q2023']['lost']} |")
    md += ["", "Other tables: `sensitivity.csv`, `calibration.csv`, `frontier.csv`."]
    (OUT / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
