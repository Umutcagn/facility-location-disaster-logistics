# Results

p = 5 depots, coverage radius 250 km, road factor 1.3.

## Model comparison

| model | depots | avg km / person | max km | pop. within 250 km | depots in 2023 quake zone | disaster max km | disaster cost vs p-median |
|---|---|---:|---:|---:|---:|---:|---:|
| p-median | Adana, Ankara, Aydın, Diyarbakır, İstanbul | 156 | 538 | 76.9% | 2 | 1272 | +0% |
| p-center | Ağrı, Balıkesir, Çankırı, Elazığ, Karaman | 224 | 370 | 67.4% | 1 | 608 | -26% |
| MCLP(R=250) | Bitlis, Denizli, Gaziantep, Aksaray, Düzce | 223 | 568 | 85.5% | 1 | 571 | -33% |
| scenario-p-median | Ankara, Aydın, Bingöl, Mersin, İstanbul | 162 | 428 | 69.6% | 0 | 428 | -57% |

## p-median: number of depots

| p | avg km / person | max km | depots |
|---:|---:|---:|---|
| 1 | 516 | 1272 | Ankara |
| 2 | 291 | 682 | Bursa, Malatya |
| 3 | 235 | 552 | Diyarbakır, İstanbul, Aksaray |
| 4 | 192 | 538 | Aydın, Diyarbakır, İstanbul, Nevşehir |
| 5 | 156 | 538 | Adana, Ankara, Aydın, Diyarbakır, İstanbul |
| 6 | 137 | 526 | Adana, Ankara, Aydın, Diyarbakır, İstanbul, Ordu |
| 7 | 119 | 526 | Adana, Ankara, Antalya, Diyarbakır, İstanbul, İzmir, Ordu |
| 8 | 107 | 499 | Adana, Ankara, Antalya, Gaziantep, İstanbul, İzmir, Ordu, Batman |
| 9 | 100 | 499 | Adana, Ankara, Antalya, Gaziantep, İstanbul, İzmir, Konya, Ordu, Batman |
| 10 | 92 | 426 | Adana, Ankara, Antalya, Diyarbakır, Gaziantep, İstanbul, İzmir, Konya, Ordu, Van |
