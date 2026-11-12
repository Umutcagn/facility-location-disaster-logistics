# Facility Location for Disaster Logistics (Türkiye)

Where should a country put 5 disaster-relief depots? This project compares four location models on Türkiye's 81 provinces. It then stress-tests each answer against the **6 February 2023 Kahramanmaraş earthquakes** scenario: depots inside the 11 affected provinces are lost, and relief demand there triples.

| Model | Objective | Module |
|---|---|---|
| **p-median** | Minimise population-weighted distance | `p_median` |
| **p-center** | Minimise the worst-case distance | `p_center` |
| **MCLP** (Church & ReVelle) | Maximise population within 250 km | `mclp` |
| **Scenario p-median** | One depot set chosen for 50% normal + 50% disaster cost. Disaster assignments may not use depots in the quake zone | `scenario_p_median` |

All four are MILPs solved to proven optimality with OR-Tools and SCIP (`src/facloc/models.py`). Maps are exported as SVG without extra dependencies.

## Results (p = 5)

| Model | Depots | Avg km per person | Depots in quake zone | Max km after disaster | Disaster cost vs p-median |
|---|---|---:|---:|---:|---:|
| p-median | Adana, Ankara, Aydın, Diyarbakır, İstanbul | **156** | 2 | 1272 | baseline |
| p-center | Ağrı, Balıkesir, Çankırı, Elazığ, Karaman | 224 | 1 | 608 | −26% |
| MCLP (250 km) | Bitlis, Denizli, Gaziantep, Aksaray, Düzce | 223 | 1 | 571 | −33% |
| **Scenario p-median** | Ankara, Aydın, Bingöl, Mersin, İstanbul | 162 | **0** | **428** | **−57%** |

**Main finding:** the cost-efficient p-median puts 2 of its 5 depots (Adana, Diyarbakır) inside the 2023 disaster area. If they are lost, the south-east is served from as far as 1272 km away. The scenario-aware model moves those depots to Mersin and Bingöl. That raises average day-to-day distance by only **3.6%** (156 → 162 km) and cuts disaster-scenario cost by **57%**.

Full tables, including the p = 1..10 sweep: [`results/summary.md`](results/summary.md).

| p-median | Scenario p-median |
|---|---|
| ![](results/map_p-median.svg) | ![](results/map_scenario-p-median.svg) |

## Data and assumptions

- `data/provinces.csv`: approximate province-centre coordinates and **approximate** 2023 populations (rounded, based on TÜİK ADNKS). Verify against TÜİK before using these numbers for real decisions.
- Distance is great-circle distance × 1.3 road-circuity factor. A real road-network distance matrix (OSRM or KGM data) can be dropped in through `Network.dist`.
- Province-level demand is a simplification. District-level data would change the results.

## Usage

```bash
pip install -r requirements.txt
python scripts/run_study.py     # ~1 min, writes results/
python -m pytest tests/ -q      # 12 tests
```

## Tests

- On a 14-province subset, p-median, p-center and MCLP match brute-force enumeration of every depot combination.
- The haversine distance Ankara–İstanbul comes out at about 350 km.
- Adding depots never increases cost.
- The scenario model with disaster weight 0 reduces to the plain p-median. With weight 0.5 it is never worse in the disaster scenario.

## License

MIT
