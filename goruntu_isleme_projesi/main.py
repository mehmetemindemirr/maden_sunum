"""
main.py — Dönem projesi ana akışı
=================================
Modülleri hocanın aşamalarına göre sırayla çağırır. Modüller birbirini bilmez;
aralarındaki veri akışı sadece bu dosyada kurulur.

Kullanım:
    python main.py                      # data/giris içindeki tüm görüntüler
    python main.py --giris foto.jpg     # tek görüntü
    python main.py --goster             # panelleri ekranda da aç
"""
import argparse
import csv
from pathlib import Path

import cv2
import numpy as np

import config as cfg
from modules import goruntu_inceleme as inc
from modules import on_isleme as onis
from modules import histogram as hist
from modules import filtreleme as filt
from modules import kenar_morfoloji as km
from modules import segmentasyon as seg
from modules import karsilastirma as kars


def renkli_iyilestir(bgr):
    """
    Renkli görüntüyü iyileştirir: BGR -> HSV, sadece parlaklık kanalına (V) gamma + CLAHE uygular,
    renk tonu (H) ve doygunluğa (S) dokunmaz. Böylece renkler bozulmadan karanlık bölgeler açılır.
    """
    h, s, v = cv2.split(cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV))
    v = onis.gamma_uygula(v, onis.otomatik_gamma(v, cfg.HEDEF_ORTALAMA))
    v = hist.clahe_uygula(v, cfg.CLAHE_CLIP, cfg.CLAHE_IZGARA)
    return cv2.cvtColor(cv2.merge([h, s, v]), cv2.COLOR_HSV2BGR)


def goruntu_isle(yol, cikti_kok, goster=False):
    ad = Path(yol).stem
    klasor = cikti_kok / ad
    klasor.mkdir(parents=True, exist_ok=True)
    print("\n" + "=" * 70 + f"\n GÖRÜNTÜ: {Path(yol).name}\n" + "=" * 70)

    # ---------- Aşama 1-2: Okuma ve inceleme ----------
    bgr = inc.boyutlandir(inc.goruntu_oku(yol), cfg.GENISLIK)
    inc.bilgi_yazdir(ad, inc.bilgi_al(bgr))
    renkli = not inc.gri_mi(bgr)

    # ---------- Aşama 3: Ön işleme (gri görüntü) ----------
    gri = onis.griye_cevir(bgr)
    gamma = onis.otomatik_gamma(gri, cfg.HEDEF_ORTALAMA)
    gri_gamma = onis.gamma_uygula(gri, gamma)
    gri_log = onis.log_uygula(gri)
    print(f"\n[3] Otomatik gamma = {gamma:.2f}  (ortalama parlaklık {gri.mean():.0f} -> {gri_gamma.mean():.0f})")

    # ---------- Aşama 4: Histogram ----------
    gri_esit = hist.histogram_esitle(gri)
    gri_clahe = hist.clahe_uygula(gri, cfg.CLAHE_CLIP, cfg.CLAHE_IZGARA)
    gri_iyi = hist.clahe_uygula(gri_gamma, cfg.CLAHE_CLIP, cfg.CLAHE_IZGARA)   # seçilen: gamma + CLAHE
    hist.histogram_ciz([gri, gri_gamma, gri_esit, gri_iyi],
                       ["Ham gri", "Gamma", "Histogram eşitleme", "Gamma + CLAHE"],
                       klasor / "04_histogramlar.png", goster)

    # ---------- Aşama 5: Filtreleme ----------
    k = cfg.FILTRE_BOYUTU
    gri_ortalama = filt.ortalama_filtre(gri_iyi, k)
    gri_gauss = filt.gauss_filtre(gri_iyi, k, cfg.GAUSS_SIGMA)
    gri_medyan = filt.medyan_filtre(gri_iyi, k)
    gri_keskin = filt.keskinlestir(gri_iyi, k, cfg.GAUSS_SIGMA, cfg.KESKINLIK_MIKTARI)
    secilen = {"ortalama": gri_ortalama, "gauss": gri_gauss, "medyan": gri_medyan}[cfg.SEGMENTASYON_FILTRESI]

    # ---------- Aşama 6: Kenar tespiti ----------
    sobel = km.sobel_kenar(secilen)
    canny = km.canny_kenar(secilen, cfg.CANNY_ALT, cfg.CANNY_UST)

    # ---------- Aşama 7: Segmentasyon ----------
    # (a) Karşılaştırma için: gri görüntüde Otsu eşikleme
    esik, otsu = seg.otsu_esikle(secilen)
    otsu_temiz = km.kapama(km.acma(otsu, cfg.MORFOLOJI_BOYUTU), cfg.MORFOLOJI_BOYUTU)
    _, otsu_nesneler = seg.bagli_bilesenler(otsu_temiz, cfg.BARET_MIN_ORAN, 1.0)
    print(f"[7] Otsu eşiği = {esik:.0f}  ->  {len(otsu_nesneler)} nesne bulundu (karşılaştırma)")

    # (b) Asıl yöntem: HSV renk tabanlı segmentasyon (renkli görüntüde)
    if renkli:
        iyi_renkli = renkli_iyilestir(bgr)
        # Aynı filtre renkli görüntüye de uygulanır (maske gürültüsünü azaltmak için)
        if cfg.SEGMENTASYON_FILTRESI == "gauss":
            iyi_renkli = filt.gauss_filtre(iyi_renkli, k, cfg.GAUSS_SIGMA)
        elif cfg.SEGMENTASYON_FILTRESI == "ortalama":
            iyi_renkli = filt.ortalama_filtre(iyi_renkli, k)
        else:
            iyi_renkli = filt.medyan_filtre(iyi_renkli, k)

        baret_orijinal = seg.renk_maskesi(bgr, cfg.BARET_RENKLERI)          # iyileştirmesiz
        baret_ham = seg.renk_maskesi(iyi_renkli, cfg.BARET_RENKLERI)         # iyileştirilmiş görüntüden
        yelek_ham = seg.renk_maskesi(iyi_renkli, cfg.YELEK_RENKLERI)

        # Morfoloji: erozyon ve genişleme sadece gösterim için, asıl temizlik opening + closing
        yelek_eros = km.erozyon(yelek_ham, cfg.MORFOLOJI_BOYUTU)
        yelek_genis = km.genisleme(yelek_ham, cfg.MORFOLOJI_BOYUTU)
        baret_temiz = km.kapama(km.acma(baret_ham, 3), cfg.MORFOLOJI_BOYUTU)
        yelek_temiz = km.kapama(km.acma(yelek_ham, cfg.MORFOLOJI_BOYUTU), cfg.MORFOLOJI_BOYUTU)

        baret_maske, baretler = seg.bagli_bilesenler(baret_temiz, cfg.BARET_MIN_ORAN, cfg.BARET_MAX_ORAN, cfg.MIN_DOLULUK, cfg.MAX_EN_BOY)
        yelek_maske, yelekler = seg.bagli_bilesenler(yelek_temiz, cfg.YELEK_MIN_ORAN, cfg.YELEK_MAX_ORAN, cfg.MIN_DOLULUK, cfg.MAX_EN_BOY)
        birlesik = cv2.bitwise_or(baret_maske, yelek_maske)
        etiket = seg.watershed_uygula(iyi_renkli, birlesik, cfg.WATERSHED_ORAN)
        bolge_sayisi = len(set(etiket.ravel().tolist()) - {-1, 1})

        sonuc = seg.kutu_ciz(bgr, baretler, "baret", (0, 255, 255))
        sonuc = seg.kutu_ciz(sonuc, yelekler, "yelek", (0, 0, 255))
        oran_once = (baret_orijinal > 0).mean() * 100
        oran_sonra = (baret_ham > 0).mean() * 100
        print(f"    Sarı (baret) piksel oranı: iyileştirmeden önce %{oran_once:.2f}  ->  sonra %{oran_sonra:.2f}")
        print(f"    Temizlendikten sonra: {len(baretler)} baret adayı, {len(yelekler)} yelek adayı, watershed {bolge_sayisi} bölge")
    else:
        print("    Görüntü gri seviyeli: renk tabanlı segmentasyon atlandı.")
        baretler, yelekler, oran_once, oran_sonra = [], [], 0, 0

    # ---------- Aşama 8: Karşılaştırma ----------
    asamalar = {"1-ham gri": gri, "2-gamma": gri_gamma, "3-log": gri_log, "4-hist.esitleme": gri_esit,
                "5-CLAHE": gri_clahe, "6-gamma+CLAHE": gri_iyi, "7-ortalama": gri_ortalama,
                "8-gauss": gri_gauss, "9-medyan": gri_medyan, "10-keskin": gri_keskin}
    kars.tablo_yaz({a: kars.olc(g) for a, g in asamalar.items()}, klasor / "08_olcumler.csv")

    kars.panel_olustur([gri, gri_gamma, gri_log, gri_esit, gri_clahe, gri_iyi],
                       ["Ham gri", f"Gamma ({gamma:.2f})", "Log", "Histogram eşitleme", "CLAHE", "Gamma + CLAHE"],
                       klasor / "03_04_onisleme_histogram.png", 3, "Ön işleme ve histogram", goster)
    kars.panel_olustur([gri_iyi, gri_ortalama, gri_gauss, gri_medyan, gri_keskin],
                       ["İyileştirilmiş (girdi)", "Ortalama", "Gauss", "Medyan", "Keskinleştirme"],
                       klasor / "05_filtreleme.png", 3, "Filtreleme", goster)

    if renkli:
        kars.panel_olustur(
            [sobel, canny, yelek_ham, yelek_eros, yelek_genis, yelek_temiz],
            ["Sobel", "Canny", "Yelek maskesi (ham)", "Erozyon", "Genişleme", "Açma + Kapama"],
            klasor / "06_kenar_morfoloji.png", 3, "Kenar tespiti ve morfolojik işlemler", goster)
        kars.panel_olustur(
            [otsu_temiz, baret_orijinal, baret_ham, baret_maske, yelek_maske, seg.watershed_ciz(iyi_renkli, etiket)],
            [f"Otsu (karşılaştırma, {len(otsu_nesneler)} nesne)", "Baret maskesi: iyileştirmesiz",
             "Baret maskesi: iyileştirilmiş", f"Baret (temiz, {len(baretler)})", f"Yelek (temiz, {len(yelekler)})",
             f"Watershed ({bolge_sayisi} bölge)"],
            klasor / "07_segmentasyon.png", 3, "Segmentasyon", goster)
        kars.panel_olustur(
            [bgr, gri, gri_iyi, secilen, canny, birlesik, sonuc],
            ["Orijinal", "Gri", "İyileştirilmiş", f"Filtreli ({cfg.SEGMENTASYON_FILTRESI})", "Canny kenar",
             "KKD maskesi", "Sonuç"],
            klasor / "00_ozet_karsilastirma.png", 4, f"{ad}: orijinal ve işlenmiş görüntüler", goster)
        cv2.imwrite(str(klasor / "07_sonuc.png"), sonuc)

    return {"goruntu": ad,
            "ortalama_once": round(float(gri.mean()), 1), "ortalama_sonra": round(float(gri_iyi.mean()), 1),
            "std_once": round(float(gri.std()), 1), "std_sonra": round(float(gri_iyi.std()), 1),
            "sari_oran_iyilestirmesiz_%": round(oran_once, 2), "sari_oran_iyilestirilmis_%": round(oran_sonra, 2),
            "otsu_nesne": len(otsu_nesneler), "baret_sayisi": len(baretler), "yelek_sayisi": len(yelekler)}


def main():
    ap = argparse.ArgumentParser(description="Görüntü İşleme Dönem Projesi")
    ap.add_argument("--giris", default=str(cfg.GIRIS_KLASORU), help="Görüntü dosyası veya klasör")
    ap.add_argument("--cikti", default=str(cfg.CIKTI_KLASORU), help="Çıktı klasörü")
    ap.add_argument("--goster", action="store_true", help="Panelleri ekranda da göster")
    a = ap.parse_args()

    giris = Path(a.giris)
    if not giris.exists():
        raise SystemExit(f"'{giris}' bulunamadı. Görüntülerini data/giris/ klasörüne koy.")
    yollar = [giris] if giris.is_file() else sorted(p for p in giris.iterdir() if p.suffix.lower() in cfg.UZANTILAR)
    if not yollar:
        raise SystemExit(f"'{giris}' içinde görüntü yok.")

    cikti = Path(a.cikti)
    ozetler = [goruntu_isle(y, cikti, a.goster) for y in yollar]
    with open(cikti / "ozet.csv", "w", newline="", encoding="utf-8-sig") as f:
        yazici = csv.DictWriter(f, fieldnames=list(ozetler[0].keys()))
        yazici.writeheader()
        yazici.writerows(ozetler)
    print(f"\nBitti. {len(ozetler)} görüntü işlendi. Sonuçlar: {cikti}")


if __name__ == "__main__":
    main()
