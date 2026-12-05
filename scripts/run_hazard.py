"""Unit A: does weighting the synthetic "quake anywhere" scenarios by seismic hazard (ESHM20)
give a better depot network than equal weights? Trained only on synthetic quakes, scored on the
33 historical earthquakes (fully out-of-sample) with the same yardstick as run_study.py.
Writes results/hazard/hazard.json and summary.md. Runtime: a few minutes.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402

from facloc import historical_scenarios, load_network, p_median, robust_local_search  # noqa: E402
from facloc.extensions import historical_score  # noqa: E402
from facloc.hazard import hazard_weighted_synthetic, validate_epicentres  # noqa: E402

OUT = ROOT / "results" / "hazard"
P, ALPHA, SYN_MAG, SCOPE, RESTARTS = 5, 0.5, 7.0, "affected", 30
WEIGHTINGS = {   # label -> kwargs for hazard_weighted_synthetic
    "uniform": dict(method="uniform"),
    "pga^1": dict(method="power", b=1.0),
    "rate>0.2g": dict(method="rate", threshold_g=0.2),
}


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def normal_km(net, open_sites) -> float:
    """Population-weighted average km to the nearest open depot on a normal day."""
    d = net.dist[:, list(open_sites)].min(axis=1)
    return float((net.demand * d).sum() / net.demand.sum())


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    net = load_network()
    hist = historical_scenarios(net)
    pm = p_median(net, P).open
    base = historical_score(net, pm, hist)
    base_normal = normal_km(net, pm)

    log("epicentre check")
    v = validate_epicentres(net)
    ep = v.pop("epicentres")
    J: dict = dict(meta=dict(p=P, alpha=ALPHA, syn_mag=SYN_MAG, scope=SCOPE, n_hist=len(hist)),
                   epicentre_check=v,
                   pmedian=dict(open=[net.names[i] for i in pm], normal_km=base_normal, **base),
                   models=[])
    for label, kw in WEIGHTINGS.items():
        scen = hazard_weighted_synthetic(net, SYN_MAG, **kw)
        for crit in ("expected", "worst"):
            if crit == "worst" and label != "uniform":
                continue   # weights do not enter the worst-case criterion
            log(f"{label} / {crit}")
            o = robust_local_search(net, P, scen, ALPHA, crit, restarts=RESTARTS, scope=SCOPE).open
            s = historical_score(net, o, hist)
            nk = normal_km(net, o)
            J["models"].append(dict(
                weighting=label, criterion=crit, open=sorted(net.names[i] for i in o),
                normal_km=nk, normal_vs_pm_pct=100 * (nk / base_normal - 1),
                personkm_vs_pm_pct=100 * (s["personkm"] / base["personkm"] - 1),
                late_pct=s["late_pct"], events_with_loss=s["events_with_loss"]))

    (OUT / "hazard.json").write_text(json.dumps(J, ensure_ascii=False, indent=1, default=float),
                                     encoding="utf-8")
    ep.to_csv(OUT / "epicentres.csv", index=False)
    write_summary(J)
    log("done")


def write_summary(J: dict) -> None:
    v = J["epicentre_check"]
    md = ["# Unit A: hazard-weighted quake-anywhere scenarios", "",
          f"p = {J['meta']['p']}, alpha = {J['meta']['alpha']}, synthetic M{J['meta']['syn_mag']}; "
          f"scored on {J['meta']['n_hist']} historical earthquakes the models never saw.", "",
          "## Do historical epicentres sit in high-hazard provinces?", "",
          f"- mean PGA475 at epicentral provinces: {v['mean_pga_epicentral']:.3f} g "
          f"(all provinces {v['mean_pga_all_provinces']:.3f} g, population-weighted "
          f"{v['mean_pga_pop_weighted']:.3f} g)",
          f"- share above the national median: {100 * v['share_above_national_median']:.0f} %",
          f"- p-value vs random province: {v['p_uniform']:.4f}; "
          f"vs population: {v['p_population']:.4f}",
          "- Not independent: ESHM20 was built from a catalogue that contains these events.", "",
          "## Networks (change vs p-median; negative = better)", "",
          "| weighting | criterion | depots | disaster person-km | normal-day km | late % "
          "| events with lost depot |",
          "|---|---|---|---|---|---|---|"]
    for m in J["models"]:
        md.append(f"| {m['weighting']} | {m['criterion']} | {', '.join(m['open'])} | "
                  f"{m['personkm_vs_pm_pct']:+.1f} % | {m['normal_vs_pm_pct']:+.1f} % | "
                  f"{m['late_pct']:.1f} | {m['events_with_loss']} |")
    md += ["", f"p-median: {', '.join(J['pmedian']['open'])}"]
    (OUT / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
