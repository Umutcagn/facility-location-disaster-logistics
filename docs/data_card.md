# Data card

Describes every input file in `data/` as of version 2.0.0 (2026-12-03). Files added later must be
added here with the same fields.

**Licence summary.** The code is MIT. The data files are *not* all MIT: road matrices are derived
from OpenStreetMap (**ODbL 1.0**), the earthquake catalogue is compiled from Wikipedia (**CC BY-SA
4.0**), and population figures are official TÜİK statistics (public; cite TÜİK). Re-users must
respect those terms (attribution; share-alike for derived databases/texts).

---

## `data/provinces.csv`

| Field | Value |
|---|---|
| Content | 81 rows, one per province. Columns: `plate` (licence-plate code 1–81), `name`, `lat`, `lon`, `population` (31 Dec 2025), `pop_2022` (31 Dec 2022) |
| Population source | TÜİK Address-Based Population Registration System (ADNKS). 2025: released 9 Feb 2026; 2022: released 6 Feb 2023 (before the earthquake). Values transcribed via Turkish Wikipedia tables that cite TÜİK; full provenance and checks in [`data/SOURCES_population.md`](../data/SOURCES_population.md) |
| Verification | Column sums equal the published national totals exactly (86,092,168 for 2025; 85,279,553 for 2022). Several provinces cross-checked against news coverage of the TÜİK releases. Checked automatically by `tests/test_robust.py::test_population_matches_tuik_totals` |
| Coordinates | Approximate province-centre coordinates, two decimals (≈ 1 km). Carried over from v1.0.0; the original source of the coordinates is **not documented** |
| Licence | TÜİK statistics are public official statistics (cite TÜİK). The Wikipedia tables used as a transcription path are CC BY-SA 4.0 |
| Version / date | Fetched 2026-12-03 |
| Known issues | No TÜİK table was downloaded directly (portal pages could not be fetched as tables); "Hakkari" is spelled as TÜİK writes it; province centre ≠ population centroid; coordinates undocumented |

## `data/road_km.csv` and `data/road_hours.csv`

| Field | Value |
|---|---|
| Content | 81×81 matrices; row = origin (depot), column = destination; first column `from_to` holds the origin name. Driving distance in km (1 decimal) and driving time in hours (3 decimals). Diagonal is 0 |
| Source | OSRM (Open Source Routing Machine) table service on OpenStreetMap road data, car profile, between the province-centre coordinates of `provinces.csv` |
| Licence | Derived from OpenStreetMap: **© OpenStreetMap contributors, ODbL 1.0**. Attribution required; a redistributed derived database must stay under ODbL |
| Version / date | Queried 2026-12-03. The exact OSRM server and OSM extract date were not recorded |
| Orientation | `facloc.data._road_matrix` transposes the file so that `dist[i, j]` = depot `j` → province `i` |
| Verification | `tests/test_robust.py::test_road_matrix_is_plausible`; road / great-circle ratio median 1.32 (range 1.18–1.66), consistent with the 1.3 circuity factor used in v1 |
| Known issues | Normal-day, free-flow times; **no earthquake road damage**, congestion, ferries/closures or truck speed limits; matrices are not symmetric (one-way roads, motorway access; the largest A→B vs B→A difference is ≈ 263 km); snapping of the centre point to the nearest road can add a few km |

## `data/earthquakes.csv`

| Field | Value |
|---|---|
| Content | 34 rows = epicentres of **33 events** (the 2023 Kahramanmaraş event has two main shocks, M7.8 and M7.6, sharing one `event` id). Columns: `event`, `date`, `name`, `lat`, `lon`, `mag`, `mag_type`, `deaths`, `source` |
| Selection | Destructive earthquakes in Türkiye with M ≥ 6.5, 1939–2023 |
| Source | English Wikipedia "List of earthquakes in Turkey" and, for a few events (1939 Erzincan, 1999 İzmit, 1999 Düzce), the individual event articles; one URL per row |
| Licence | Wikipedia text and tables: **CC BY-SA 4.0** (attribution, share-alike) |
| Version / date | Compiled 2026-12-03 from the then-current Wikipedia pages (revision IDs not recorded) |
| Known issues | Mixed magnitude types (`Mw`, `Ms`, `unspecified`) although the rupture-length formula assumes Mw; epicentre coordinates rounded and not cross-checked against an instrumental catalogue (e.g. AFAD, KOERI, ISC-GEM); death tolls are encyclopedia figures; the catalogue is an *encyclopedia selection*, not a complete or declustered catalogue. Recommended upgrade: replace with ISC-GEM or AFAD catalogue data |

## Files being added in v2.0.0 by other work packages (to be completed)

`data/districts.csv` and any hazard-map inputs were being added in parallel when this card was
written. Each must get a section here (content, source, licence, date, known issues) before release.

## `data/SOURCES_population.md`

Provenance notes for the population columns (URLs, Wikipedia revision IDs, cross-checks). Not a
data file; read it before updating `provinces.csv`.

## Derived data used in code (not files)

- `EARTHQUAKE_2023` (`src/facloc/data.py`): the 11 provinces officially declared disaster areas after
  6 February 2023. Used for footprint calibration.
- `AFAD_REPORTED` (`scripts/run_study.py`): 27 AFAD regional logistics depots read off the
  depot maps of AFAD's 2024 and 2025 activity reports (`data/afad_depots_verified.csv`).
- 1999 İzmit affected provinces: provinces with deaths, Bolu + Düzce combined (Düzce was part of Bolu
  in 1999). Used for calibration only.

## How to refresh

1. Population: take the new ADNKS release (each February), update both the CSV and
   `SOURCES_population.md`, and update the total in the test.
2. Roads: re-query OSRM for the same coordinates; record server, profile and OSM date.
3. Re-run `make study` and `make dashboard`, and add a `CHANGELOG.md` entry.
