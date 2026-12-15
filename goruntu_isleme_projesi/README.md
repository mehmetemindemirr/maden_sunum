# Karanlık Maden Görüntülerinde İyileştirme ve Renk Tabanlı KKD Segmentasyonu
**YZMSEC301 Görüntü İşleme — Dönem Projesi (50 Puan)**

---

## 1. Problem Tanımı

Yeraltı maden ocaklarında çekilen görüntüler karanlıktır, aydınlatma eşit değildir (kask lambasının
oluşturduğu parlak bölge, çevredeki koyu alanlar) ve bazı ortamlarda ışığın rengi görüntüyü bozar (yeşilimsi aydınlatma).
Bu koşullarda görüntüdeki **iş güvenliği donanımının (KKD)**, yani **sarı baret** ile **turuncu/kırmızı yeleğin**,
bilgisayarla ayırt edilmesi zorlaşır.

**Amaç:** Görüntüyü önce iyileştirmek (parlaklık, kontrast, gürültü), ardından **klasik görüntü işleme yöntemleriyle**
(derin öğrenme kullanmadan) baret ve yelek bölgelerini segmente edip saymak.

- **Girdi:** `data/giris/` içindeki 9 maden görüntüsü (iki farklı kaynak: `maden_*` ve `mert_*`)
- **Çıktı:** İyileştirilmiş görüntü, baret/yelek maskeleri, bulunan nesne sayısı ve konumu, orijinal–işlenmiş karşılaştırma panelleri, ölçüm tabloları

### Veri setinin özellikleri
| Özellik | Gözlem |
|---|---|
| Görüntü sayısı | 9 (4 adet `maden_*` 1080x1920, 5 adet `mert_*` 2419x3225; hepsi dikey, renkli) |
| Parlaklık | Ortalama gri seviye 50-94 arası: karanlık |
| Zorluklar | Kask lambası halo'su, yeşil aydınlatma, sarı iş makineleri ve sarımsı çamur/kum (baret rengine benziyor) |

---

## 2. Hoca İsterleri ↔ Modül Eşlemesi

| # | Aşama | Modül | Fonksiyonlar |
|---|---|---|---|
| 1-2 | Problem, görüntü inceleme | `goruntu_inceleme.py` | `goruntu_oku`, `boyutlandir`, `gri_mi`, `bilgi_al`, `bilgi_yazdir` |
| 3 | Ön işleme (yoğunluk dönüşümü) | `on_isleme.py` | `griye_cevir`, `gamma_uygula`, `log_uygula`, `otomatik_gamma` |
| 4 | Histogram | `histogram.py` | `histogram_hesapla`, `histogram_esitle`, `clahe_uygula`, `histogram_ciz` |
| 5 | Uzamsal filtreleme | `filtreleme.py` | `ortalama_filtre`, `gauss_filtre`, `medyan_filtre`, `keskinlestir` |
| 6 | Kenar / morfoloji | `kenar_morfoloji.py` | `sobel_kenar`, `canny_kenar`, `erozyon`, `genisleme`, `acma`, `kapama` |
| 7 | Segmentasyon | `segmentasyon.py` | `otsu_esikle`, `renk_maskesi`, `bagli_bilesenler`, `watershed_uygula` |
| 8 | Karşılaştırma | `karsilastirma.py` | `olc`, `tablo_yaz`, `panel_olustur` |
| 9 | Sonuç ve bulgular | Bu README (Bölüm 8) ve rapor | — |

### Asgari unsur kontrol listesi
- [x] En az 3 görüntü → 9 görüntü
- [x] Yoğunluk dönüşümü / histogram → gamma, log, histogram eşitleme, CLAHE
- [x] Yumuşatma veya keskinleştirme → ortalama, Gauss, medyan, keskinleştirme
- [x] Kenar tespiti veya morfolojik işlem → Sobel, Canny, erozyon, genişleme, açma, kapama
- [x] Segmentasyon → Otsu eşikleme, HSV renk tabanlı segmentasyon, watershed
- [x] Orijinal / işlenmiş yan yana gösterim → `cikti/<görüntü>/00_ozet_karsilastirma.png`
- [x] Yöntem gerekçeleri → Bölüm 5
- [ ] En az üç yorum → **Bölüm 8'i kendi cümlelerinle doldur**
- [x] Çalışır, tekrar üretilebilir kod → `python main.py`

---

## 3. İşlem Akışı

```
Orijinal (renkli)
   │
   ├─► Gri ─► Gamma ─► CLAHE ─► Filtre (Gauss) ─► Canny / Sobel
   │            (gri görüntü yolu: parlaklık ve kontrast iyileştirme, kenar)
   │
   └─► HSV'nin V kanalına Gamma + CLAHE ─► Gauss filtre ─► HSV renk maskesi (baret, yelek)
                                                              ─► Açma + Kapama
                                                              ─► Bağlı bileşenler + filtreler
                                                              ─► Watershed ─► Sonuç (kutular)

Karşılaştırma için: Gri görüntüde Otsu eşikleme (sonuç: renk tabanlı yöntemden çok daha kötü)
```

---

## 4. Kurulum ve Çalıştırma

```bash
pip install -r requirements.txt
python main.py                     # data/giris içindeki tüm görüntüler
python main.py --giris foto.jpg    # tek görüntü
python main.py --goster            # panelleri ekranda da aç (canlı sunum için)
```

Her modül tek başına da çalışır:
```bash
python -m modules.goruntu_inceleme data/giris/mert_s1_f0043.jpg
python -m modules.histogram data/giris/maden_0561.jpg
```

### Klasör yapısı
```
├── main.py            Tüm modülleri sırayla çağıran ana akış
├── config.py          Tüm parametreler (eşikler, HSV aralıkları, pencere boyutları)
├── requirements.txt
├── data/giris/        İşlenecek görüntüler
├── cikti/             Sonuçlar (otomatik oluşur)
└── modules/           goruntu_inceleme, on_isleme, histogram, filtreleme,
                       kenar_morfoloji, segmentasyon, karsilastirma
```

**Bağımsızlık kuralı:** Hiçbir modül başka bir modülü veya `config.py`'yi import etmez; sadece `cv2`, `numpy`
(ve çizim için `matplotlib`) kullanır. Parametreleri `main.py` okuyup fonksiyonlara argüman olarak verir.
Bir modülü değiştirmek diğerlerini bozmaz.

### Çıktılar (`cikti/<görüntü_adı>/`)
| Dosya | İçerik |
|---|---|
| `00_ozet_karsilastirma.png` | Orijinal → gri → iyileştirilmiş → filtreli → kenar → KKD maskesi → sonuç (**sunumda bunu göster**) |
| `03_04_onisleme_histogram.png` | Gamma, log, histogram eşitleme, CLAHE karşılaştırması |
| `04_histogramlar.png` | Dört aşamanın histogramları |
| `05_filtreleme.png` | Ortalama, Gauss, medyan, keskinleştirme |
| `06_kenar_morfoloji.png` | Sobel, Canny, erozyon, genişleme, açma+kapama |
| `07_segmentasyon.png` | Otsu karşılaştırması, iyileştirmesiz/iyileştirilmiş baret maskesi, temiz maskeler, watershed |
| `08_olcumler.csv` | Her aşamanın ortalama, kontrast (std) ve keskinlik değeri |
| `07_sonuc.png` | Baret (sarı kutu) ve yelek (kırmızı kutu) işaretli son görüntü |
| `../ozet.csv` | Tüm görüntülerin tek tabloda özeti |

---

## 5. Modüller ve Yöntem Seçimi Gerekçeleri

### `goruntu_inceleme.py` (Aşama 1-2)
Boyut, kanal sayısı, veri tipi, min/max/ortalama/std okunur ve ekrana yazdırılır (`bilgi_yazdır`).
`gri_mi`, renk analizinin anlamlı olup olmadığını anlamak içindir (kanallar birbirine çok yakınsa görüntü gridir).
`boyutlandir`, görüntülerin genişliğini 600 piksele indirir, yüksekliği oranla hesaplar; derste istenen bir işlem değil,
pratik gerekçesi var: telefon fotoğrafları çok büyük (3225 piksel yüksekliğe kadar), küçültmek işlemi hızlandırır
ve tüm görüntüleri aynı ölçekte karşılaştırmayı sağlar. Alan sınırları görüntü alanının oranı olarak verildiği için sonuç ölçekten bağımsızdır.

### `on_isleme.py` (Aşama 3)
- **Gamma (s = 255·(r/255)^γ):** Karanlık görüntülerde ana araç. `otomatik_gamma`, ortalama parlaklığı hedefe (110) çekecek γ'yı
  `γ = log(hedef/255) / log(ortalama/255)` ile hesaplar. γ<1 görüntüyü aydınlatır.
- **Log dönüşümü:** Karşılaştırma için; koyu bölgeleri açar ama parlak bölgelerin kontrastını sıkıştırır.

### `histogram.py` (Aşama 4)
- **Histogram eşitleme:** Gri seviyeleri 0-255'e yayar, kontrastı artırır. Aydınlatma eşit olmadığında (kask lambası) bazı bölgeleri aşırı parlatabilir.
- **CLAHE:** Histogram eşitlemenin yerel hali. Görüntüyü bloklara bölüp her bloğu ayrı eşitler; `clip_limit` gürültünün aşırı artmasını sınırlar.
  Seçilen iyileştirme **Gamma + CLAHE**'dir: önce gamma genel parlaklığı düzeltir, sonra CLAHE yerel kontrastı artırır.

### `filtreleme.py` (Aşama 5)
- **Ortalama:** En basit yumuşatma, kenarları da bulandırır.
- **Gauss:** Merkeze daha çok ağırlık verir, kenarları ortalamadan az bozar. **Segmentasyondan önce varsayılan filtre.**
- **Medyan:** Tuz-biber gürültüsüne karşı etkili, kenarları korur.
- **Keskinleştirme (unsharp mask):** `orijinal + miktar·(orijinal − bulanık)`. Kenarları belirginleştirir ama gürültüyü de büyütür; bu yüzden segmentasyona girdi olarak verilmez, yalnızca karşılaştırılır.

### `kenar_morfoloji.py` (Aşama 6)
- **Sobel / Canny:** Canny, çift eşik sayesinde Sobel'den daha ince ve temiz kenar verir. Gürültüye duyarlı olduğu için filtrelenmiş görüntüye uygulanır.
- **Erozyon / Genişleme:** Beyaz bölgeleri inceltir / kalınlaştırır (karşılaştırma için gösterilir).
- **Açma (opening) + Kapama (closing):** Asıl temizlik adımı. Açma küçük gürültü noktalarını siler, kapama nesne içindeki küçük boşlukları doldurur.

### `segmentasyon.py` (Aşama 7)
- **Otsu (karşılaştırma):** Gri görüntüde tek bir eşikle iki sınıfa ayırır. Bu sahnelerde işe yaramaz çünkü baret/yelek "parlak" değil, **renkli**: kaya, kum ve ışık lekeleri de eşiği geçiyor. Bu başarısızlık yöntem seçiminin gerekçesidir.
- **HSV renk tabanlı segmentasyon (asıl yöntem):** HSV'de renk tonu (H) parlaklıktan ayrıldığı için karanlık sahnede bile renge göre ayırma yapılabilir.
  Baret için sarı, yelek için turuncu ve kırmızı aralıklar kullanılır. Kırmızı H=0 ve H=179 uçlarında olduğu için iki aralık gerekir.
- **Renkli görüntünün iyileştirilmesi:** Gamma + CLAHE doğrudan BGR'ye uygulanırsa renkler bozulur. Bu yüzden görüntü HSV'ye çevrilip **yalnızca V (parlaklık) kanalına** uygulanır, H ve S dokunulmadan kalır.
- **Bağlı bileşen filtreleri:** Renk maskesi çamur, kum, sarı makine gibi yanlış bölgeler de içerir. Her beyaz bölge için üç filtre uygulanır:
  - **Alan oranı:** çok küçük (gürültü) ve çok büyük (makine) bölgeler elenir
  - **Doluluk (alan / kutu alanı):** dağınık, parçalı lekeler (çamur) elenir
  - **En/boy oranı:** uzun-ince bölgeler (makinenin sarı direkleri) elenir; baret yaklaşık karedir
- **Watershed:** Mesafe haritasından işaretler (marker) üretip birbirine değen nesneleri ayırmayı dener.

### `karsilastirma.py` (Aşama 8)
Görüntü işlemez; ölçer ve çizer. Ölçümler: **ortalama** (parlaklık), **std** (kontrast göstergesi),
**keskinlik** (Laplace varyansı: yüksek = keskin ya da gürültülü, düşük = bulanık).

---

## 6. Parametre Ayarı (`config.py`)

| Parametre | Ne yapar | Nasıl ayarlandı |
|---|---|---|
| `HEDEF_ORTALAMA` | Gamma'nın çekeceği ortalama parlaklık | 110 (orta gri) |
| `CLAHE_CLIP`, `CLAHE_IZGARA` | CLAHE şiddeti ve blok sayısı | Varsayılan 2.0 ve 8x8 |
| `SEGMENTASYON_FILTRESI` | gauss / ortalama / medyan | Gauss |
| `BARET_RENKLERI` | Sarı için HSV aralığı | S≥170: gerçek baretler S≈180-200, çamur/kum S≈110-165 |
| `YELEK_RENKLERI` | Turuncu ve kırmızı HSV aralıkları | Turuncu H≤14: çamurun tonu H≈17-20 ile karışmasın diye |
| `MIN_DOLULUK`, `MAX_EN_BOY` | Şekil filtresi | Gerçek baretlerin doluluğu ≈0.5-0.7, en/boy ≈1-1.5 |

Aralıklar deneme-yanılma ile ayarlandı: aday bölgelerin HSV ortalamaları yazdırılıp doğru/yanlış adaylar karşılaştırıldı.

---

## 7. Örnek Çalıştırma Sonuçları

Ön işleme sonucu ortalama parlaklık tüm görüntülerde yaklaşık 100-118 aralığına çekildi ve kontrast (std) arttı.

| Görüntü | Parlaklık (önce → sonra) | Baret | Yelek | Gözlem (panellere bakarak) |
|---|---|---|---|---|
| maden_0046 | 87 → 114 | 2 | 2 | İki baret doğru; yelekler doğru ama kırmızı yelek parçalı bulundu |
| maden_0561 | 55 → 108 | 0 | 0 | Yeşil ışık sarıyı kaydırdığı için yerdeki baret kaçırıldı |
| maden_0628 | 50 → 106 | 0 | 0 | Yeşil ışık; beyaz tulumlu kişi var, yelek/baret yok |
| maden_0649 | 80 → 118 | 0 | 2 | Yelekler doğru; yeşil ışık yüzünden baretler kaçırıldı |
| mert_s1_f0043 | 58 → 105 | 1 | 1 | İkisi de doğru |
| mert_s2_f0021 | 86 → 111 | 1 | 2 | Baret ve yelek doğru, ikinci yelek kutusu parça |
| mert_s2_f0028 | 94 → 113 | 3 | 1 | 1 baret doğru, 2 tanesi sarı makine parçası (yanlış pozitif) |
| mert_s4_f0029 | 80 → 110 | 0 | 1 | Kişilerde baret yok (doğru); iki kırmızı yelekten biri kısmen bulundu |
| mert_s4_f0051 | 64 → 97 | 1 | 0 | Baret doğru; koyu renkli yelek bulunamadı |

*(Bu tablo benim panellere bakarak yaptığım gözlemdir. Sen de panelleri açıp doğrulamalı, gerekirse düzeltmelisin.)*

### Bilinen sınırlılıklar
- **Renkli aydınlatma:** Yeşil ışık altında sarı baret sarı görünmüyor, HSV aralığı kaçırıyor.
- **Sarı iş makineleri:** Baret rengine çok benzediği için filtrelere rağmen küçük yanlış pozitifler kalıyor.
- **Açık/soluk kırmızı yelek:** Beyaz tulum üzerindeki kırmızı yelek parça parça bulunabiliyor.
- Yöntem **renk** bilgisine dayanır; baret/yelek rengi olmayan nesneleri bulamaz.

---

## 8. Sonuç ve Bulgular — **BUNU KENDİ CÜMLELERİNLE YAZ**

Hoca bulguların öğrencinin kendi gözlem ve cümleleriyle yazılmasını istiyor. `python main.py` çalıştırıp
`08_olcumler.csv` dosyalarına ve panellere baktıktan sonra şu sorulara cevap ver:

1. Gamma, histogram eşitleme ve CLAHE arasında hangisi sende en iyi sonucu verdi? Hangisi gürültüyü ya da parlak bölgeleri bozdu? (`04_histogramlar.png` ve `08_olcumler.csv`)
2. Ortalama, Gauss ve medyan filtrelerinden hangisini seçtin, neden? Keskinleştirme neden segmentasyona verilmedi?
3. Aynı görüntüde Otsu ile renk tabanlı yöntem arasındaki fark nedir? (`07_segmentasyon.png`)
4. `iyileştirmesiz` ve `iyileştirilmiş` baret maskeleri arasında fark var mı? Hangi görüntülerde var, hangilerinde yok?
5. Yöntem hangi görüntülerde başarısız oldu ve neden?

Bulgu 1: ...
Bulgu 2: ...
Bulgu 3: ...
Sınırlılıklar: ...

---

## 9. Sunum Planı (4 dk + 2 dk soru, en fazla 3 slayt)

1. **Problem ve veri:** Karanlık, eşit olmayan aydınlatma, 3 örnek görüntü
2. **İşlem akışı:** Bölüm 3'teki şema, kullanılan yöntemler ve neden seçildikleri
3. **Sonuç:** `00_ozet_karsilastirma.png`, 3 bulgu, sınırlılıklar
4. **Canlı demo:** `python main.py --giris data/giris/mert_s1_f0043.jpg --goster`

### Sorulabilecek sorular
- Gamma 1'den küçükse ne olur? / Neden CLAHE, normal histogram eşitleme değil? `clip_limit` ne işe yarar?
- Gauss ile ortalama filtre farkı nedir? / Neden segmentasyondan önce filtre uyguladın?
- Opening ile closing farkı nedir? / Canny'deki iki eşik ne anlama geliyor?
- Otsu eşiği nasıl buluyor, neden burada başarısız? / HSV'nin RGB'ye göre avantajı nedir?
- Renk uzayında neden sadece V kanalını iyileştirdin?
- Watershed'de mesafe haritası ne işe yarıyor?

---

## 10. Yapay Zekâ Kullanım Notu
Kodun iskeleti bir yapay zekâ asistanıyla birlikte hazırlandı. Her fonksiyonun ne yaptığını, parametrelerin etkisini ve
neden seçildiğini açıklayabilmem gerekiyor; bu yüzden kodu okudum, `config.py` değerlerini değiştirip sonuçlarını denedim
ve bulguları kendi gözlemlerimle yazdım. *(Bu cümleyi gerçekten yaptıklarına göre düzenle.)*

---

## 11. Yapılacaklar
- [ ] Kodu modül modül oku, her fonksiyonu anlatabilir hale gel
- [ ] `python main.py` çalıştır, panelleri ve `ozet.csv`'yi incele
- [ ] Bölüm 7'deki gözlem tablosunu kendi gözünle doğrula
- [ ] Bölüm 8'i kendi cümlelerinle yaz
- [ ] 2-3 sayfalık rapor + 3 slayt + demo provası
