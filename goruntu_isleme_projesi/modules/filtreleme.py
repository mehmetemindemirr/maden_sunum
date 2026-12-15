"""
filtreleme.py — Aşama 5: Uzamsal filtreleme
Hem gri hem renkli (BGR) görüntüde çalışır.
Tek başına çalıştırma:  python -m modules.filtreleme <goruntu_yolu>
"""
import sys
import cv2
import numpy as np


def ortalama_filtre(resim, k=5):
    """Ortalama (mean) filtre: k x k komşuluğun ortalamasını alır. En basit yumuşatma, kenarları da bulandırır."""
    return cv2.blur(resim, (k, k))


def gauss_filtre(resim, k=5, sigma=1.4):
    """Gauss filtresi: merkezdeki piksele daha çok ağırlık verir; ortalamaya göre kenarları daha az bozar."""
    return cv2.GaussianBlur(resim, (k, k), sigma)


def medyan_filtre(resim, k=5):
    """Medyan filtre: komşulukların ortanca değerini alır. Tuz-biber gürültüsüne karşı çok etkilidir."""
    return cv2.medianBlur(resim, k)


def keskinlestir(resim, k=5, sigma=1.4, miktar=1.5):
    """
    Unsharp masking ile keskinleştirme:
        sonuc = orijinal + miktar * (orijinal - bulanık)
    (orijinal - bulanık) görüntünün detay/kenar kısmıdır; bunu geri ekleyince kenarlar belirginleşir.
    """
    bulanik = cv2.GaussianBlur(resim, (k, k), sigma)
    return cv2.addWeighted(resim, 1 + miktar, bulanik, -miktar, 0)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Kullanım: python -m modules.filtreleme <goruntu_yolu>")
    gri = cv2.imread(sys.argv[1], cv2.IMREAD_GRAYSCALE)
    cv2.imshow("ham | ortalama | gauss | medyan | keskin",
               np.hstack([gri, ortalama_filtre(gri), gauss_filtre(gri), medyan_filtre(gri), keskinlestir(gri)]))
    cv2.waitKey(0)
