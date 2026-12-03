# Planning extensions

Synthetic M7.0 quake-anywhere scenarios (81), alpha = 0.5, disaster cost = average road km from surviving depots to the affected provinces. AFAD-27 = the 27 regional depots read off the depot maps of AFAD's 2024/2025 activity reports. Stock, fleet and degradation parameters are **illustrative**, not AFAD data.

## a) Adding depots to AFAD-27

| criterion | k | added | normal avg km | disaster km | disaster vs k=0 | hist person-km vs p-median(5) | hist people > 6 h |
|---|---:|---|---:|---:|---:|---:|---:|
| worst | 0 | - | 49.8 | 288.4 | +0.0% | -51.4% | 0.00% |
| worst | 1 | Ordu | 47.6 | 273.9 | -5.0% | -51.9% | 0.00% |
| worst | 2 | Amasya, Siirt | 46.9 | 236.0 | -18.2% | -52.4% | 0.00% |
| worst | 3 | Giresun, Kayseri, Siirt | 43.2 | 231.7 | -19.7% | -52.3% | 0.00% |
| worst | 4 | Giresun, Kayseri, Konya, Siirt | 38.8 | 229.6 | -20.4% | -52.3% | 0.00% |
| worst | 5 | Bitlis, Giresun, Isparta, Kars, Kayseri | 41.9 | 215.5 | -25.3% | -53.6% | 0.00% |
| expected | 0 | - | 49.8 | 150.2 | +0.0% | -51.4% | 0.00% |
| expected | 1 | Konya | 45.3 | 148.0 | -1.5% | -51.4% | 0.00% |
| expected | 2 | Konya, Batman | 43.6 | 144.6 | -3.7% | -52.2% | 0.00% |
| expected | 3 | Kocaeli, Konya, Batman | 41.5 | 142.2 | -5.3% | -53.1% | 0.00% |
| expected | 4 | Kocaeli, Konya, Nevşehir, Batman | 39.8 | 139.7 | -7.0% | -53.2% | 0.00% |
| expected | 5 | Amasya, Kocaeli, Konya, Nevşehir, Batman | 38.9 | 136.4 | -9.2% | -54.0% | 0.00% |

## a) Relocating AFAD-27 depots (close m, open m)

| criterion | moves | closed | opened | normal avg km | disaster km | disaster vs now | objective vs now | hist person-km vs p-median(5) |
|---|---:|---|---|---:|---:|---:|---:|---:|
| worst | 0 | - | - | 49.8 | 288.4 | +0.0% | +0.0% | -51.4% |
| worst | 1 | Kırıkkale | Ordu | 48.3 | 273.9 | -5.0% | -4.7% | -49.0% |
| worst | 2 | Erzincan, Yalova | Amasya, Siirt | 48.5 | 236.0 | -18.2% | -15.9% | -51.7% |
| worst | 3 | Elazığ, Erzincan, Yalova | Giresun, Kayseri, Siirt | 46.1 | 231.7 | -19.7% | -17.9% | -51.3% |
| expected | 0 | - | - | 49.8 | 150.2 | +0.0% | +0.0% | -51.4% |
| expected | 1 | Elazığ | Konya | 46.4 | 148.6 | -1.1% | -2.5% | -51.0% |
| expected | 2 | Elazığ, Yalova | Kocaeli, Konya | 44.6 | 146.6 | -2.4% | -4.4% | -51.6% |
| expected | 3 | Balıkesir, Elazığ, Yalova | Kocaeli, Konya, Batman | 45.1 | 143.0 | -4.7% | -5.9% | -50.7% |

Exactly m moves are forced in each row; if a row is worse than m-1 moves, the extra move does not pay off.

## b) Degraded roads: 2023 (official 11 provinces)

Factors (inside zone / approach corridors): normal 1.0/1.0, mild 1.5/1.0, moderate 2.0/1.2, severe 3.0/1.5.

| network | roads | depots lost | mean h | max h | > 6 h | > 12 h | > 24 h | > 72 h |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| pmedian5 | normal | 2 | 7.3 | 10.2 | 79.7% | 0.0% | 0.0% | 0.0% |
| pmedian5 | mild | 2 | 8.4 | 10.8 | 83.7% | 0.0% | 0.0% | 0.0% |
| pmedian5 | moderate | 2 | 10.6 | 13.2 | 100.0% | 18.7% | 0.0% | 0.0% |
| pmedian5 | severe | 2 | 14.3 | 17.7 | 100.0% | 79.7% | 0.0% | 0.0% |
| anyworst5 | normal | 1 | 5.2 | 6.8 | 28.6% | 0.0% | 0.0% | 0.0% |
| anyworst5 | mild | 1 | 6.3 | 8.3 | 77.1% | 0.0% | 0.0% | 0.0% |
| anyworst5 | moderate | 1 | 8.0 | 10.6 | 82.5% | 0.0% | 0.0% | 0.0% |
| anyworst5 | severe | 1 | 11.1 | 15.1 | 100.0% | 32.6% | 0.0% | 0.0% |
| afad27 | normal | 5 | 4.0 | 5.7 | 0.0% | 0.0% | 0.0% | 0.0% |
| afad27 | mild | 5 | 5.1 | 7.5 | 48.7% | 0.0% | 0.0% | 0.0% |
| afad27 | moderate | 5 | 6.6 | 9.7 | 56.9% | 0.0% | 0.0% | 0.0% |
| afad27 | severe | 5 | 9.4 | 14.0 | 83.7% | 1.1% | 0.0% | 0.0% |

## b) Degraded roads: 33 historical earthquakes (affected people, summed)

| network | roads | mean h | max h | > 6 h | > 12 h | > 24 h | > 72 h |
|---|---|---:|---:|---:|---:|---:|---:|
| pmedian5 | normal | 3.9 | 9.6 | 6.3% | 0.0% | 0.0% | 0.0% |
| pmedian5 | mild | 4.8 | 11.6 | 13.7% | 0.0% | 0.0% | 0.0% |
| pmedian5 | moderate | 6.1 | 14.7 | 62.8% | 2.6% | 0.0% | 0.0% |
| pmedian5 | severe | 8.4 | 20.3 | 80.4% | 7.8% | 0.0% | 0.0% |
| anyworst5 | normal | 3.9 | 6.8 | 4.4% | 0.0% | 0.0% | 0.0% |
| anyworst5 | mild | 4.7 | 8.3 | 31.2% | 0.0% | 0.0% | 0.0% |
| anyworst5 | moderate | 6.0 | 10.6 | 44.0% | 0.0% | 0.0% | 0.0% |
| anyworst5 | severe | 8.3 | 15.1 | 84.0% | 5.4% | 0.0% | 0.0% |
| afad27 | normal | 2.1 | 5.1 | 0.0% | 0.0% | 0.0% | 0.0% |
| afad27 | mild | 3.0 | 6.6 | 2.8% | 0.0% | 0.0% | 0.0% |
| afad27 | moderate | 3.9 | 8.7 | 8.4% | 0.0% | 0.0% | 0.0% |
| afad27 | severe | 5.7 | 12.9 | 48.7% | 0.3% | 0.0% | 0.0% |

## c) 72-hour tent supply, 2023 (illustrative)

Need: 20% of the affected population needs a family tent (1 tent per 5 people) -> 561,953 tents. Truck = 200 tents, 2.0 h handling per round trip, roads 'moderate'. Base case: 20,000 tents and 20 trucks per depot.

| sweep | value | p-median 5 | quake-anywhere 5 | AFAD-27 |
|---|---|---:|---:|---:|
| stock per depot (20 trucks/depot) | 5,000 | 2.7% (min 0%) | 3.6% (min 0%) | 19.6% (min 0%) |
| stock per depot (20 trucks/depot) | 10,000 | 5.3% (min 0%) | 7.1% (min 0%) | 39.1% (min 0%) |
| stock per depot (20 trucks/depot) | 20,000 | 7.3% (min 0%) | 11.4% (min 0%) | 55.0% (min 0%) |
| stock per depot (20 trucks/depot) | 40,000 | 7.3% (min 0%) | 12.5% (min 0%) | 57.2% (min 0%) |
| stock per depot (20 trucks/depot) | 80,000 | 7.3% (min 0%) | 12.5% (min 0%) | 57.2% (min 0%) |
| stock per depot (20 trucks/depot) | 160,000 | 7.3% (min 0%) | 12.5% (min 0%) | 57.2% (min 0%) |
| trucks per depot (stock 40k/depot) | 20 | 7.3% (min 0%) | 12.5% (min 0%) | 57.2% (min 0%) |
| trucks per depot (stock 40k/depot) | 50 | 16.8% (min 0%) | 26.2% (min 0%) | 100.0% (min 100%) |
| trucks per depot (stock 40k/depot) | 100 | 21.4% (min 0%) | 28.5% (min 0%) | 100.0% (min 100%) |
| trucks per depot (stock 40k/depot) | 200 | 21.4% (min 0%) | 28.5% (min 0%) | 100.0% (min 100%) |
| trucks per depot (stock 40k/depot) | unlimited | 21.4% (min 0%) | 28.5% (min 0%) | 100.0% (min 100%) |
| national stock split evenly (540 trucks total) | 150,000 | 16.0% (min 0%) | 21.4% (min 0%) | 21.7% (min 0%) |
| national stock split evenly (540 trucks total) | 300,000 | 31.0% (min 0%) | 42.7% (min 0%) | 42.8% (min 0%) |
| national stock split evenly (540 trucks total) | 600,000 | 34.5% (min 0%) | 61.1% (min 0%) | 56.4% (min 0%) |
| national stock split evenly (540 trucks total) | 1,200,000 | 34.5% (min 0%) | 61.4% (min 0%) | 57.2% (min 0%) |
| national stock split evenly (unlimited fleet) | 150,000 | 16.0% (min 0%) | 21.4% (min 0%) | 21.7% (min 0%) |
| national stock split evenly (unlimited fleet) | 300,000 | 32.0% (min 0%) | 42.7% (min 0%) | 43.5% (min 0%) |
| national stock split evenly (unlimited fleet) | 600,000 | 64.1% (min 0%) | 85.4% (min 35%) | 87.0% (min 0%) |
| national stock split evenly (unlimited fleet) | 1,200,000 | 100.0% (min 100%) | 100.0% (min 100%) | 100.0% (min 100%) |
| time window h (base stock & fleet) | 24 | 2.6% (min 0%) | 4.2% (min 0%) | 21.2% (min 0%) |
| time window h (base stock & fleet) | 48 | 4.9% (min 0%) | 8.3% (min 0%) | 39.8% (min 0%) |
| time window h (base stock & fleet) | 72 | 7.3% (min 0%) | 11.4% (min 0%) | 55.0% (min 0%) |
| road degradation (base stock & fleet) | normal | 8.4% (min 0%) | 13.1% (min 0%) | 64.9% (min 0%) |
| road degradation (base stock & fleet) | mild | 8.2% (min 0%) | 12.8% (min 0%) | 61.5% (min 0%) |
| road degradation (base stock & fleet) | moderate | 7.3% (min 0%) | 11.4% (min 0%) | 55.0% (min 0%) |
| road degradation (base stock & fleet) | severe | 5.8% (min 0%) | 9.5% (min 0%) | 44.9% (min 0%) |
| equity objective (base) | equity | 5.3% (min 5%) | 10.2% (min 10%) | 50.3% (min 50%) |

Cells: share of tent demand delivered within the window (lowest province share in brackets).

### Base case by province

| network | province | tents needed | delivered | share | fastest h |
|---|---|---:|---:|---:|---:|
| pmedian5 | Adana | 91,344 | 41,137 | 45% | 6.4 |
| pmedian5 | Adıyaman | 24,713 | 0 | 0% | 12.8 |
| pmedian5 | Diyarbakır | 74,094 | 0 | 0% | 13.2 |
| pmedian5 | Elazığ | 24,227 | 0 | 0% | 12.0 |
| pmedian5 | Gaziantep | 88,897 | 0 | 0% | 10.7 |
| pmedian5 | Hatay | 63,101 | 0 | 0% | 10.5 |
| pmedian5 | Malatya | 30,234 | 0 | 0% | 11.4 |
| pmedian5 | Kahramanmaraş | 45,851 | 0 | 0% | 10.4 |
| pmedian5 | Şanlıurfa | 90,632 | 0 | 0% | 11.8 |
| pmedian5 | Kilis | 6,295 | 0 | 0% | 12.0 |
| pmedian5 | Osmaniye | 22,565 | 0 | 0% | 8.2 |
| anyworst5 | Adana | 91,344 | 26,872 | 29% | 8.4 |
| anyworst5 | Adıyaman | 24,713 | 0 | 0% | 9.2 |
| anyworst5 | Diyarbakır | 74,094 | 20,000 | 27% | 4.6 |
| anyworst5 | Elazığ | 24,227 | 0 | 0% | 5.0 |
| anyworst5 | Gaziantep | 88,897 | 0 | 0% | 9.2 |
| anyworst5 | Hatay | 63,101 | 0 | 0% | 10.5 |
| anyworst5 | Malatya | 30,234 | 17,460 | 58% | 7.2 |
| anyworst5 | Kahramanmaraş | 45,851 | 0 | 0% | 8.0 |
| anyworst5 | Şanlıurfa | 90,632 | 0 | 0% | 7.9 |
| anyworst5 | Kilis | 6,295 | 0 | 0% | 10.6 |
| anyworst5 | Osmaniye | 22,565 | 0 | 0% | 8.5 |
| afad27 | Adana | 91,344 | 91,344 | 100% | 4.2 |
| afad27 | Adıyaman | 24,713 | 0 | 0% | 8.0 |
| afad27 | Diyarbakır | 74,094 | 74,094 | 100% | 4.6 |
| afad27 | Elazığ | 24,227 | 24,227 | 100% | 5.0 |
| afad27 | Gaziantep | 88,897 | 1,588 | 2% | 8.3 |
| afad27 | Hatay | 63,101 | 12,915 | 20% | 8.3 |
| afad27 | Malatya | 30,234 | 30,234 | 100% | 5.8 |
| afad27 | Kahramanmaraş | 45,851 | 45,851 | 100% | 7.1 |
| afad27 | Şanlıurfa | 90,632 | 6,337 | 7% | 7.9 |
| afad27 | Kilis | 6,295 | 0 | 0% | 9.7 |
| afad27 | Osmaniye | 22,565 | 22,565 | 100% | 6.0 |
