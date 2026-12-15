"""
goruntu_inceleme.py — Aşama 1-2: Görüntüyü okuma ve inceleme
Tek başına çalıştırma:  python -m modules.goruntu_inceleme <goruntu_yolu>
"""
import sys
import cv2
import numpy as np


def goruntu_oku(yol):
    """Görüntüyü renkli (BGR) okur. np.fromfile sayesinde Türkçe karakterli yollarda da çalışır."""
    veri = np.fromfile(str(yol), dtype=np.uint8)
    resim = cv2.imdecode(veri, cv2.IMREAD_COLOR)
    if resim is None:
        raise FileNotFoundError(f"Görüntü okunamadı: {yol}")
    return resim


def boyutlandir(resim, yeni_genislik):
    """
    En-boy oranını koruyarak genişliği değiştirir (yükseklik orana göre hesaplanır).
    Telefon fotoğrafları çok büyük (2419x3225) olduğu için işlemleri hızlandırmak ve
    tüm görüntüleri aynı ölçekte karşılaştırmak amacıyla kullanılır.
    """
    if yeni_genislik is None:
        return resim
    oran = yeni_genislik / resim.shape[1]
    yeni_yukseklik = int(resim.shape[0] * oran)
    return cv2.resize(resim, (yeni_genislik, yeni_yukseklik), interpolation=cv2.INTER_AREA)


def gri_mi(resim):
    """
    Görüntü gri seviyeli mi? Dosya renkli olsa bile üç kanal birbirine çok yakınsa
    (ör. kızılötesi kamera çıktısı) görüntü aslında griyi temsil eder.
    """
    if resim.ndim == 2:
        return True
    b = resim[:, :, 0].astype(int)
    g = resim[:, :, 1].astype(int)
    r = resim[:, :, 2].astype(int)
    fark = (np.abs(b - g).mean() + np.abs(g - r).mean()) / 2
    return bool(fark < 3)


def bilgi_al(resim):
    """Boyut, kanal sayısı ve temel piksel istatistiklerini sözlük olarak döndürür."""
    gri = cv2.cvtColor(resim, cv2.COLOR_BGR2GRAY) if resim.ndim == 3 else resim
    return {
        "genislik": resim.shape[1],
        "yukseklik": resim.shape[0],
        "kanal_sayisi": 1 if resim.ndim == 2 else resim.shape[2],
        "veri_tipi": str(resim.dtype),
        "gri_mi": gri_mi(resim),
        "min": int(gri.min()),
        "max": int(gri.max()),
        "ortalama": round(float(gri.mean()), 2),
        "std_sapma": round(float(gri.std()), 2),
    }


def bilgi_yazdir(ad, bilgi):
    """Bilgi sözlüğünü ekrana düzgün yazdırır."""
    print(f"\n[{ad}] Görüntü bilgisi")
    for anahtar, deger in bilgi.items():
        print(f"   {anahtar:<14}: {deger}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Kullanım: python -m modules.goruntu_inceleme <goruntu_yolu>")
    resim = goruntu_oku(sys.argv[1])
    bilgi_yazdir(sys.argv[1], bilgi_al(resim))
