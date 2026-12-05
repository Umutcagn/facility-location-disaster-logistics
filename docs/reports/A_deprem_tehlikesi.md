# Birim A – Deprem tehlike haritasıyla ağırlıklandırma

## Kısaca
"Deprem her yerde olabilir" modeli 81 ilin her birine eşit olasılıkla birer yapay M7 deprem koyuyordu; yani Konya'da deprem olma olasılığı Kocaeli ile aynı sayılıyordu. Bu birimde yapay depremleri Avrupa deprem tehlike modeline (ESHM20) göre ağırlıklandırdım: sık ve sert sallanan illerin depremi daha olası sayıldı. Modeller yine yalnızca yapay depremlerle kuruldu ve hiç görmedikleri 33 gerçek depremle sınandı.

## Tehlike haritası geçmişle uyumlu mu?
- Geçmiş 33 büyük depremin merkez illerinde ortalama sarsıntı değeri 0,367 g; tüm illerin ortalaması 0,243 g.
- Bu depremlerin %85'i, tehlikesi ülke ortancasından yüksek illerde olmuş.
- Rastlantı olma olasılığı çok düşük (p < 0,001). Ama bu bağımsız bir sınama değil: tehlike haritası zaten bu depremleri içeren bir katalogdan üretildi.

## Sonuçlar (klasik p-medyana göre; eksi = daha iyi)

| Ağırlık | Ölçüt | Depolar | Deprem yükü | Normal gün bedeli |
|---|---|---|---:|---:|
| Eşit | ortalama | Erzurum, Kahramanmaraş, Kırıkkale, Uşak, İstanbul | −%5,3 | +%7,3 |
| Eşit | en kötü | Adıyaman, Afyonkarahisar, Muş, Tokat, İstanbul | −%12,5 | +%20,7 |
| Tehlike, hafif | ortalama | Kahramanmaraş, Kırıkkale, Muş, Uşak, İstanbul | −%8,0 | +%5,9 |
| Tehlike, güçlü | ortalama | Ankara, Aydın, Gaziantep, Muş, İstanbul | −%0,4 | +%2,3 |

## Ne öğrendik
- Hafif ağırlıklandırma, ortalama ölçütlü modeli hem deprem yükünde hem normal gün bedelinde biraz iyileştiriyor (−%5,3 → −%8,0; +%7,3 → +%5,9).
- Güçlü ağırlıklandırma ise modeli klasik çözüme geri itiyor: deprem kazancı neredeyse sıfırlanıyor. Tehlike haritası "ne sıklıkla sallanır" der, "deprem nerede yıkım yapar" demez; ağırlığı çok artırmak bu farkı büyütüyor.
- En büyük deprem kazancı hâlâ eşit ağırlıklı "en kötü durum" modelinde (−%12,5), ama normal gün bedeli de en yüksek (+%20,7). Ana bulgu değişmedi.
- Eşit ağırlıklı satırlar ana çalışmadaki sayıları birebir tekrar üretti; hesap tutarlı.

## Sınırlar
İl merkezindeki tehlike, depremin o ilde merkezlenme sıklığının yaklaşık bir göstergesidir; gerçek bir fay kaynağı modeli değildir. Çalıştırmak için: `python scripts/run_hazard.py` (birkaç dakika). Sonuçlar: `results/hazard/`.
