"""Relief-depot location study for Türkiye (81 provinces).

Writes results/summary.md, results/*.csv and SVG maps. Runtime ~1-2 min (SCIP).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from facloc import (EARTHQUAKE_2023, covered_population, disaster_cost, load_network,  # noqa: E402
                    map_svg, max_distance, mclp, p_center, p_median, scenario_p_median,
                    weighted_distance)

P = 5
RADIUS = 250  # km, roughly a 3-4 h truck drive


def main() -> None:
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    net = load_network()
    pop = net.demand.sum()
    aff = [net.index(n) for n in EARTHQUAKE_2023]

    # --- p sweep for the p-median
    sweep = []
    for p in range(1, 11):
        s = p_median(net, p)
        sweep.append(dict(p=p, avg_km=s.objective / pop, max_km=max_distance(net, s.open),
                          depots=", ".join(s.names(net))))
    pd.DataFrame(sweep).to_csv(out / "p_median_sweep.csv", index=False)

    # --- model comparison at p = 5
    sols = [p_median(net, P), p_center(net, P), mclp(net, P, RADIUS),
            scenario_p_median(net, P, aff, surge=3.0, disaster_weight=0.5)]
    rows = []
    for s in sols:
        dw, dmax = disaster_cost(net, s.open, aff)
        rows.append(dict(model=s.model, depots=", ".join(s.names(net)),
                         avg_km=weighted_distance(net, s.open) / pop,
                         max_km=max_distance(net, s.open),
                         covered_pct=100 * covered_population(net, s.open, RADIUS) / pop,
                         depots_in_quake_zone=sum(j in aff for j in s.open),
                         disaster_weighted=dw, disaster_max_km=dmax))
        (out / f"map_{s.model.split('(')[0].lower()}.svg").write_text(
            map_svg(net, s.open, s.assign, f"{s.model}, p={P}", affected=aff))
    df = pd.DataFrame(rows)
    base = df.loc[0, "disaster_weighted"]
    df["disaster_cost_vs_pmedian_pct"] = 100 * (df["disaster_weighted"] / base - 1)
    df.to_csv(out / "model_comparison.csv", index=False)

    md = ["# Results", "", f"p = {P} depots, coverage radius {RADIUS} km, road factor 1.3.", "",
          "## Model comparison", "",
          "| model | depots | avg km / person | max km | pop. within 250 km | depots in 2023 quake zone | disaster max km | disaster cost vs p-median |",
          "|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in df.itertuples():
        md.append(f"| {r.model} | {r.depots} | {r.avg_km:.0f} | {r.max_km:.0f} | "
                  f"{r.covered_pct:.1f}% | {r.depots_in_quake_zone} | {r.disaster_max_km:.0f} | "
                  f"{r.disaster_cost_vs_pmedian_pct:+.0f}% |")
    md += ["", "## p-median: number of depots", "", "| p | avg km / person | max km | depots |",
           "|---:|---:|---:|---|"]
    md += [f"| {r['p']} | {r['avg_km']:.0f} | {r['max_km']:.0f} | {r['depots']} |" for r in sweep]
    (out / "summary.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
