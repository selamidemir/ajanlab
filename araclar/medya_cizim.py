"""AjanLab görsel dili ve 16:9 kareler."""
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

from araclar.medya import BOYUT

ZEMIN, PANEL, ALTIN = "#0B1018", "#121A26", "#C8A462"
BEYAZ, SOLUK, CIZGI = "#F1F4FA", "#A8B5C9", "#344156"


@lru_cache
def yazitip(boy, kalin=False):
    ad = "DejaVuSans-Bold.ttf" if kalin else "DejaVuSans.ttf"
    return ImageFont.truetype(ad, size=boy)


class Kare:
    def __init__(self, deney, etiket, baslik):
        self.resim = Image.new("RGB", BOYUT, ZEMIN)
        self.ciz = ImageDraw.Draw(self.resim)
        self.kutu((76, 63, 88, 126), ALTIN, 5)
        self.yazi((110, 62), "AJANLAB", 40, ALTIN, True)
        self.yazi((110, 113), deney, 29, SOLUK)
        self.yazi((1842, 78), etiket, 25, ALTIN, True, "ra")
        self.yazi((76, 177), baslik, 62, BEYAZ, True)

    def yazi(self, xy, metin, boy, renk=BEYAZ, kalin=False, konum="la"):
        self.ciz.text(xy, str(metin), fill=renk, font=yazitip(boy, kalin), anchor=konum)

    def kutu(self, alan, renk=PANEL, r=22):
        self.ciz.rounded_rectangle(alan, r, fill=renk)

    def kart(self, x, y, w, baslik, deger):
        self.kutu((x, y, x+w, y+126))
        self.yazi((x+25, y+17), baslik, 22, SOLUK)
        self.yazi((x+25, y+51), deger, 35, BEYAZ, True)


def sayi(n, birim=""):
    if n is None:
        return "Ölçülmedi"
    if isinstance(n, float):
        return f"{n:.2f}".replace(".", ",") + birim
    return f"{n:,}".replace(",", ".") + birim


DURUM = {"hazirlaniyor": "Hazırlanıyor", "kesildi": "Kesildi", "altyapi_hatasi": "Altyapı hatası",
         "basarisiz": "Başarısız", "yapay_tamamlandi": "Yapay doğrulama tamamlandı",
         "yapay_beklenmeyen_sonuc": "Yapay doğrulamada beklenmeyen sonuç",
         "testler_gecti_patch_incelemesi_bekliyor": "Testler geçti · Kod farkı incelemesi bekliyor"}


def calisma_karesi(bilgi, baslik, olaylar, sure, sonuc):
    kip = {"yapay": "YAPAY DOĞRULAMA", "canli": "CANLI ÇALIŞMA"}.get(bilgi["kip"], bilgi["kip"])
    k = Kare(bilgi["deney"], kip, baslik)
    k.kart(76, 293, 475, "Grup", bilgi["grup"])
    k.kart(572, 293, 620, "Yapılandırılan model", bilgi["model"])
    k.kart(1213, 293, 631, "Ajan süresi", sayi(sure, " sn"))
    k.kutu((76, 446, 1844, 947))
    k.yazi((109, 475), "Önemli olaylar", 31, ALTIN, True)
    for i, (zaman, metin) in enumerate(olaylar[-8:]):
        y = 537 + i*48
        k.yazi((109, y), zaman, 23, SOLUK)
        k.yazi((269, y), metin, 27, BEYAZ, i == len(olaylar[-8:])-1)
    if sonuc:
        k.kutu((1115, 522, 1810, 916), ZEMIN, 15)
        k.yazi((1150, 552), "Ölçüm ve doğrulama", 31, ALTIN, True)
        k.yazi((1150, 610), f"Toplam token   {sayi(sonuc['toplam_token'])}", 26)
        k.yazi((1150, 657), f"Araç çağrısı   {sayi(sonuc['arac_sayisi'])}", 26)
        for i, (ad, etiket) in enumerate([("upstream", "Upstream testleri"), ("kabul", "Bağımsız kabul")]):
            test = sonuc["testler"].get(ad, {})
            kod = test.get("cikis_kodu")
            deger = "Zaman aşımı" if test.get("zaman_asimi") else (
                "Çalıştırılmadı" if kod is None else ("Geçti" if kod == 0 else f"Çıkış {kod}"))
            k.yazi((1150, 704 + i*47), f"{etiket}   {deger}", 26)
        durum = DURUM.get(sonuc["durum"])
        if durum:
            k.yazi((1150, 830), durum, 23, SOLUK)
    k.yazi((76, 983), "ÇALIŞMA", 22, ALTIN, True)
    k.yazi((245, 979), bilgi["kimlik"], 28, SOLUK)
    return k.resim
