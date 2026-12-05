# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[semantic versioning](https://semver.org/).

## [2.1.0] - 2026-12-05

### Added
- **Seismic-hazard weighting** of the quake-anywhere scenarios from ESHM20 (`hazard.py`,
  `scripts/run_hazard.py`, `results/hazard/`, report `docs/reports/A_deprem_tehlikesi.md`).
  Mild weighting improves the expected-cost model (-8.0 % vs -5.3 % disaster load, lower
  normal-day cost); strong weighting pulls it back to the p-median. Main finding unchanged.
- **District-level demand** (973 districts), **AFAD-verified depot list**, planning extensions
  (expansion, relocation, road degradation, 72-hour supply feasibility; `scripts/run_extensions.py`).
- Dashboard sections for hazard weighting and degraded roads in 2023.
- Main study re-run with the AFAD depot list from the 2024/2025 activity reports (Hatay, Kocaeli
  replaced by İstanbul, Rize): AFAD normal-day distance 64.1 -> 49.8 km, depots lost in 2023
  6 -> 5. All other results unchanged.

### Changed
- Lint clean across the new modules (formatting only, no behaviour change); 67 tests.

## [2.0.0] - 2026-12-03

Branch `v2-robust-study`. A validated rewrite of the study; results are **not comparable** with v1.

### Added
- Real **OSRM road distances and driving times** (81×81, OpenStreetMap) replacing
  great-circle × 1.3 (`data/road_km.csv`, `data/road_hours.csv`).
- **Official TÜİK ADNKS 2025 and 2022 populations**; sums match the national totals exactly
  (`data/SOURCES_population.md`).
- **Earthquake catalogue**: 33 destructive events, M ≥ 6.5, 1939–2023 (`data/earthquakes.csv`) and a
  rupture-length damage-footprint rule calibrated on the 2023 and 1999 official province lists
  (`scenarios.py`).
- **Scenario-robust p-median** (`robust.py`) with expected and worst-case criteria, exact MILP
  (HiGHS via SciPy) and a Teitz–Bart heuristic, both verified against brute force.
- **Quake-anywhere** model trained only on synthetic earthquakes (fully out-of-sample).
- **Validation**: leave-one-earthquake-out, 1998 cut-off test, α frontier, number-of-depots sweep,
  bootstrap stability, sensitivity analysis, full-size MILP verification of the heuristic,
  comparison with the reported 27-depot AFAD network.
- Interactive **Turkish dashboard** (`docs/dashboard.html`) and verified literature review
  (`docs/literature.md`).
- Reproducibility tooling: `pyproject.toml` (installable package `facloc`), ruff lint
  configuration, CI matrix on Python 3.11–3.13 with lint + tests, GitHub Pages workflow,
  `Makefile`, `CITATION.cff`, model card and data card.

### Changed
- Disaster cost is measured on the affected provinces (person-km from surviving depots).
- Test suite grows from 12 to 34 tests.
- Code style fixes from ruff (import order, line length, unused variables); no behaviour change.

### Retracted
- **The v1 claim of a 57 % disaster-cost reduction is withdrawn.** v1 tuned the network to the
  2023 Kahramanmaraş earthquake and then tested it on the same earthquake (hindsight). Under honest
  out-of-sample tests, history-trained models do not beat the p-median (+6.0 % leave-one-out,
  +13.6 % in the 1998 cut-off test); the best out-of-sample design gains about 12.5 % on the
  historical events at a 21 % higher normal-day distance.

## [1.0.0] - 2026-11-12

First version.

### Added
- Four location models on Türkiye's 81 provinces, solved as MILPs with OR-Tools/SCIP: p-median,
  p-center, MCLP (250 km) and a scenario p-median weighting normal and 2023-earthquake cost 50/50.
- Single stress test: the 6 February 2023 Kahramanmaraş earthquakes (11 provinces, depots lost,
  demand ×3).
- **Haversine (great-circle) distances × 1.3** road-circuity factor; approximate province-centre
  coordinates and approximate, rounded populations.
- SVG maps, p = 1..10 sweep, 12 tests (brute-force checks on a 14-province subset), CI on
  Python 3.11.
- Reported a **57 %** lower disaster cost for the scenario p-median — *retracted in 2.0.0*.

[2.0.0]: https://github.com/Umutcagn/facility-location-disaster-logistics/compare/v1.0.0...v2.0.0
[1.0.0]: https://github.com/Umutcagn/facility-location-disaster-logistics/releases/tag/v1.0.0
