# E Birimi Raporu: Yazılım Kalitesi ve Tekrarlanabilirlik

Tarih: 3 Aralık 2026 · Dal: `v2-robust-study`

## Kısaca

Bu birimin işi, projenin "bir öğrencinin kendi bilgisayarında çalışan kodu" gibi değil,
**herkesin kurup aynı sonucu alabileceği, düzenli bir karar destek yazılımı** gibi görünmesini
ve öyle çalışmasını sağlamaktı. Hesaplama mantığına dokunulmadı; sonuçlar aynı kaldı.
Var olan 34 testin hepsi her değişiklikten sonra yeniden çalıştırıldı ve hepsi geçti.

## Ne eklendi, neden önemli?

| Eklenen dosya | Ne işe yarar | Güvenilirliğe katkısı |
|---|---|---|
| `pyproject.toml` | Projeyi tek komutla kurulabilen bir Python paketi (`facloc`) yapar. Gerekli kütüphaneleri ve en düşük sürümlerini yazar | Başka biri projeyi indirip `pip install -e .` ile kurabilir; "bende çalışıyordu" sorunu azalır |
| Kod denetimi ayarı (aynı dosyada) | Kodu otomatik okuyan bir denetleyici (ruff) için kurallar: kullanılmayan değişken, karışık içe aktarma sırası, çok uzun satır, olası hata kalıpları | Kod tutarlı ve temiz görünür; küçük hatalar erken yakalanır |
| `.github/workflows/tests.yml` | GitHub'a her gönderimde ve her birleştirme isteğinde, Python'un 3 sürümünde (3.11, 3.12, 3.13) önce kod denetimini, sonra testleri kendiliğinden çalıştırır | Depoya bakan biri yeşil "geçti" işaretini görür; projenin bugün de çalıştığı kanıtlanır |
| `.github/workflows/pages.yml` ve `docs/index.html` | Ana dala her gönderimde `docs/` klasörünü (etkileşimli panoyu) GitHub Pages'te yayınlar; ana sayfa panoya yönlendirir | Panoyu görmek için kimsenin bir şey indirmesi gerekmez, bağlantı yeterli |
| `CITATION.cff` | Projenin nasıl kaynak gösterileceğini yazar (yazar, sürüm 2.0.0, tarih, lisans, depo adresi) | GitHub sayfasında "Bu depoyu kaynak göster" düğmesi çıkar; akademik ciddiyet sinyali |
| `docs/model_card.md` | Modelin kimlik kartı: ne için kullanılır, ne için **kullanılmaz**, girdiler, çıktılar, varsayımlar, yapılan doğrulamalar, bilinen sınırlar, etik konular, bakım | Hayati bir alanda modelin sınırlarını açıkça yazmak, okuyanın modele körü körüne güvenmesini engeller |
| `docs/data_card.md` | Veri kimlik kartı: her veri dosyasının kaynağı, lisansı, tarihi, bilinen sorunları | Verinin nereden geldiği ve hangi şartlarla kullanılabileceği belli olur |
| `CHANGELOG.md` | Sürüm geçmişi: 1.0.0 (12 Kasım 2026, ilk sürüm) ve 2.0.0 (bu dal) | Eski sürümdeki %57 iddiasının **neden geri çekildiği** açıkça kayıt altında |
| `Makefile` | Kısa komutlar: `make install`, `make test`, `make lint`, `make study`, `make dashboard` | Yeni gelen biri neyi hangi sırayla çalıştıracağını hemen görür |

### Model kartında öne çıkanlar

- Model **araştırma ve karar desteği** içindir; **gerçek bir depo yerleşim planı değildir**,
  AFAD'ın mevcut ağını değerlendirmez.
- Yapılan doğrulamalar tek tek yazıldı: deprem bırakarak sınama (her depremi gizleyip modeli
  ona karşı test etmek), 1998 kesim testi (1998'e kadarki depremlerle planlayıp sonrasıyla
  ölçmek), hiç gerçek deprem görmeyen "her yerde deprem olabilir" modeli, yeniden örnekleme ile
  kararlılık testi, ve hızlı yöntemin sonucunun küçük örneklerde tüm olasılıkları tek tek deneyerek,
  büyük örnekte de kesin çözücüyle karşılaştırılması.
- Dürüstçe yazılan bir nokta: önerilen modelin büyük örneğinde kesin çözücü 25 dakikada
  bitmedi; yani hızlı yöntemin bulduğu çözüm iyidir ama **en iyi olduğu kanıtlanmamıştır**.
- Etik bölümü: hayati bir alanda modele aşırı güven riski; nüfusa göre ağırlık veren modellerin
  seyrek nüfuslu doğu illerini geride bırakabilmesi (bölgeler arası adalet); yakın tarihli bir
  felakete göre ayar yapmanın yanıltıcılığı (v1'in hatası).

### Veri kartında öne çıkanlar

- Yol mesafeleri OpenStreetMap verisinden türetildi; bu verinin lisansı (ODbL) **kaynak
  gösterme** ve türetilmiş veriyi **aynı şartla paylaşma** ister. Deprem listesi Vikipedi'den
  derlendi (CC BY-SA, yine kaynak gösterme ve aynı şartla paylaşma). Nüfus TÜİK'in resmi verisi.
  Yani kod MIT lisanslı olsa da verinin tamamı MIT değil; bu artık açıkça yazıyor.
- Bilinen sorunlar yazıldı: il merkezi koordinatlarının kaynağı belgelenmemiş; yol
  sorgusunun hangi sunucuda ve hangi harita tarihiyle yapıldığı kaydedilmemiş; deprem listesinde
  büyüklük türleri karışık (Mw, Ms, belirtilmemiş); yol mesafeleri depremde hasar görmemiş
  yolları varsayar; gidiş ve dönüş mesafesi bazı il çiftlerinde 263 km'ye kadar farklı.

## Kod denetimi bulguları

Bana verilen dosyalarda (paket kodu, iki test dosyası, pano oluşturucu) **38 bulgu** vardı.
Hepsi düzeltildi, davranış değişmedi, 34 test geçiyor:

- 18 yerde tek satıra noktalı virgülle yazılmış birden fazla komut ayrı satırlara bölündü
  (`robust.py`).
- 11 çok uzun satır kısaltıldı (anlam değişmeden).
- 3 kullanılmayan değişken silindi (`robust.py` içinde hiç kullanılmayan üç boş liste).
- 2 döngüde kullanılmayan döngü değişkeni "kullanılmıyor" diye işaretlendi.
- 3 dosyada içe aktarma satırları düzenli sıraya kondu.
- 1 gereksiz tırnaklı tür bilgisi sadeleştirildi.

Dokunmamam istenen `scripts/run_study.py` dosyasında 21 küçük biçim bulgusu var (uzun satırlar,
içe aktarma sırası, bir `zip` çağrısında açık uzunluk kontrolü yok). Yayınlanmış sonuçların bu
dosyadan birebir izlenebilmesi için dosyaya dokunulmadı; denetleyici bu dosyadaki bu üç bulgu
türünü şimdilik görmezden gelecek şekilde ayarlandı (ayarda gerekçesiyle yazılı).

## Geriye kalanlar

1. **Diğer birimlerin yeni dosyalarında 39 denetim bulgusu var** (`src/facloc/extensions.py`,
   `src/facloc/hazard.py`, `scripts/run_extensions.py`, `tests/test_hazard.py`). Bunlar
   düzeltilmeden GitHub'daki otomatik kontrol **kırmızı** görünür. Hepsi biçimsel (uzun satır,
   noktalı virgül, kullanılmayan değişken); düzeltilmesi kolay.
2. Bu rapor yazılırken diğer birimlerin bazı testleri henüz hata veriyordu (onlar hâlâ
   çalışıyordu); birleştirmeden sonra tüm testler yeniden çalıştırılmalı.
3. `README.md` içindeki "Kullanım" bölümüne `pip install -e .[dev]` ve `make` komutları
   eklenmeli; model kartı ve veri kartına bağlantı verilmeli (README bu birimin dosyası değildi).
4. Veri kartına diğer birimlerin eklediği yeni veri dosyaları (ör. `data/districts.csv`,
   tehlike haritası verisi) için bölüm eklenmeli.
5. **GitHub Pages**: Gizli (özel) depolarda Pages yalnızca ücretli GitHub planlarında çalışır.
   Ücretsiz hesapta pano, **depo herkese açık yapıldıktan sonra** yayına girer. Bir kez
   Ayarlar > Pages > Kaynak: "GitHub Actions" seçilmeli. Yayın, ana dal adının `main`
   olduğunu varsayar.
6. Bu bilgisayarda `make` programı kurulu değil; Makefile'daki komutlar elle de
   çalıştırılabilir (her hedefin altındaki satır). GitHub'daki sunucularda sorun yok.
7. Yerel bilgisayarda testleri çalıştırırken `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` gerekiyor
   (bu bilgisayardaki başka bir eklentiyle çakışma); GitHub'da gerekmez.
