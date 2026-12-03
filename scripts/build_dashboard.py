"""Build docs/dashboard.html from results/results.json and the road matrices (no server needed)."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    data = json.loads((ROOT / "results" / "results.json").read_text(encoding="utf-8"))
    names = [p["name"] for p in data["provinces"]]
    for key, fname, nd in (("road_km", "road_km.csv", 1), ("road_h", "road_hours.csv", 2)):
        m = pd.read_csv(ROOT / "data" / fname, index_col=0).loc[names, names]
        data[key] = m.round(nd).to_numpy().tolist()      # rows = origin depot
    tpl = (ROOT / "docs" / "dashboard_template.html").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"), default=float)
    payload = payload.replace("</", "<\\/").replace("Infinity", "null").replace("NaN", "null")
    out = ROOT / "docs" / "dashboard.html"
    out.write_text(tpl.replace("/*DATA*/null", payload), encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
