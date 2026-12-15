"""
kenar_morfoloji.py — Aşama 6: Kenar tespiti ve morfolojik işlemler
Morfolojik işlemler ikili (0 ve 255'ten oluşan) görüntü üzerinde çalışır.
Tek başına çalıştırma:  python -m modules.kenar_morfoloji <goruntu_yolu>
"""
import sys
import cv2
import numpy as np


def sobel_kenar(gri):
    """Sobel: yatay ve dikey türevlerden kenar şiddetini hesaplar, 0-255 aralığına sıkıştırır."""
    gx = cv2.Sobel(gri, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gri, cv2.CV_32F, 0, 1, ksize=3)
    siddet = cv2.magnitude(gx, gy)
    return cv2.normalize(siddet, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)


def canny_kenar(gri, alt_esik=50, ust_esik=150):
    """
    Canny: Sobel'e göre ince ve temiz kenar verir.
    ust_esik üstündeki kenarlar kesin kabul edilir; alt ile üst arasındakiler sadece kesin kenara bağlıysa tutulur.
    """
    return cv2.Canny(gri, alt_esik, ust_esik)


def _kernel(boyut):
    """Elips şeklinde yapısal eleman (morfolojik işlemlerin 'penceresi')."""
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (boyut, boyut))


def erozyon(ikili, boyut=5):
    """Erosion: beyaz bölgeleri inceltir, küçük beyaz lekeleri siler."""
    return cv2.erode(ikili, _kernel(boyut))


def genisleme(ikili, boyut=5):
    """Dilation: beyaz bölgeleri kalınlaştırır, küçük boşlukları doldurur."""
    return cv2.dilate(ikili, _kernel(boyut))


def acma(ikili, boyut=5):
    """Opening = önce erosion, sonra dilation. Küçük gürültü noktalarını siler, büyük nesnelerin boyutunu korur."""
    return cv2.morphologyEx(ikili, cv2.MORPH_OPEN, _kernel(boyut))


def kapama(ikili, boyut=5):
    """Closing = önce dilation, sonra erosion. Nesnelerin içindeki küçük delikleri kapatır."""
    return cv2.morphologyEx(ikili, cv2.MORPH_CLOSE, _kernel(boyut))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Kullanım: python -m modules.kenar_morfoloji <goruntu_yolu>")
    gri = cv2.imread(sys.argv[1], cv2.IMREAD_GRAYSCALE)
    _, ikili = cv2.threshold(gri, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    cv2.imshow("canny | ikili | acma | kapama",
               np.hstack([canny_kenar(gri), ikili, acma(ikili), kapama(ikili)]))
    cv2.waitKey(0)
