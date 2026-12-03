# districts.csv and district road matrices — sources and checks

## data/districts.csv
Columns: `plate,province,district,lat,lon,population` — 973 rows (all districts of Türkiye), ordered by plate.
District ids used elsewhere: `"plate:district"`, e.g. `6:Çankaya`.

### Population — TÜİK ADNKS, 31 Dec 2025 (released 9 Feb 2026)
- Primary: Turkish Wikipedia "Türkiye'nin ilçeleri", table "İlçelerin listesi", column "Nüfus (2025)", fetched 2026-12-03 with
  `https://tr.wikipedia.org/w/api.php?action=parse&page=T%C3%BCrkiye%27nin%20il%C3%A7eleri&prop=wikitext&format=json&formatversion=2`.
  The column cites TÜİK https://veriportali.tuik.gov.tr/tr/press/53899 (archived https://web.archive.org/web/20260214200610/https://veriportali.tuik.gov.tr/tr/press/53899),
  the same release used for `provinces.csv`.
- **One correction:** the list gives Ankara/Kahramankazan 63,134. The 2025 district table of the Wikipedia article "Ankara (il)"
  gives 63,143, which equals its 2024 value 62,060 + the stated change 1,083, and makes Ankara sum to TÜİK's 5,910,320.
  The list value is a digit transposition; 63,143 is used.
- **Check:** after that correction, the district sums equal `provinces.csv` (TÜİK 2025) **exactly for all 81 provinces**;
  national total 86,092,168. The only spelling change: "Hakkâri" → "Hakkari" to match `provinces.csv`.
- Second check (same encyclopedia, so not fully independent): all district values of Ankara (25), Malatya (13), Hatay (15)
  and Gaziantep (9) — 62 districts — appear identically in the 2025 tables of those province articles.

### Coordinates (district centre = town / admin centre, not the area centroid)
- Primary: the geohack link in the same list table (all 973 rows have one).
- Cross-check: each district's own article coordinates via the MediaWiki coordinates API
  (`https://tr.wikipedia.org/w/api.php?action=query&prop=coordinates&titles=...`); 964 of 973 articles have coordinates.
  Median disagreement 0.3 km; 36 districts disagree by > 5 km.
- For those 36, OpenStreetMap Nominatim (`https://nominatim.openstreetmap.org/search?q=<district>, <province>, Türkiye`,
  district boundary → admin centre) arbitrated: the Wikipedia coordinate closer to OSM was kept.
  The list coordinate was wrong in 10 cases and replaced by the article coordinate:

| Province | District | List (wrong) | Article (used) | OSM | Gap km |
|---|---|---|---|---|---:|
| Bitlis | Adilcevaz | 38.4022, 42.1081 | 38.8061, 42.7464 | 38.8043, 42.7346 | 71.4 |
| Bolu | Gerede | 40.7211, 32.0622 | 40.8006, 32.1986 | 40.7987, 32.2009 | 14.5 |
| Denizli | Kale | 37.9172, 29.1219 | 37.4392, 28.8453 | 37.4438, 28.8463 | 58.5 |
| Hakkari | Yüksekova | 37.3075, 44.5722 | 37.5700, 44.2800 | 37.5718, 44.2822 | 39.0 |
| Hatay | Defne | 36.4903, 36.1942 | 36.1997, 36.1542 | 36.1952, 36.1477 | 32.5 |
| İstanbul | Bağcılar | 40.9803, 28.7217 | 41.0406, 28.8261 | 41.0346, 28.8568 | 11.0 |
| Kocaeli | Kartepe | 40.6889, 29.6167 | 40.6883, 30.0144 | 40.7454, 30.0113 | 33.5 |
| Manisa | Selendi | 38.7353, 27.5717 | 38.7000, 28.9000 | 38.7434, 28.8702 | 115.3 |
| Mersin | Çamlıyayla | 36.1053, 32.9742 | 37.1703, 34.6083 | 37.1665, 34.5934 | 187.8 |
| Van | Çaldıran | 38.0453, 44.0161 | 39.1419, 43.9139 | 39.1355, 43.9029 | 122.3 |

  In the other 26 cases the list was right (within 0.5 km of OSM) and the article coordinate was rounded or wrong.
  The 9 districts without article coordinates were checked against OSM directly (all within ~1 km, except Şırnak
  Merkez, where the list point is the city itself).
- Results: all points inside the Türkiye bounding box; no duplicate points; distance to own province centre
  (`provinces.csv`) max 181 km (Mersin/Anamur), none > 200 km; 5 > 150 km (Anamur, Bozyazı, Tufanbeyli, Gazipaşa,
  Halkapınar) — all real far-flung districts.

## data/road_district_km.csv, data/road_district_hours.csv
- Rows = district id (`plate:district`, districts.csv order); columns = the 81 province names in `provinces.csv` order.
  Value = OSRM driving distance (km) / time (hours) **from the province centre (depot) to the district centre**.
- Source: public OSRM demo server, `https://router.project-osrm.org/table/v1/driving/{81 provinces;≤60 districts}?sources=0..80&destinations=...&annotations=distance,duration`,
  17 calls, 1.5 s apart, queried 2026-12-03. Province coordinates are those of `provinces.csv` (same as `road_km.csv`).
- Snapping: no district snapped > 5 km. Largest: Adalar 2.0 km (islands), Selendi 1.3 km, then ≤ 0.15 km; median 11 m.
  Province centres: max 131 m.
- **Adalar (34:Adalar, 17,489 people, the Princes' Islands) has no road connection: its row is empty (NaN).**
  `facloc.districts.load_district_matrices()` substitutes the row of the nearest district with road values (Maltepe; ferry not modelled).
- Consistency: Çankaya→İstanbul 444.6 km vs province matrix Ankara→İstanbul 442.6 km; Bağlar→Ankara 1012 vs 1016 km.
