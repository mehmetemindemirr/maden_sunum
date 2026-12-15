"""
on_isleme.py — Aşama 3: Ön işleme (gri seviye ve yoğunluk dönüşümleri)
Tek başına çalıştırma:  python -m modules.on_isleme <goruntu_yolu>
"""
import sys
import cv2
import numpy as np


def griye_cevir(resim):
    """BGR görüntüyü gri seviyeye çevirir. Zaten griyse olduğu gibi döndürür."""
    if resim.ndim == 2:
        return resim
    return cv2.cvtColor(resim, cv2.COLOR_BGR2GRAY)


def gamma_uygula(gri, gamma):
    """
    Gamma dönüşümü:  s = 255 * (r / 255) ** gamma
      gamma < 1  -> görüntü aydınlanır (karanlık görüntüler için)
      gamma > 1  -> görüntü kararır
    256 değerlik bir arama tablosu (LUT) hazırlanıp tek seferde uygulanır.
    """
    tablo = np.zeros(256, dtype=np.uint8)
    for r in range(256):
        tablo[r] = np.clip(255 * (r / 255) ** gamma, 0, 255)
    return cv2.LUT(gri, tablo)


def log_uygula(gri):
    """
    Logaritmik dönüşüm:  s = c * log(1 + r)
    Koyu bölgeleri açar, parlak bölgeleri sıkıştırır. c, en parlak piksel 255 olacak şekilde seçilir.
    """
    c = 255 / np.log(1 + gri.max())
    sonuc = c * np.log(1 + gri.astype(np.float32))
    return sonuc.astype(np.uint8)


def otomatik_gamma(gri, hedef_ortalama=110):
    """
    Ortalama parlaklığı hedef değere çekecek gamma'yı hesaplar.
    (ortalama/255) ** gamma = hedef/255  ->  gamma = log(hedef/255) / log(ortalama/255)
    Çok uç değerlere gitmesin diye 0.3 ile 3.0 arasında sınırlanır.
    """
    ortalama = np.clip(gri.mean(), 1, 254)
    gamma = np.log(hedef_ortalama / 255) / np.log(ortalama / 255)
    return float(np.clip(gamma, 0.3, 3.0))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Kullanım: python -m modules.on_isleme <goruntu_yolu>")
    gri = griye_cevir(cv2.imread(sys.argv[1]))
    gamma = otomatik_gamma(gri)
    print(f"Ortalama parlaklık {gri.mean():.0f}  ->  otomatik gamma = {gamma:.2f}")
    cv2.imshow("gri | gamma | log", np.hstack([gri, gamma_uygula(gri, gamma), log_uygula(gri)]))
    cv2.waitKey(0)
