# Unit A: hazard-weighted quake-anywhere scenarios

p = 5, alpha = 0.5, synthetic M7.0; scored on 33 historical earthquakes the models never saw.

## Do historical epicentres sit in high-hazard provinces?

- mean PGA475 at epicentral provinces: 0.367 g (all provinces 0.243 g, population-weighted 0.286 g)
- share above the national median: 85 %
- p-value vs random province: 0.0000; vs population: 0.0025
- Not independent: ESHM20 was built from a catalogue that contains these events.

## Networks (change vs p-median; negative = better)

| weighting | criterion | depots | disaster person-km | normal-day km | late % | events with lost depot |
|---|---|---|---|---|---|---|
| uniform | expected | Erzurum, Kahramanmaraş, Kırıkkale, Uşak, İstanbul | -5.3 % | +7.3 % | 11.0 | 6 |
| uniform | worst | Adıyaman, Afyonkarahisar, Muş, Tokat, İstanbul | -12.5 % | +20.7 % | 4.4 | 5 |
| pga^1 | expected | Kahramanmaraş, Kırıkkale, Muş, Uşak, İstanbul | -8.0 % | +5.9 % | 10.0 | 6 |
| rate>0.2g | expected | Ankara, Aydın, Gaziantep, Muş, İstanbul | -0.4 % | +2.3 % | 10.8 | 7 |

p-median: Adana, Ankara, Diyarbakır, İstanbul, İzmir
