# Model card: scenario-robust relief-depot location for Türkiye

| | |
|---|---|
| Package | `facloc` 2.0.0 (`src/facloc/`) |
| Study script | `scripts/run_study.py` (writes `results/`) |
| Author | Umutcan Kırımlı |
| Date | 2026-12-03 |
| Licence | MIT (code). Data licences: see [`data_card.md`](data_card.md) |

## 1. What the model does

Given the 81 Turkish provinces (each represented by one point), it chooses `p` provinces (default
`p = 5`) to host disaster-relief depots. It compares eight designs:

- classical models: **p-median** (minimise population-weighted distance), **p-center** (minimise
  the largest distance), **MCLP** (maximise population within 250 km), all solved as MILPs with
  OR-Tools/SCIP;
- the **v1 scenario p-median** tuned to the 2023 Kahramanmaraş earthquake only (kept as a
  hindsight baseline);
- a **scenario-robust p-median** (`robust.py`): one depot set must serve a normal day and every
  disaster scenario. In a scenario, depots inside the damage footprint are lost and each province
  is served from its nearest surviving depot. Objective: `(1 − α)·normal + α·disaster`, where the
  disaster term is the *expected* or *worst-case* scenario cost. It is trained either on the
  historical catalogue ("history-trained", in-sample) or on synthetic M7.0 earthquakes centred on
  every province ("quake-anywhere", never sees a real event).

## 2. Intended use

- **Intended:** research and **decision support** — comparing network designs under one common,
  simplified yardstick; teaching; a starting point for a fuller study.
- **Not intended:** an operational plan, a recommendation of specific depot sites to AFAD or any
  authority, real-time response, inventory or fleet planning, or any judgement of AFAD's existing
  network. The outputs answer "which kind of network is more resilient under these assumptions",
  not "where to build".

## 3. Intended users

Operations-research / industrial-engineering students and researchers, humanitarian-logistics
analysts, and reviewers of this project. Users are expected to read the limitations below before
quoting any number.

## 4. Inputs

| Input | Description |
|---|---|
| `data/provinces.csv` | 81 province-centre coordinates; TÜİK ADNKS population 2025 (demand weight) and 2022 |
| `data/road_km.csv`, `data/road_hours.csv` | 81×81 OSRM driving distance and time (normal, undamaged road network) |
| `data/earthquakes.csv` | 34 epicentres of 33 destructive events, M ≥ 6.5, 1939–2023 |
| Parameters | `p = 5`, `α = 0.5`, surge factor 3.0 (`SURGE`), footprint factor `k = 1.3` (`K_FOOTPRINT`), synthetic magnitude 7.0, 6-hour threshold, 250 km coverage radius |

Details, sources and licences of each file: [`data_card.md`](data_card.md).

## 5. Outputs

- Selected depot provinces per model (`results/model_comparison.csv`, `results/results.json`).
- Metrics: normal-day average km per person; population-weighted road km from surviving depots to
  affected provinces summed over 33 events ("person-km"), also for M ≥ 7.4 events; share of affected
  people more than 6 h from relief; depots lost per event.
- Validation tables, sensitivity tables, SVG maps (`results/`) and a static Turkish dashboard
  (`docs/dashboard.html`).

## 6. Key assumptions

1. **Province = one point.** Demand is the whole provincial population at the province centre.
2. **Damage footprint rule.** A province is affected if its centre lies within `k · L(M)` of an
   epicentre, `L(M)` = Wells & Coppersmith (1994) surface-rupture length, `k = 1.3` calibrated on
   the only two events with official province lists (2023: Jaccard 0.82; 1999 İzmit: 0.67). It is
   a coarse proxy, not a seismic hazard or damage model.
3. **Depots inside the footprint are completely lost;** depots outside are fully available.
4. **Roads are undamaged** (normal-day OSRM times), also inside the disaster area.
5. **Demand surge** of 3× in affected provinces (system-wide cost variant); the headline metric
   uses only the affected provinces.
6. **Synthetic earthquakes are equally likely everywhere** (no hazard weighting).
7. **No capacity, inventory, fleet or routing.** Location only.

## 7. Validation performed

All numbers below are from [`results/summary.md`](../results/summary.md).

| Check | What was done | Result |
|---|---|---|
| Solver correctness | p-median, p-center, MCLP and the robust model (MILP and heuristic, both criteria, both cost scopes) compared with **brute-force enumeration** on small instances in `tests/` | All match (34 automated tests, run in CI) |
| Heuristic vs exact MILP, full size | Teitz–Bart heuristic vs HiGHS MILP on 81 provinces, 33 scenarios, expected criterion, system-wide cost | HiGHS proved the heuristic's answer **optimal** (41 s) — `results/verification_milp.json` |
| Heuristic vs MILP, recommended model | 81 synthetic scenarios, worst-case criterion | HiGHS did **not** finish in ~25 min; its best feasible objective (481) was worse than the heuristic's (319). The heuristic answer is good but **not proven optimal** — `results/verification_milp_anywhere_worst.json` |
| Footprint calibration | `k` swept 0.8–2.0 against official lists | `k = 1.3` best mean Jaccard (0.74) — `results/calibration.csv` |
| Leave-one-earthquake-out | Each event hidden in turn; history-trained model re-solved on the other 32 and scored on the hidden one | Expected criterion **+6.0 %** person-km vs p-median (worse); worst-case −5.4 % but +77.8 % more people beyond 6 h |
| 1998 cut-off | Plan with 1939–1998 events only, score on 1999–2023 | History-1998 model **+13.6 %** vs p-median; quake-anywhere +0.2 % (break-even) |
| Fully out-of-sample model | Quake-anywhere worst case, trained on synthetic quakes only, scored on all 33 real events | −12.5 % person-km (−18.2 % for M ≥ 7.4), share > 6 h 6.3 % → 4.4 %, at +21 % normal-day distance (161 → 194 km) |
| Bootstrap stability | 40 resamples of the synthetic scenario set | Only İstanbul (85 %) and Afyonkarahisar (65 %) are stable; the other three depots vary |
| Sensitivity | Synthetic magnitude 6.8–7.5, footprint factor 1.0–1.6, `p` = 3–10, α = 0–1 | Results depend on these choices (e.g. with footprint factor 1.0 the quake-anywhere design is +3.4 % vs p-median instead of −12.5 %) — `results/sensitivity.csv`, `results/frontier.csv` |

**Retraction.** Version 1.0.0 reported a 57 % disaster-cost reduction. That model was tuned to the
2023 earthquake and then tested on the same earthquake; the figure is retracted (see
[`CHANGELOG.md`](../CHANGELOG.md)).

## 8. Known limitations

- **Province-level aggregation** hides large within-province differences, especially in mountainous
  eastern provinces.
- **No post-earthquake road damage, congestion or bridge failures;** access inside the damage area
  is understated.
- **Footprint proxy** is calibrated on only two events and ignores fault geometry, soil, building
  stock and directivity; magnitude types in the catalogue are mixed (Mw, Ms, unspecified).
- **Uniform synthetic hazard;** weighting by the AFAD seismic hazard map is the natural next step.
- **Small test set** (33 events, many of them on the North Anatolian Fault); a single large event
  can move the totals noticeably, so differences of a few percent should not be over-interpreted.
- **No stable "best five provinces"** (bootstrap); the design principle is more robust than the list.
- **Heuristic optimality** of the recommended worst-case model is not proven.
- **Earthquakes only;** floods, wildfires, landslides and compound events are not modelled.
- **AFAD comparison** uses a 27-depot list from 2014–2019 secondary sources, not an official list.

## 9. Ethical considerations

- **Life-safety domain.** Relief logistics decisions affect lives. A clean optimisation result can
  look more certain than it is; there is a real risk of **over-trusting the model**. Every output
  must be read together with the validation section: the honest out-of-sample gains are moderate
  (≈ 0–12 %), not dramatic.
- **Equity across regions.** Population-weighted objectives favour dense western provinces;
  sparsely populated eastern provinces with long travel times can be under-served by a p-median
  logic. The project therefore reports the share of affected people beyond 6 hours and worst-case
  metrics alongside averages, but it does not impose an explicit fairness constraint. Any real use
  should examine who ends up farthest from relief, not only the average.
- **Hindsight bias.** Tuning a network to a recent, highly publicised disaster (2023) looks
  convincing but does not generalise; this project's own v1 made that mistake and retracts it.
- **No personal data** is used; all inputs are public aggregate statistics.
- **Not an assessment of AFAD.** Comparisons with the reported AFAD network are illustrative only.

## 10. Maintenance

- Maintainer: Umutcan Kırımlı (GitHub `Umutcagn`). Issues and pull requests on the repository.
- Reproduce: `pip install -e .[dev]`, `make study` (~15 min), `make dashboard`, `make test`.
- CI (`.github/workflows/tests.yml`) runs ruff and the test suite on Python 3.11–3.13 for every push
  and pull request.
- Data refresh: TÜİK publishes ADNKS population each February; OSRM distances should be re-queried
  when the road network changes materially. Changes are recorded in `CHANGELOG.md` with a new
  version number; results in `results/` must be regenerated with `make study` after any data change.
- Versioning follows semantic versioning; cite via `CITATION.cff`.
