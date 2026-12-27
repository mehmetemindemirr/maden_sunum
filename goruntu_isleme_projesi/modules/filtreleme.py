import sys
import cv2
import numpy as np


def ortalama_filtre(resim, k=5):
    return cv2.blur(resim, (k, k))


def gauss_filtre(resim, k=5, sigma=1.4):
    return cv2.GaussianBlur(resim, (k, k), sigma)


def medyan_filtre(resim, k=5):
    return cv2.medianBlur(resim, k)


def keskinlestir(resim, k=5, sigma=1.4, miktar=1.5):
    bulanik = cv2.GaussianBlur(resim, (k, k), sigma)
    return cv2.addWeighted(resim, 1 + miktar, bulanik, -miktar, 0)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Kullanım: python -m modules.filtreleme <goruntu_yolu>")
    gri = cv2.imread(sys.argv[1], cv2.IMREAD_GRAYSCALE)
    cv2.imshow("ham | ortalama | gauss | medyan | keskin",
               np.hstack([gri, ortalama_filtre(gri), gauss_filtre(gri), medyan_filtre(gri), keskinlestir(gri)]))
    cv2.waitKey(0)
