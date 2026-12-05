# Facility Location for Disaster Logistics (Türkiye)

Where should Türkiye put 5 disaster-relief depots so that they still work when an earthquake destroys some of them?

This project compares eight location models on Türkiye's 81 provinces. It uses real road distances and the official 2025 population. Every model is then scored on the same test: **33 destructive earthquakes from 1939 to 2023**. In each earthquake, depots inside the damaged area are lost, and every affected province has to be served from its nearest surviving depot.

**Interactive dashboard (Turkish):** open [`docs/dashboard.html`](docs/dashboard.html) in a browser. It has the map, every scenario, and all of the validation charts.

## Key findings

1. **Planning against past earthquakes does not protect against the next one.** A model tuned to the 2023 Kahramanmaraş earthquake looks excellent on 2023. Models trained on all 33 historical events also look good on those same events. But when each earthquake is hidden from the model and used as a test (leave-one-out), the gain disappears:
   - The *expected-cost* model is **6% worse** than the plain p-median on the earthquakes it has not seen.
   - A model planned in 1998 does **14% worse** than the p-median on the 1999–2023 earthquakes.
2. **Planning for "an earthquake can hit anywhere" generalises better, but it has a price.** This model is trained only on synthetic M7.0 earthquakes centred on each province, and never sees a real one. On the 33 real earthquakes, its worst-case version:
   - cuts affected person-km by **12.5%** (by **18%** for the M≥7.4 events);
   - lowers the share of affected people more than 6 hours' drive from relief from **6.3% to 4.4%**.

   The price is **21% more** distance on a normal day (161 → 194 km per person). On the 1999–2023 events alone it only breaks even with the p-median, so this gain is moderate, not decisive.
3. **There is no stable "best 5 provinces".** In 40 bootstrap resamples, only İstanbul (85%) and Afyonkarahisar (65%) are picked consistently. The other three slots move around. The design principle is stable; the exact list of provinces is not.
4. **More depots beat clever placement.** With 7 depots, the hazard-agnostic model cuts affected person-km by 28% and leaves 2% of affected people beyond 6 hours. With 27 depots, the size of AFAD's regional depot network, nobody in any historical scenario is more than 6 hours from a surviving depot, even though 5 of AFAD's 27 depots lie inside the 2023 disaster area.

The project's first version reported a 57% gain. That figure came from tuning the network to the very earthquake it was then tested on. This version retracts it.

## Results (p = 5, alpha = 0.5)

| Model | Depots | Normal avg km | Affected person-km vs p-median | Affected people > 6 h | 2023: depots lost |
|---|---|---:|---:|---:|---:|
| p-median | Adana, Ankara, Diyarbakır, İstanbul, İzmir | 161 | baseline | 6.3% | 2 |
| p-center | Adana, Denizli, Kocaeli, Muş, Samsun | 196 | +10.5% | 33.9% | 1 |
| MCLP (250 km) | Denizli, Diyarbakır, Aksaray, Yalova, Osmaniye | 191 | −3.0% | 26.7% | 2 |
| v1: tuned to 2023 only *(hindsight)* | Ankara, Bingöl, Mersin, İstanbul, İzmir | 169 | −3.3% | 8.8% | 0 |
| History-trained, expected *(in-sample)* | Bitlis, İstanbul, İzmir, Kahramanmaraş, Kırıkkale | 164 | −7.7% | 5.9% | 1 |
| History-trained, worst case *(in-sample)* | Afyonkarahisar, İstanbul, Mardin, Muş, Kırıkkale | 205 | −17.4% | 2.0% | 0 |
| Quake-anywhere, expected *(out-of-sample)* | Erzurum, İstanbul, Kahramanmaraş, Uşak, Kırıkkale | 173 | −5.3% | 11.0% | 1 |
| **Quake-anywhere, worst case** *(out-of-sample)* | Adıyaman, Afyonkarahisar, İstanbul, Muş, Tokat | 194 | **−12.5%** | **4.4%** | 1 |

In-sample rows saw the historical earthquakes during optimisation; their scores are optimistic. Their leave-one-out scores (+6.0% for expected, −5.4% for worst case) are the honest numbers.

The full tables are in [`results/summary.md`](results/summary.md): leave-one-out, the 1998 cut-off test, the alpha frontier, the number-of-depots sweep, bootstrap stability, the AFAD comparison, and the sensitivity analysis.

## Method

- **Models** (`src/facloc/`):
  - p-median, p-center and MCLP, solved as MILPs (OR-Tools/SCIP).
  - A **scenario-robust p-median** (`robust.py`). One depot set must serve a normal day and every disaster scenario. In a scenario, depots inside the footprint are lost and provinces are re-assigned to the nearest surviving depot. The objective is `(1 − α)·normal + α·disaster`. The disaster part is either the *expected* or the *worst-case* scenario cost: population-weighted road km from surviving depots to the affected provinces.
  - The expected version is the deterministic equivalent of a two-stage stochastic p-median (Rawls & Turnquist 2010; Döyen et al. 2012). Losing depots follows the reliability idea of Snyder & Daskin (2005).
- **Solvers.** The robust model is solved exactly with HiGHS (`scipy.optimize.milp`). For the hundreds of re-solves in validation it uses Teitz–Bart vertex substitution with random restarts. Tests check both against brute-force enumeration. On a full-size instance (81 provinces, 33 scenarios, system-wide cost variant), HiGHS proved the heuristic's answer optimal in 41 s (`results/verification_milp.json`). The recommended worst-case model has 81 synthetic scenarios, and on it HiGHS did not finish within 25 minutes. Its best feasible solution (objective 481) was far worse than the heuristic's (319), so that solution is good but not proven optimal.
- **Earthquake footprints** (`scenarios.py`). A province is affected if its centre lies within `1.3 × L(M)` of the epicentre, where `L(M)` is the Wells & Coppersmith (1994) surface-rupture length. The factor 1.3 was calibrated on the two events that have official province lists:
  - 2023: 9 of 11 provinces found, Jaccard 0.82;
  - 1999 İzmit: Jaccard 0.67.

  This is a coarse proxy, not a hazard model.
- **Validation:**
  - leave-one-earthquake-out;
  - a 1998 cut-off test (plan with 1939–1998, score on 1999–2023);
  - a fully out-of-sample model trained on synthetic quakes only;
  - bootstrap stability.

## Data

| File | Content | Source |
|---|---|---|
| `data/provinces.csv` | 81 provinces: centre coordinates, population 2025 and 2022 | TÜİK ADNKS; sums match the national totals exactly (86,092,168 / 85,279,553). See `data/SOURCES_population.md` |
| `data/road_km.csv`, `road_hours.csv` | 81×81 driving distance and time | OSRM on OpenStreetMap, queried 2026-12-03 |
| `data/earthquakes.csv` | 34 epicentres (33 events, M ≥ 6.5, 1939–2023) | Wikipedia *List of earthquakes in Turkey* and the event articles; URL per row |

Road distances confirm the old `1.3 × great-circle` assumption on average (median ratio 1.32). Individual pairs, however, range from 1.18 to 1.66.

## Limitations

- **Province level only.** Each province is one point. District-level demand would change the details.
- **No post-quake road damage.** Travel times are normal-day OSRM times, so access inside the damage area is understated.
- **Location only.** The model has no capacity, inventory, fleet or routing. It answers "which provinces", not "how much stock".
- **Hazard weighting is a proxy.** The main model treats synthetic quakes as equally likely everywhere. Weighting them by the ESHM20 hazard map (`scripts/run_hazard.py`) helps mildly (expected-cost model: -8.0 % vs -5.3 % disaster load) and fades under strong weighting; hazard at a province centre is not a fault-source model.
- **AFAD list from depot maps.** The 27 AFAD depots are read off the depot maps in AFAD's 2024 and 2025 activity reports (`data/afad_depots_verified.csv`); sizes and stock are unknown. The comparison does not judge AFAD's performance.

This is decision support for comparing network designs under one simplified yardstick, not an operational plan.

## Usage

```bash
pip install -r requirements.txt
python scripts/run_study.py        # ~15 min, writes results/
python scripts/build_dashboard.py  # writes docs/dashboard.html
python -m pytest tests/ -q         # 34 tests
```

## Literature

See [`docs/literature.md`](docs/literature.md). It lists 25 verified references: classical location models, humanitarian facility location, facility reliability, and studies specific to Türkiye.

## License

MIT
