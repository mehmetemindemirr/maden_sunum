"""
karsilastirma.py — Aşama 8: Karşılaştırma ve ölçümler
Bu modül görüntü işlemez; sadece ölçer ve yan yana gösterir.
"""
import csv
import cv2
import numpy as np
import matplotlib.pyplot as plt


def olc(gri):
    """
    Bir gri görüntü için üç ölçüm:
      ortalama  : parlaklık
      std       : standart sapma = kontrast göstergesi (yüksek = daha kontrastlı)
      keskinlik : Laplace varyansı (yüksek = daha keskin ya da daha gürültülü, düşük = daha bulanık)
    """
    return {
        "ortalama": round(float(gri.mean()), 1),
        "std": round(float(gri.std()), 1),
        "keskinlik": round(float(cv2.Laplacian(gri, cv2.CV_64F).var()), 1),
    }


def tablo_yaz(satirlar, csv_yolu):
    """satirlar: {asama_adi: olc() sözlüğü}. Hem CSV'ye yazar hem ekrana tablo basar."""
    with open(csv_yolu, "w", newline="", encoding="utf-8-sig") as f:
        yazici = csv.writer(f)
        yazici.writerow(["asama", "ortalama", "std", "keskinlik"])
        for asama, m in satirlar.items():
            yazici.writerow([asama, m["ortalama"], m["std"], m["keskinlik"]])
    print(f"\n   {'Aşama':<20}{'ortalama':>10}{'std':>8}{'keskinlik':>12}")
    for asama, m in satirlar.items():
        print(f"   {asama:<20}{m['ortalama']:>10}{m['std']:>8}{m['keskinlik']:>12}")


def panel_olustur(resimler, basliklar, kayit_yolu, sutun=4, baslik=None, goster=False):
    """Görüntüleri ızgara halinde yan yana çizip PNG olarak kaydeder (gri veya renkli kabul eder)."""
    satir = int(np.ceil(len(resimler) / sutun))
    fig, eksenler = plt.subplots(satir, sutun, figsize=(4 * sutun, 4.8 * satir), constrained_layout=True)
    eksenler = np.atleast_1d(eksenler).ravel()
    for ax in eksenler:
        ax.axis("off")
    for ax, resim, b in zip(eksenler, resimler, basliklar):
        if resim.ndim == 2:
            ax.imshow(resim, cmap="gray", vmin=0, vmax=255)
        else:
            ax.imshow(cv2.cvtColor(resim, cv2.COLOR_BGR2RGB))
        ax.set_title(b, fontsize=10)
    if baslik:
        fig.suptitle(baslik, fontsize=13)
    fig.savefig(kayit_yolu, dpi=100)
    if goster:
        plt.show()
    plt.close(fig)
