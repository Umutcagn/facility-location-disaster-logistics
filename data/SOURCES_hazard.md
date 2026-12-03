# Seismic hazard data (`hazard_provinces.csv`)

## Source

- **Model:** European Seismic Hazard Model 2020 (**ESHM20**), EFEHR model id `81`.
  Danciu L., Nandan S., Reyes C., Basili R., Weatherill G., Beauval C., Rovida A., Vilanova S.,
  Sesetyan K., Bard P.-Y., Cotton F., Wiemer S., Giardini D. (2021). *The 2020 update of the European
  Seismic Hazard Model: Model Overview.* EFEHR Technical Report 001, v1.0.0.
  [doi:10.12686/a15](https://doi.org/10.12686/a15).
  Journal paper: Danciu L. et al. (2024), *The 2020 European Seismic Hazard Model: overview and
  results*, Nat. Hazards Earth Syst. Sci. 24, 3049–3073,
  [doi:10.5194/nhess-24-3049-2024](https://doi.org/10.5194/nhess-24-3049-2024).
  ESHM20 covers the whole of Türkiye; experts from Türkiye (incl. Kandilli Observatory, Boğaziçi
  University) took part in building and reviewing it.
- **Service:** EFEHR Seismic Hazard Services REST API v1 (API version 1.0.0), hosted by the Swiss
  Seismological Service at ETH Zurich. Base URL `https://efehr-services.ethz.ch/hazard/api/v1`,
  documentation `https://efehr-services.ethz.ch/hazard/api/docs` and
  `https://hazard.efehr.org/en/web-services/hazard-curve-data`. (The older hazard.efehr.org API was
  decommissioned on 30 September 2026, according to that page.)
- **Licence:** CC BY 4.0 (stated in the API's OpenAPI description and on the documentation page).
  Attribution: "ESHM20, EFEHR / Swiss Seismological Service, ETH Zurich, doi:10.12686/a15".
- **Access date:** 2026-12-03 (column `accessed`).
- **Cross-check model:** Earthquake Model of the Middle East 2014 (**EMME14**), EFEHR model id `79`
  (Şeşetyan et al. 2018, Bull. Earthquake Eng. 16, 3535–3566), queried the same way.

## Exact requests (one set per province centre from `provinces.csv`)

```
GET {BASE}/maps?lat={lat}&lon={lon}&imt=PGA&modelid=81&poe=0.002103&timespan=1
              &soiltype=rock_vs30_800ms-1&aggregationtype=arithmetic&aggregationlevel=0.5
GET {BASE}/curves?lat={lat}&lon={lon}&imt=PGA&modelid=81&soiltype=rock_vs30_800ms-1
              &aggregationtype=arithmetic&aggregationlevel=0.5
GET {BASE}/maps?lat={lat}&lon={lon}&imt=PGA&modelid=79&poe=0.1&timespan=50
```

`poe=0.002103, timespan=1` is the annual exceedance probability that ESHM20 lists for the 475-year
map (`GET {BASE}/models/81/poe?imt=PGA`); it equals 10 % in 50 years. The service returns the
value at the model grid node nearest to the query point (`grid_lat`, `grid_lon`).
3 × 81 = 243 GET requests, 1.5 s pause between requests, no credentials, no personal data.
Raw JSON responses were kept outside the repository; the fetch and build scripts are described in
`docs/reports/A_deprem_tehlikesi.md`.

## Columns

| column | meaning |
|---|---|
| `plate, name, lat, lon` | province, centre coordinates (copied from `provinces.csv`) |
| `pga475_g` | ESHM20 mean PGA (g) with 10 % probability of exceedance in 50 years (475-yr), reference rock Vs30 = 800 m/s, from the `/maps` service |
| `source` | short source tag |
| `pga475_curve_g` | the same quantity, read from the ESHM20 mean hazard curve by log-log interpolation at PoE50 = 0.10 (consistency check) |
| `pga2475_g` | PGA with 2 % in 50 years (2475-yr), from the curve |
| `rate_0p1g, rate_0p2g, rate_0p4g` | mean annual rate at which PGA exceeds 0.1 / 0.2 / 0.4 g, from the curve: λ = −ln(1 − PoE50)/50 (Poisson) |
| `curve_slope_k` | local log-log slope k of the annual-rate curve (λ ∝ PGA^−k) around the 475-yr level |
| `emme14_pga475_g` | EMME14 mean PGA (g), 10 % in 50 years, rock (cross-check only) |
| `grid_lat, grid_lon` | ESHM20 grid node returned by the curve service |
| `accessed` | download date |

## Not used, and why

- **AFAD Türkiye Deprem Tehlike Haritaları (TDTH, 2018), tdth.afad.gov.tr.** The official national
  map (basis of the 2018 building code TBDY; DD-2 = 10 % in 50 years). The interactive application
  requires an e-Devlet login and offers no documented public API, so automated point queries were
  not attempted. AFAD experts can reproduce the 81 values from TDTH by hand; ESHM20 and TDTH share
  much of their input data but are different models, so values will differ.
- **GEM Global Seismic Hazard Map v2023.1** (zenodo.org/records/8409647). Raster download under
  CC BY-NC-SA 4.0 (non-commercial); no documented point-query service, so it was not needed once
  ESHM20 point queries worked. GEM also lists a newer *Türkiye hazard model v2026*
  (globalquakemodel.org/product/türkiye-hazard) whose licence panel says "custom licence"; it was not
  used and is worth a look in a later version.

## Caveats

- Rock-site values (Vs30 = 800 m/s). Real shaking on soft soil is higher; the province ranking,
  which is what the weights use, is less affected.
- One point (the province centre) stands for the whole province. Large provinces (e.g. Konya,
  Sivas, Erzurum) contain both low- and high-hazard areas.
