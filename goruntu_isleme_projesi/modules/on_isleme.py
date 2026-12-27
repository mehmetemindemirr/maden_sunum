import sys
import cv2
import numpy as np


def griye_cevir(resim):
    if resim.ndim == 2:
        return resim
    return cv2.cvtColor(resim, cv2.COLOR_BGR2GRAY)


def gamma_uygula(gri, gamma):
    tablo = np.zeros(256, dtype=np.uint8)
    for r in range(256):
        tablo[r] = np.clip(255 * (r / 255) ** gamma, 0, 255)
    return cv2.LUT(gri, tablo)


def log_uygula(gri):
    c = 255 / np.log(1 + gri.max())
    sonuc = c * np.log(1 + gri.astype(np.float32))
    return sonuc.astype(np.uint8)


def otomatik_gamma(gri, hedef_ortalama=110):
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
