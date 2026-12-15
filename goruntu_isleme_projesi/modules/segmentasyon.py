"""
segmentasyon.py — Aşama 7: Segmentasyon
Bu modülde: Otsu eşikleme, HSV renk tabanlı segmentasyon, bağlı bileşen analizi ve watershed bulunur.
Tek başına çalıştırma:  python -m modules.segmentasyon <goruntu_yolu>
"""
import sys
import cv2
import numpy as np


def otsu_esikle(gri):
    """
    Otsu eşikleme: histograma bakıp görüntüyü iki sınıfa (parlak / koyu) en iyi ayıran eşiği kendisi bulur.
    Döndürür: (eşik değeri, ikili görüntü)
    """
    esik, ikili = cv2.threshold(gri, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return esik, ikili


def renk_maskesi(bgr, araliklar):
    """
    Renk tabanlı segmentasyon. Görüntü HSV'ye çevrilir (H: renk tonu, S: doygunluk, V: parlaklık)
    ve verilen aralıklardaki pikseller beyaz (255) yapılır.
    araliklar: [(alt_hsv, ust_hsv), ...]  -> birden fazla aralık varsa maskeler birleştirilir
    (kırmızı renk HSV'de hem 0 civarında hem 179 civarında olduğu için iki aralık gerekir).
    """
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    maske = np.zeros(hsv.shape[:2], dtype=np.uint8)
    for alt, ust in araliklar:
        maske = cv2.bitwise_or(maske, cv2.inRange(hsv, np.array(alt), np.array(ust)))
    return maske


def bagli_bilesenler(maske, min_oran, max_oran, min_doluluk=0.0, max_en_boy=100):
    """
    Maskedeki beyaz bölgeleri tek tek nesne olarak etiketler ve şunları eler:
      - alanı görüntü alanının min_oran'ından küçük olanlar (gürültü)
      - alanı max_oran'ından büyük olanlar (ör. koca makine)
      - doluluğu min_doluluk'tan küçük olanlar. Doluluk = nesne alanı / çevreleyen kutunun alanı.
        Baret gibi derli toplu nesnelerde yüksektir; çamur, kum gibi dağınık/parçalı lekelerde düşüktür.
      - kutunun en/boy oranı (uzun kenar / kısa kenar) max_en_boy'dan büyük olanlar.
        Baret yaklaşık karedir; makinenin uzun, ince sarı direkleri bu filtreye takılır.
    Döndürür: (temiz_maske, nesne_listesi). Her nesne: alan, x, y, genislik, yukseklik.
    """
    toplam = maske.shape[0] * maske.shape[1]
    sayi, etiketler, istatistik, _ = cv2.connectedComponentsWithStats(maske, connectivity=8)
    temiz = np.zeros_like(maske)
    nesneler = []
    for i in range(1, sayi):                      # 0. etiket arka plandır
        x, y, w, h, alan = istatistik[i]
        doluluk = alan / (w * h)
        en_boy = max(w, h) / min(w, h)
        if min_oran * toplam <= alan <= max_oran * toplam and doluluk >= min_doluluk and en_boy <= max_en_boy:
            temiz[etiketler == i] = 255
            nesneler.append({"alan": int(alan), "x": int(x), "y": int(y), "genislik": int(w), "yukseklik": int(h)})
    return temiz, nesneler


def watershed_uygula(bgr, maske, oran=0.45):
    """
    Watershed: birbirine değen nesneleri ayırmak için kullanılır.
      1) Mesafe haritası: her beyaz pikselin en yakın siyah piksele uzaklığı (nesnenin ortası = yüksek değer)
      2) Mesafenin yüksek olduğu bölgeler "kesin nesne" işaretleri (marker) olur
      3) İşaretlerden başlayıp "su yükseltilir"; sular birleştiği yere sınır çizilir.
    Döndürür: etiket matrisi (-1: sınır, 1: arka plan, 2 ve üstü: nesneler)
    """
    mesafe = cv2.distanceTransform(maske, cv2.DIST_L2, 5)
    if mesafe.max() == 0:
        return np.ones(maske.shape, dtype=np.int32)
    _, kesin_nesne = cv2.threshold(mesafe, oran * mesafe.max(), 255, cv2.THRESH_BINARY)
    kesin_nesne = kesin_nesne.astype(np.uint8)
    kesin_arka = cv2.dilate(maske, np.ones((3, 3), np.uint8), iterations=3)
    belirsiz = cv2.subtract(kesin_arka, kesin_nesne)

    _, isaretler = cv2.connectedComponents(kesin_nesne)
    isaretler = isaretler + 1            # arka plan 1 olsun
    isaretler[belirsiz == 255] = 0       # 0 = henüz bilinmeyen, watershed burayı dolduracak
    return cv2.watershed(bgr.copy(), isaretler)


def kutu_ciz(resim, nesneler, yazi, renk):
    """Her nesnenin etrafına kutu çizip üstüne yazı (ör. 'baret') yazar."""
    cikti = resim.copy()
    for n in nesneler:
        sol_ust = (n["x"], n["y"])
        sag_alt = (n["x"] + n["genislik"], n["y"] + n["yukseklik"])
        cv2.rectangle(cikti, sol_ust, sag_alt, renk, 2)
        cv2.putText(cikti, yazi, (n["x"], max(n["y"] - 5, 12)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, renk, 2)
    return cikti


def watershed_ciz(resim, etiket):
    """Watershed sonucunu çizer: her bölge farklı renk, sınırlar kırmızı."""
    renkli = resim.copy()
    rastgele = np.random.RandomState(1)
    for e in np.unique(etiket):
        if e >= 2:
            renkli[etiket == e] = rastgele.randint(60, 255, 3)
    cikti = cv2.addWeighted(resim, 0.5, renkli, 0.5, 0)
    cikti[etiket == -1] = (0, 0, 255)
    return cikti


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Kullanım: python -m modules.segmentasyon <goruntu_yolu>")
    resim = cv2.imread(sys.argv[1])
    sari = [((20, 100, 110), (35, 255, 255))]
    maske, nesneler = bagli_bilesenler(renk_maskesi(resim, sari), 0.0005, 0.05)
    print(f"Sarı nesne sayısı: {len(nesneler)}")
    cv2.imshow("sonuc", kutu_ciz(resim, nesneler, "sari", (0, 255, 0)))
    cv2.waitKey(0)
