# Results

p = 5 depots, alpha = 0.5. Test set: 33 historical earthquakes (1939-2023, M >= 6.5). OSRM road distances, TÜİK 2025 population (86,092,168). Disaster cost = road km from the nearest surviving depot to the affected provinces, population-weighted, summed over all 33 events ("person-km").

## Model comparison

| model | depots | normal avg km | person-km vs p-median | major quakes (M>=7.4) | affected people > 6 h | events with depot loss | 2023: depots lost | 2023: max h |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| p-median (efficiency) | Adana, Ankara, Diyarbakır, İstanbul, İzmir | 161 | +0.0% | +0.0% | 6.3% | 6 | 2 | 15.1 |
| p-center (worst-case distance) | Adana, Denizli, Kocaeli, Muş, Samsun | 196 | +10.5% | +10.4% | 33.9% | 6 | 1 | 8.5 |
| MCLP (250 km coverage) | Denizli, Diyarbakır, Aksaray, Yalova, Osmaniye | 191 | -3.0% | -1.0% | 26.7% | 3 | 2 | 13.6 |
| v1: tuned to 2023 only | Ankara, Bingöl, Mersin, İstanbul, İzmir | 169 | -3.3% | -4.4% | 8.8% | 7 | 0 | 7.4 |
| robust, history-trained, expected | Bitlis, İstanbul, İzmir, Kahramanmaraş, Kırıkkale | 164 | -7.7% | -9.1% | 5.9% | 4 | 1 | 7.3 |
| robust, history-trained, worst case | Afyonkarahisar, İstanbul, Mardin, Muş, Kırıkkale | 205 | -17.4% | -24.7% | 2.0% | 5 | 0 | 6.3 |
| robust, quake-anywhere, expected | Erzurum, İstanbul, Kahramanmaraş, Uşak, Kırıkkale | 173 | -5.3% | -6.5% | 11.0% | 6 | 1 | 7.8 |
| robust, quake-anywhere, worst case | Adıyaman, Afyonkarahisar, İstanbul, Muş, Tokat | 194 | -12.5% | -18.2% | 4.4% | 5 | 1 | 6.8 |

History-trained rows are in-sample (they saw these events). Quake-anywhere rows never saw a historical event.

## Leave-one-earthquake-out (history-trained models)

| criterion | person-km vs p-median on unseen events | better / equal / worse (±1 km) | people > 6 h vs p-median |
|---|---:|---:|---:|
| expected | +6.0% | 6 / 12 / 15 | +0.1% |
| worst | -5.4% | 12 / 3 / 18 | +77.8% |

## Cut-off test: plan with 1939-1998 only, score on 1999-2023

History-1998 depots: Bitlis, Gaziantep, İstanbul, İzmir, Kırıkkale. Person-km on later events vs p-median: history-1998 +13.6%, quake-anywhere +0.2%.

| event | history-1998 km | quake-anywhere km | p-median km | depots lost (h / a / p) |
|---|---:|---:|---:|---:|
| 1999-izmit | 434 | 362 | 396 | 1 / 1 / 1 |
| 1999-duzce | 190 | 190 | 177 | 0 / 0 / 0 |
| 2002-afyon | 329 | 407 | 260 | 0 / 1 / 0 |
| 2011-van | 160 | 218 | 403 | 0 / 0 / 0 |
| 2014-imbros | 308 | 308 | 308 | 0 / 0 / 0 |
| 2017-bodrum | 206 | 367 | 206 | 0 / 0 / 0 |
| 2020-elazig | 333 | 202 | 157 | 0 / 0 / 0 |
| 2020-aegean | 478 | 333 | 478 | 1 / 0 / 1 |
| 2023-kahramanmaras | 484 | 474 | 353 | 1 / 1 / 1 |

## Out-of-sample frontier (quake-anywhere, worst case)

| alpha | depots | normal avg km | person-km vs p-median | people > 6 h |
|---:|---|---:|---:|---:|
| 0.0 | Adana, Ankara, Diyarbakır, İstanbul, İzmir | 161 | +0.0% | 6.3% |
| 0.1 | Bingöl, İstanbul, Manisa, Kahramanmaraş, Kırıkkale | 165 | -8.5% | 6.3% |
| 0.2 | Bingöl, İstanbul, Manisa, Kahramanmaraş, Kırıkkale | 165 | -8.5% | 6.3% |
| 0.3 | Bingöl, İstanbul, Manisa, Kahramanmaraş, Kırıkkale | 165 | -8.5% | 6.3% |
| 0.4 | Adıyaman, Afyonkarahisar, İstanbul, Muş, Tokat | 194 | -12.5% | 4.4% |
| 0.5 | Adıyaman, Afyonkarahisar, İstanbul, Muş, Tokat | 194 | -12.5% | 4.4% |
| 0.6 | Adıyaman, Afyonkarahisar, İstanbul, Muş, Tokat | 194 | -12.5% | 4.4% |
| 0.7 | Adıyaman, Afyonkarahisar, İstanbul, Muş, Tokat | 194 | -12.5% | 4.4% |
| 0.8 | Adıyaman, Afyonkarahisar, İstanbul, Muş, Tokat | 194 | -12.5% | 4.4% |
| 0.9 | Adıyaman, Afyonkarahisar, İstanbul, Muş, Tokat | 194 | -12.5% | 4.4% |
| 1.0 | Adıyaman, Afyonkarahisar, Bilecik, Muş, Tokat | 232 | -14.1% | 4.4% |

## Number of depots

| model | p | normal avg km | person-km vs p-median(5) | people > 6 h |
|---|---:|---:|---:|---:|
| p-median | 3 | 247 | +19.7% | 20.8% |
| quake-anywhere worst | 3 | 294 | +22.2% | 35.2% |
| p-median | 4 | 197 | +9.8% | 18.4% |
| quake-anywhere worst | 4 | 229 | -10.6% | 2.7% |
| p-median | 5 | 161 | +0.0% | 6.3% |
| quake-anywhere worst | 5 | 194 | -12.5% | 4.4% |
| p-median | 6 | 140 | -1.5% | 5.8% |
| quake-anywhere worst | 6 | 165 | -15.7% | 3.7% |
| p-median | 7 | 123 | -1.8% | 5.8% |
| quake-anywhere worst | 7 | 148 | -27.6% | 2.0% |
| p-median | 8 | 113 | -4.9% | 5.9% |
| quake-anywhere worst | 8 | 129 | -16.1% | 2.0% |
| p-median | 9 | 104 | -7.2% | 5.9% |
| quake-anywhere worst | 9 | 121 | -24.9% | 3.5% |
| p-median | 10 | 95 | -15.7% | 2.9% |
| quake-anywhere worst | 10 | 106 | -17.4% | 3.5% |

## Bootstrap stability (quake-anywhere worst case, 40 resamples)

| province | selected in % of resamples |
|---|---:|
| İstanbul | 85% |
| Afyonkarahisar | 65% |
| Muş | 48% |
| Tokat | 35% |
| Kahramanmaraş | 30% |
| Adıyaman | 15% |
| Çorum | 15% |
| Uşak | 15% |
| Erzurum | 15% |
| Erzincan | 12% |
| Kırıkkale | 10% |
| Kocaeli | 10% |
| Gaziantep | 10% |
| Ağrı | 10% |
| Bingöl | 10% |
| Osmaniye | 10% |
| Adana | 8% |
| Manisa | 8% |
| Malatya | 8% |
| Şanlıurfa | 8% |
| Ankara | 8% |
| Kütahya | 8% |
| Yozgat | 5% |
| Amasya | 5% |
| Kayseri | 5% |
| Samsun | 5% |
| Siirt | 5% |
| Burdur | 2% |
| Bitlis | 2% |
| Bursa | 2% |
| Kırşehir | 2% |
| Diyarbakır | 2% |
| Hatay | 2% |
| İzmir | 2% |
| Mardin | 2% |
| Nevşehir | 2% |
| Ordu | 2% |
| Sivas | 2% |
| Aksaray | 2% |
| Bayburt | 2% |
| Yalova | 2% |

## Reported AFAD network (27 depots) vs optimised 27-depot networks

| network | normal avg km | normal max h | person-km vs p-median(5) | affected people > 6 h | 2023 depots lost |
|---|---:|---:|---:|---:|---:|
| AFAD (2025 activity report, 27) | 50 | 3.6 | -51.4% | 0.0% | 5 |
| p-median (27) | 32 | 3.1 | -47.2% | 0.0% | 6 |
| quake-anywhere worst case (27) | 37 | 3.4 | -47.4% | 0.0% | 6 |

Other tables: `sensitivity.csv`, `calibration.csv`, `frontier.csv`.
