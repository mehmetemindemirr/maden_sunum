"""
config.py — Proje ayarları
Tüm sabit sayılar burada durur. Modüller bu dosyayı import ETMEZ (birbirinden bağımsız
kalsınlar diye); main.py buradaki değerleri okuyup modüllere argüman olarak verir.
"""
from pathlib import Path

# ---------------- Klasörler ----------------
PROJE_KOKU = Path(__file__).resolve().parent
GIRIS_KLASORU = PROJE_KOKU / "data" / "giris"    # işlenecek görüntüler
CIKTI_KLASORU = PROJE_KOKU / "cikti"             # sonuçlar buraya yazılır
UZANTILAR = (".png", ".jpg", ".jpeg", ".bmp")

# ---------------- Aşama 1-2: Yükleme ----------------
GENISLIK = 600            # Tüm görüntüler bu genişliğe küçültülür (en-boy oranı korunur)

# ---------------- Aşama 3: Ön işleme ----------------
HEDEF_ORTALAMA = 110      # Otomatik gamma, ortalama parlaklığı bu değere çeker

# ---------------- Aşama 4: Histogram ----------------
CLAHE_CLIP = 2.0          # CLAHE kontrast sınırı
CLAHE_IZGARA = (8, 8)     # CLAHE blok sayısı

# ---------------- Aşama 5: Filtreleme ----------------
FILTRE_BOYUTU = 5         # Pencere boyutu (tek sayı olmalı)
GAUSS_SIGMA = 1.4
KESKINLIK_MIKTARI = 1.5
SEGMENTASYON_FILTRESI = "gauss"   # Segmentasyondan önce kullanılacak filtre: gauss | ortalama | medyan

# ---------------- Aşama 6: Kenar / morfoloji ----------------
CANNY_ALT, CANNY_UST = 50, 150
MORFOLOJI_BOYUTU = 5

# ---------------- Aşama 7: Segmentasyon (renk tabanlı KKD) ----------------
# HSV aralıkları (OpenCV'de H: 0-179, S: 0-255, V: 0-255). Her aralık: (alt, üst)
BARET_RENKLERI = [((20, 170, 140), (35, 255, 255))]                  # sarı baret (doygun sarı)
YELEK_RENKLERI = [((5, 150, 120), (14, 255, 255)),                   # turuncu yelek / mont
                  ((0, 150, 100), (4, 255, 255)),                    # kırmızı (0 civarı)
                  ((170, 150, 100), (179, 255, 255))]                # kırmızı (179 civarı)
# Çamur ve kum da sarımsı-kahverengi olduğu için doygunluk (S) eşiği yüksek tutuldu ve turuncu için H üst sınırı 14.

# Nesne filtresi: alan sınırları görüntü alanının oranıdır (çözünürlükten bağımsız olsun diye)
BARET_MIN_ORAN, BARET_MAX_ORAN = 0.0008, 0.02
YELEK_MIN_ORAN, YELEK_MAX_ORAN = 0.002, 0.15
MIN_DOLULUK = 0.4         # nesne alanı / kutu alanı; bundan düşükse dağınık leke sayılıp elenir
MAX_EN_BOY = 2.5          # kutunun uzun kenarı / kısa kenarı; bundan büyükse uzun-ince nesne sayılıp elenir
WATERSHED_ORAN = 0.45
