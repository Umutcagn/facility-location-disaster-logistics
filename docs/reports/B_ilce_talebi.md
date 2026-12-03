# Birim B – İlçe düzeyinde nüfus ve yol mesafeleri

## Kısaca
Şimdiye kadar her il tek bir nokta sayılıyordu (il merkezi). AFAD'ın haklı olarak soracağı soru şu: "İlçelerdeki insanlar ne olacak?" Bu çalışmada Türkiye'nin **973 ilçesinin hepsini** ayrı ayrı ekledim. Her ilçe için 2025 nüfusunu, merkezinin konumunu ve 81 il merkezinin her birinden o ilçeye gerçek yol mesafesini ve sürüş süresini topladım.

Ana sonuç: ilçe düzeyine inmek **depo seçimini değiştirmiyor**, ama **mesafeleri biraz büyütüyor**. Özellikle "6 saatten uzakta kalan insan sayısı" gibi sınır değerlerinde fark belirgin.

## Ne yaptım
1. **İlçe listesi ve nüfuslar** (`data/districts.csv`): il, ilçe, enlem, boylam, nüfus. Toplam 973 satır.
2. **Yol mesafeleri** (`data/road_district_km.csv`, `data/road_district_hours.csv`): 81 il merkezinden 973 ilçe merkezine araçla kaç km ve kaç saat. Satırlar ilçe, sütunlar il.
3. **Hesap kodu** (`src/facloc/districts.py`): Bir depo listesi verildiğinde her ilçeyi en yakın depoya bağlıyor; nüfusa göre ağırlıklı ortalama km ve saat, en uzak süre, afet bölgesi ilçeleri için ortalama km ve "6 saatten uzakta kalan nüfus" hesaplıyor. Afet olan ildeki depo kaybedilmiş sayılıyor. Aynı hesabı il düzeyinde de yapıp ikisini yan yana koyan bir karşılaştırma işlevi de var.
4. **Testler** (`tests/test_districts.py`): 8 test, hepsi geçiyor.
5. Kaynak notu (`data/SOURCES_districts.md`).

## Kaynaklar
- **İlçe nüfusları (31 Aralık 2025, TÜİK Adrese Dayalı Nüfus Kayıt Sistemi):** Türkçe Vikipedi "Türkiye'nin ilçeleri" sayfasındaki tablo. Tablo TÜİK'in 9 Şubat 2026 duyurusunu kaynak gösteriyor:
  https://veriportali.tuik.gov.tr/tr/press/53899 (arşiv: https://web.archive.org/web/20260214200610/https://veriportali.tuik.gov.tr/tr/press/53899).
  Sayfayı şu adresten indirdim: https://tr.wikipedia.org/w/api.php?action=parse&page=T%C3%BCrkiye%27nin%20il%C3%A7eleri&prop=wikitext&format=json&formatversion=2
- **Konumlar:** aynı tablodaki koordinatlar; her ilçenin kendi Vikipedi sayfasındaki koordinatla karşılaştırıldı; anlaşmazlıkta OpenStreetMap (https://nominatim.openstreetmap.org) hakem olarak kullanıldı.
- **Yol mesafesi ve süre:** OpenStreetMap haritası üzerinde çalışan açık yol hesaplama hizmeti OSRM (https://router.project-osrm.org), 3 Aralık 2026'da sorgulandı. İl-il mesafe tablosu da aynı yerden geliyor, yani ikisi birbiriyle uyumlu.

## Doğrulama sonuçları
- **İlçe sayısı:** 973 (resmî sayıyla aynı).
- **Nüfus toplamları:** Her ilin ilçe toplamı, projedeki il nüfusuna (TÜİK 2025) **81 ilin hepsinde birebir eşit**. Türkiye toplamı 86.092.168.
  - Bunun için **bir yazım hatası düzelttim**: listede Ankara/Kahramankazan 63.134 yazıyordu. "Ankara (il)" sayfasındaki 2025 tablosunda 63.143 var; bu sayı hem 2024 nüfusu + artışla tutuyor hem de Ankara toplamını TÜİK'in 5.910.320 rakamına eşitliyor. Rakamların yeri karışmış.
  - Ek kontrol: Ankara, Malatya, Hatay ve Gaziantep il sayfalarındaki 2025 tablolarında 62 ilçenin hepsi aynı çıktı. (Bunlar da Vikipedi olduğu için tam bağımsız sayılmaz.)
- **Konumlar:** Listedeki koordinatların **10'u yanlıştı** (en kötüsü: Mersin/Çamlıyayla 188 km, Van/Çaldıran 122 km, Manisa/Selendi 115 km, Bitlis/Adilcevaz 71 km uzağa konmuştu). Bunlar ilçe sayfası + OpenStreetMap ile düzeltildi; tablo kaynak notunda.
  - Bütün noktalar Türkiye sınırları içinde, iki ilçe aynı noktaya düşmüyor.
  - Hiçbir ilçe kendi il merkezine 200 km'den uzak değil. En uzak: Mersin/Anamur 181 km (gerçekten öyle).
- **Yol ağına oturma:** Hiçbir ilçe merkezi en yakın yola 5 km'den uzak değil (en büyük: Adalar 2,0 km, Selendi 1,3 km; ortanca 11 metre).
- **Adalar (İstanbul, 17.489 kişi):** Adalar'a karayolu yok, bu yüzden mesafe tablosunda boş. Hesapta en yakın ilçe olan Maltepe'nin değerleri kullanılıyor; vapur süresi eklenmedi.
- **Tutarlılık:** Çankaya → İstanbul 444,6 km; il tablosunda Ankara → İstanbul 442,6 km. Bağlar (Diyarbakır) → Ankara 1012 km; il tablosunda 1016 km.

## Deney: il düzeyi ve ilçe düzeyi karşılaştırması
İki depo düzeni denendi:
- **A – En kısa ortalama mesafe düzeni:** Adana, Ankara, Diyarbakır, İstanbul, İzmir
- **B – "Deprem her yerde olabilir" düzeni:** Adıyaman, Afyonkarahisar, İstanbul, Muş, Tokat

### Normal gün (afet yok)
| | A: il düzeyi | A: ilçe düzeyi | B: il düzeyi | B: ilçe düzeyi |
|---|---:|---:|---:|---:|
| Kişi başı ortalama yol (km) | 161 | **172** (+%7) | 194 | **203** (+%5) |
| Kişi başı ortalama süre (saat) | 1,92 | 2,11 (+%10) | 2,36 | 2,51 (+%6) |
| En uzak yer (saat) | 7,6 | 8,3 (Giresun/Çanakçı) | 6,1 | 7,0 (Mersin/Anamur) |
| 6 saatten uzak nüfus | 4,04 milyon | 3,74 milyon | 0,35 milyon | **0,90 milyon** |

Neden mesafe artıyor? İl düzeyinde depo olan ilin nüfusu "0 km" sayılıyordu. Gerçekte ilçeler il merkezinden ortalama **30 km** uzakta (nüfusa göre ağırlıklı). Bu fark artık hesaba giriyor.

### 2023 depremi (resmî 11 afet ili; bu illerdeki depolar kaybedilmiş sayıldı)
| | A: il düzeyi | A: ilçe düzeyi | B: il düzeyi | B: ilçe düzeyi |
|---|---:|---:|---:|---:|
| Kaybedilen depo | 2 (Adana, Diyarbakır) | 2 | 1 (Adıyaman) | 1 |
| Afet bölgesinde ortalama yol (km) | 736 | 735 | 435 | 428 |
| Afet bölgesinde ortalama süre (saat) | 7,35 | 7,41 | 5,21 | 5,16 |
| 6 saatten uzak afetzede | 11,20 milyon (%79,7) | 11,11 milyon (%79,1) | 4,02 milyon (%28,6) | 4,02 milyon (%28,6) |

### Bu ne demek?
1. **Depo seçimi değişmiyor.** İlçe düzeyinde en kısa ortalama mesafeyi veren 5 ili ayrıca aradım (20 farklı başlangıçlı yer değiştirme araması; kesin ispat değil). Sonuç yine Adana, Ankara, Diyarbakır, İstanbul, İzmir çıktı.
2. **İki düzen arasındaki sıralama değişmiyor.** B düzeni 2023'te hâlâ çok daha iyi (6 saatten uzak afetzede %29'a karşı %79).
3. **Normal gün mesafeleri %5–7 artıyor.** Projede yazan "161 km / 194 km" rakamları ilçe düzeyinde yaklaşık **172 km / 203 km** olmalı.
4. **Afet bölgesi ortalamaları neredeyse aynı** (%2'den az fark). Çünkü afet bölgesine depo zaten uzaktan geliyor; il içi 30 km'lik fark, 400–700 km'lik yolun yanında küçük kalıyor.
5. **Ama "6 saat" gibi sınırlar ilçe düzeyinde farklı görünüyor.** İl düzeyi bir ili ya tamamen "içeride" ya tamamen "dışarıda" sayıyor. İlçe düzeyinde aynı ilin bir kısmı içeride, bir kısmı dışarıda kalabiliyor. Örnek:
   - B düzeninde normal günde 6 saatten uzak nüfus il düzeyinde 0,35 milyon (sadece Rize), ilçe düzeyinde 0,90 milyon (2,6 katı).
   - A düzeninde 2023'te Hatay'ın il merkezi 6,8 saat uzakta olduğu için il düzeyi bütün Hatay'ı (1,58 milyon) "uzak" sayıyor; ilçe düzeyinde 1,36 milyon uzak, 0,22 milyon daha yakın.
   - B düzeninde 2023'te Adana merkezi 6,4 saat (il düzeyinde 2,28 milyon "uzak"); ilçe düzeyinde Adana'nın 2,09 milyonu uzak.
   - Toplamda bu farklar birbirini büyük ölçüde götürüyor, bu yüzden toplam rakam çok değişmiyor.
6. A düzeninde 83 ilçe (2,56 milyon kişi), B düzeninde 61 ilçe (1,48 milyon kişi), kendi il merkezinin bağlandığı depodan **farklı bir depoya** daha yakın. İl sınırına yakın ilçeler komşu ilin deposundan daha hızlı yardım alabilir.

## Sorunlar ve sınırlamalar
- **Nüfus verisi doğrudan TÜİK'ten indirilemedi**; TÜİK'i kaynak gösteren Vikipedi tablosundan alındı. TÜİK ile bağı, 81 ilin toplamının TÜİK il rakamlarıyla birebir tutmasıyla kuruldu. 973 ilçenin her biri TÜİK'te tek tek kontrol edilmedi.
- **İlçe merkezi tek nokta.** İlçe nüfusu, ilçe merkezinde toplanmış sayılıyor. Köyler ve dağınık yerleşimler için gerçek mesafe biraz daha uzun olabilir. Bir sonraki adım mahalle/köy düzeyi olurdu.
- **Depolar hâlâ yalnızca 81 il merkezinde aday.** Gerçekte bir depo ilçede (örneğin otoyol kavşağında) kurulabilir. Bu çalışmada aday yerler değiştirilmedi.
- **Yollar normal gün yolları.** Deprem sonrası yıkılan köprüler, kapanan yollar hesaba katılmadı.
- **Adalar** için vapur süresi yok; Maltepe değeri kullanıldı (17.489 kişi, sonuçlara etkisi çok küçük).
- **Afet bölgesi il bazında.** "Etkilenen il" bütünüyle etkilenmiş sayılıyor; ilçe düzeyinde ayrı hasar bilgisi kullanılmadı. Örneğin 2023'te Adana'nın tüm ilçeleri aynı derecede etkilenmedi.
- Konumlarda 3–5 km'lik küçük farklar kalmış olabilir (kaynaklar arasında ortanca fark 0,3 km).

## Dosyalar
- `data/districts.csv` – 973 ilçe
- `data/road_district_km.csv`, `data/road_district_hours.csv` – 973 × 81 yol mesafesi ve süresi
- `data/SOURCES_districts.md` – kaynak ve kontrol notu (düzeltilen 10 konum tablosuyla)
- `src/facloc/districts.py` – hesap kodu
- `tests/test_districts.py` – testler
