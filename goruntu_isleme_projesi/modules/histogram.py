import sys
import cv2
import numpy as np
import matplotlib.pyplot as plt


def histogram_hesapla(gri):
    return cv2.calcHist([gri], [0], None, [256], [0, 256]).ravel()


def histogram_esitle(gri):
    return cv2.equalizeHist(gri)


def clahe_uygula(gri, clip_limit=2.0, izgara=(8, 8)):
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=izgara)
    return clahe.apply(gri)


def histogram_ciz(resimler, basliklar, kayit_yolu, goster=False):
    fig, eksenler = plt.subplots(1, len(resimler), figsize=(4.2 * len(resimler), 3.2))
    for ax, gri, baslik in zip(np.atleast_1d(eksenler), resimler, basliklar):
        ax.bar(range(256), histogram_hesapla(gri), width=1.0, color="#444444")
        ax.set_title(f"{baslik}\nort={gri.mean():.0f}  std={gri.std():.0f}", fontsize=9)
        ax.set_xlim(0, 255)
        ax.set_xlabel("Gri seviye")
    np.atleast_1d(eksenler)[0].set_ylabel("Piksel sayısı")
    fig.tight_layout()
    fig.savefig(kayit_yolu, dpi=110)
    if goster:
        plt.show()
    plt.close(fig)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Kullanım: python -m modules.histogram <goruntu_yolu>")
    gri = cv2.imread(sys.argv[1], cv2.IMREAD_GRAYSCALE)
    histogram_ciz([gri, histogram_esitle(gri), clahe_uygula(gri)],
                  ["Ham", "Eşitleme", "CLAHE"], "histogram_demo.png", goster=True)
