# D Birimi Raporu: Modeli AFAD'ın Sorularına Göre Genişletme

## Kısaca

AFAD sıfırdan depo ağı kurmaz. Elinde zaten depolar var. Bu yüzden şu üç soruyu sorar:

1. Var olan depolara hangilerini eklemeliyiz, ya da hangisini başka ile taşımalıyız?
2. Deprem yolları bozduğunda yardım ne kadar gecikir?
3. Depolardaki malzeme, depremden sonraki ilk 72 saatte herkese yetişir mi?

Bu üç soru için projeye yeni bir parça ekledim. Eski dosyalara dokunmadım.

**Önemli uyarı:** Hesaplarda kullandığım 27 AFAD deposu listesi doğrulanmış değil. 2014–2019 arası haber ve bloglardan derlendi. C birimi bu listeyi kontrol ediyor. Ayrıca stok, kamyon sayısı ve yol bozulması için kullandığım sayılar **örnek değerler**. Bunlar AFAD'ın gerçek verisi değil. Sonuçlar "eğer böyleyse ne olur" sorusunun cevabıdır, kesin hüküm değildir.

## Ne yapıldı

| Dosya | İçerik |
|---|---|
| `src/facloc/extensions.py` | Yeni hesap araçları: depo ekleme, depo taşıma, bozuk yolda süre, 72 saat yetişme hesabı |
| `scripts/run_extensions.py` | Örnek çalışma. Yaklaşık 1 dakika sürüyor |
| `tests/test_extensions.py` | 14 kontrol. Hepsi geçiyor |
| `results/extensions/` | Tablolar (`*.csv`), özet (`summary.md`) ve gösterge sayfası için veri (`extensions.json`) |

## 1. Var olan ağa depo eklemek

**Nasıl hesaplandı:** 27 depo sabit tutuldu. Bunlara 1'den 5'e kadar yeni depo eklendi. Her seferinde en iyi yerler arandı. Ölçü, "deprem her yerde olabilir" senaryolarıydı: her ilin merkezinde 7,0 büyüklüğünde birer deprem, toplam 81 senaryo. İki bakış açısı kullanıldı:

- **En kötü durum:** En kötü senaryoda depremzedelere ortalama kaç km yol gidilmesi gerektiği.
- **Ortalama durum:** 81 senaryonun ortalaması.

**Sonuçlar (en kötü duruma göre):**

| Eklenen depo sayısı | Eklenen iller | En kötü senaryoda ortalama yol | Bugüne göre |
|---:|---|---:|---:|
| 0 | – | 288 km | – |
| 1 | Giresun | 274 km | %5 daha iyi |
| 2 | Amasya, Siirt | 240 km | %17 daha iyi |
| 3 | Amasya, İstanbul, Siirt | 236 km | %18 daha iyi |
| 5 | Giresun, İstanbul, Kayseri, Konya, Siirt | 230 km | %20 daha iyi |

**Ne anlama geliyor:**

- Kazancın çoğu ilk 2 depodan geliyor. Sonrası çok az fark yaratıyor.
- 27 depoluk bir ağda en kötü durumu belirleyen şey büyük bir felaket değil. Tek bir ili etkileyen bir depremde o ilin kendi deposu yıkılıyor. Bu durumda en yakın yedek depo uzakta kalıyor. Bugünkü listede bunun en kötü örneği Samsun: Samsun deposu kaybedilirse yardım ortalama 288 km uzaktan geliyor. Yani 27 depo için asıl soru şu: "her deponun yakınında bir yedeği var mı?"
- Ortalama duruma göre kazanç küçük. 5 depo eklense bile iyileşme %8'de kalıyor.
- Listede İstanbul yok. Bu yüzden İstanbul hemen her hesapta ilk eklenen il oluyor. İstanbul'da AFAD deposu olmaması pek olası değil, listenin eksik olduğunu düşündürüyor. C biriminin kontrolü bu açıdan önemli.
- Geçmişteki 33 deprem üzerinden bakınca ekleme neredeyse hiçbir şey değiştirmiyor. Çünkü 27 depolu ağda bu depremlerde zaten kimse 6 saatten uzakta kalmıyor.

## 2. Depo taşımak (birini kapat, başka yerde aç)

Toplam depo sayısı aynı kaldı. 1, 2 ya da 3 depo kapatılıp yerine başka illerde depo açıldı.

| Taşıma sayısı | Kapatılan | Açılan | En kötü senaryoda yol | Toplam puan (normal gün + afet) |
|---:|---|---|---:|---:|
| 0 | – | – | 288 km | – |
| 1 | Yalova | İstanbul | 288 km (değişmedi) | %4,8 daha iyi |
| 2 | Elazığ, Kırıkkale | Amasya, Siirt | 240 km | %14 daha iyi |
| 3 | Elazığ, Muş, Yalova | Amasya, Bitlis, İstanbul | 236 km | %20 daha iyi |

- Tek bir taşıma (Yalova'yı İstanbul'a almak) afet durumunu değiştirmiyor. Normal günde ortalama yolu 64 km'den 47 km'ye indiriyor.
- İki taşıma, iki yeni depo eklemekle aynı afet kazancını veriyor (%17). Fark şu: taşımada yeni depo kurmak gerekmiyor.
- Hesap "hiçbir şey yapmamak" seçeneğini de içeriyor. Bu yüzden önerilen çözüm bugünkü durumdan hiçbir zaman kötü olamaz. Bunu bir test de kontrol ediyor.

## 3. Deprem yolları bozunca

**Varsayım:** Yalnızca depremden etkilenen illere giden ya da oradan çıkan yolculuklar yavaşlıyor. Yolculuğun deprem bölgesi içindeki kısmının süresi bir katsayıyla çarpılıyor. Bu kısmın uzunluğu, o ilden bölge dışındaki en yakın ile kadar olan sürüş süresi olarak alındı. Bölgeye yaklaşan dış yollar ise daha hafif bir katsayıyla yavaşlıyor. Bunun sebebi yardım konvoyları ve göç eden insanlardan oluşan trafik.

Türkiye için iller arası sürenin depremden sonra kaç kat uzadığını gösteren yayımlanmış bir sayı bulamadım. Bu yüzden tek bir değer seçmek yerine dört düzey denedim:

| Düzey | Bölge içi katsayı | Yaklaşma yolu katsayısı |
|---|---:|---:|
| Normal | 1,0 | 1,0 |
| Hafif | 1,5 | 1,0 |
| Orta (ana varsayım) | 2,0 | 1,2 |
| Ağır | 3,0 | 1,5 |

**2023 depremi (resmî 11 il). Depremzedelerin yüzde kaçı en yakın sağlam depodan 6 saatten uzakta?**

| Ağ | Kaybedilen depo | Normal yol | Orta bozulma | Ağır bozulma |
|---|---:|---:|---:|---:|
| 5 depo, en kısa yol modeli (Adana, Ankara, Diyarbakır, İstanbul, İzmir) | 2 | %80 | %100 (%19'u 12 saatten de uzak) | %100 (%80'i 12 saatten uzak) |
| 5 depo, "deprem her yerde" modeli (Adıyaman, Afyonkarahisar, İstanbul, Muş, Tokat) | 1 | %29 | %83 | %100 (%33'ü 12 saatten uzak) |
| AFAD, 27 depo (listesi doğrulanmamış) | 6 | %0 | %57 | %84 |

**Geçmişteki 33 depremin toplamında**, 6 saatten uzakta kalan depremzede oranı:

- 5 depolu en kısa yol modelinde, orta bozulmada %6'dan %63'e çıkıyor.
- "Deprem her yerde" modelinde %4'ten %44'e çıkıyor.
- 27 depolu AFAD ağında %0'dan %8'e çıkıyor.

Hiçbir ağda, hiçbir düzeyde, 24 saatten uzakta kalan depremzede yok.

**Ne anlama geliyor:** Normal yol süreleriyle yapılan hesap gecikmeyi oldukça küçük gösteriyor. Yollar orta düzeyde bozulduğunda bile, 27 depolu ağda 2023'teki depremzedelerin yarısından fazlası 6 saatten uzakta kalıyor. Az depolu ağlar bu konuda çok daha kırılgan.

## 4. İlk 72 saatte çadır yetişir mi?

**Nasıl hesaplandı:** Ayakta kalan her deponun stoğu, 72 saat içinde ulaşılabilen depremzede illere paylaştırıldı. Hesap, en çok ihtiyacı karşılayacak dağıtımı buluyor. Üç sınır var:

- depodaki stok,
- deponun kamyon sayısı,
- zaman. Kamyon gidip geliyor ve her sefere 2 saat yükleme-boşaltma ekleniyor.

Yollar "orta" düzeyde bozuk kabul edildi.

**Örnek değerler:**

- **Çadır ihtiyacı:** Depremzedelerin %20'si çadıra ihtiyaç duyuyor. Bu oran 2023 verisinden yaklaşık olarak alındı: BM'ye göre en az 3 milyon kişi yer değiştirdi, Barınma Kümesi'ne göre Nisan 2023'te yaklaşık 2,6 milyon kişi çadırdaydı, 11 ilin nüfusu ise yaklaşık 14 milyon.
- **Çadır başına kişi:** 1 aile çadırı 5 kişiye. Bu, Sphere insani yardım standartlarındaki kişi başı 3,5 m² kapalı alan ölçüsüne ve standartların 5 kişilik aile çadırı örneğine dayanıyor.
- **Toplam ihtiyaç:** Böylece 2023 için yaklaşık **562 bin çadır** gerekiyor. Karşılaştırma için, AFAD'ın açıklamasına dayanan basın haberine göre Şubat 2023 sonuna kadar 356 bin çadır kurulmuştu. İki sayı aynı büyüklükte.
- **Kamyon:** Bir kamyon 200 çadır taşıyor. Bu sayı kaynağa dayanmıyor, sadece örnek.

**Ana durum (her depoda 20 bin çadır ve 20 kamyon):**

| Ağ | 72 saatte karşılanan ihtiyaç |
|---|---:|
| 5 depo, en kısa yol modeli | %7 |
| 5 depo, "deprem her yerde" modeli | %11 |
| AFAD, 27 depo | %53 |

**Hassasiyet testleri:**

- **Darboğaz stok değil, kamyon.** Kamyon sayısı 20'de kaldıkça, depo başına stok 20 binden 160 bine çıksa da AFAD-27'de oran %55'te takılıyor. Depo başına 50 kamyon ve 40 bin çadırla oran %100'e çıkıyor.
- **Adil karşılaştırma.** Ülke genelinde aynı toplam stok ve aynı toplam kamyon (540) ağlara eşit bölündüğünde, 600 bin çadırla sonuçlar şöyle:
  - 5 depolu en kısa yol modeli: %35
  - 5 depolu "deprem her yerde" modeli: %61
  - AFAD-27: %54

  Yani 27 deponun üstünlüğünün bir kısmı, daha fazla toplam stok ve kamyon varsaymaktan geliyor. Kamyon sınırı kaldırıldığında oranlar %64, %85 ve %83 oluyor.
- **Zaman penceresi.** 24 saatte oranlar yaklaşık üçte bire düşüyor. AFAD-27'de 72 saatte %53 olan oran, 24 saatte %21.
- **Adalet seçeneği.** Hesap yalnızca "en çok çadırı ulaştır" diye kurulursa, yakın iller doyuruluyor ve uzak iller hiç almıyor. Ana durumda bazı iller %0 alıyor. Bunun yerine "en kötü durumdaki ili en yukarı çek" seçeneği de var. Bu seçenekle AFAD-27'de her il ihtiyacının %48'ini alıyor. Toplam oran %53'ten %48'e iniyor.

## Varsayımlar ve sınırlar

- **AFAD listesi.** 27 depoluk liste doğrulanmamış. İstanbul'un listede olmaması büyük olasılıkla bir eksiklik.
- **Yol bozulması.** Katsayılar ölçülmüş değil. Yalnızca hassasiyet aralığı olarak kullanılmalı. Hesapta yol kopması yok, sadece yavaşlama var. Gerçekte bazı yollar tamamen kapanabilir.
- **Kamyonlar.** Kamyonlar depolara bağlı kabul edildi. Gerçekte AFAD ülke genelinden ve özel sektörden araç toplar. Bu yüzden kamyon sınırı büyük olasılıkla fazla kötümser.
- **Hesabın basitleştirmeleri.** Kamyon seferleri kesirli sayılıyor. İl içindeki dağıtım, sıraya girme ve depoda yükleme kapasitesi hesaba katılmadı.
- **Malzeme çeşidi.** Tek malzeme (çadır) ve tek zaman penceresi (72 saat) var. Su, gıda ve battaniye birlikte ele alınmadı. Sphere'in kişi başı günde 15 litre su ölçüsü kodda yazılı, ama varsayılan hesapta kullanılmıyor.
- **İl düzeyi.** Her il tek nokta. İlçe düzeyinde sonuçlar farklı çıkabilir.
- **Kesinlik.** Ekleme ve taşıma hesapları deneme-yanılmaya dayalı bir arama yöntemiyle yapıldı, kesin en iyi olduğu ispatlanmadı. Küçük örneklerde (14 il) bütün seçenekleri tek tek deneyen hesapla aynı sonucu verdiği testlerle kontrol edildi.
- **"Deprem her yerde" senaryoları.** Bu senaryolarda 7,0'lık depremin etki yarıçapı yaklaşık 55 km. Bu yüzden çoğu senaryo tek bir ili etkiliyor. Bu da büyük ağlarda en kötü durumu "tek ilin deposu yıkıldı" durumuna çeviriyor.

## Doğrulanmış kaynaklar

- **Salman, F. S. ve Yücel, E. (2015).** Emergency facility location under random network damage: Insights from the Istanbul case. *Computers & Operations Research*, 62, 266–281. doi:10.1016/j.cor.2014.07.015
  - İstanbul'da yol hasarı altında depo yeri seçimi. Birbirine bağlı yol kopmalarını hesaba katmanın sonucu belirgin biçimde değiştirdiğini gösteriyor.
- **Chang, S. E. ve Nojima, N. (2001).** Measuring post-disaster transportation system performance: the 1995 Kobe earthquake in comparative perspective. *Transportation Research Part A*, 35(6), 475–494.
  - Kobe depreminden sonra yol ağının performans kaybı. Deprem sonrası yolculuk süresi verisinin çok kıt olduğunu da belirtiyor.
  - Bu kaynağın yalnızca özetini ve künyesini doğrulayabildim. Tam metindeki sayıları kullanmadım.
- **Sphere Association (2018).** *The Sphere Handbook*.
  - Barınma standardı: kişi başı en az 3,5 m² kapalı alan.
  - Su: kişi başı günde 15 litre gösterge değeri.
  - "Sphere in Practice" belgesinde 5 kişilik aile için 3,5 × 5 m çadır örneği var.
- **2023 depremi sayıları:**
  - BM (OCHA): en az 3 milyon kişi yer değiştirdi.
  - Barınma Kümesi (Shelter Cluster): Nisan 2023'te yaklaşık 2,6 milyon kişi çadırdaydı.
  - Daily Sabah, AFAD'a dayanarak: Şubat 2023 sonunda 356.419 çadır kurulmuştu.
  - ACAPS'in uyarısı: çadır ve konteynerde yaşayanlarla ilgili kapsamlı veri yok, sayılar tahmine dayanıyor.
- **2023'te ulaşım sorunları (yalnızca nitel destek):** Yılmaz (2023), *Scandinavian Journal of Trauma, Resuscitation and Emergency Medicine*, doi:10.1186/s13049-023-01108-7. Deprem bölgesine karayoluyla ulaşmanın, kurulan birden çok güzergaha rağmen zor olduğunu anlatıyor. Sayısal süre vermiyor.

## Açık işler

1. C birimi AFAD listesini doğruladığında `scripts/run_extensions.py` yeniden çalıştırılmalı. Listenin başındaki `AFAD_REPORTED` değişkeni güncellenmeli.
2. AFAD'ın gerçek stok ve kamyon verisi bulunursa örnek değerlerin yerine konmalı.
3. Yol bozulması katsayıları için 2023'e ait gerçek yolculuk süresi verisi aranabilir. Örneğin Karayolları Genel Müdürlüğü'nün kapalı yol kayıtları ya da navigasyon şirketlerinin verileri.
