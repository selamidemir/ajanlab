"""Yerel çalışma paketlerinden tablo, grafik ve bunların kaynak verisini üretir."""
import argparse
import json
from pathlib import Path
from statistics import median

from araclar.medya_cizim import ALTIN, CIZGI, SOLUK, Kare, sayi
from araclar.medya_ekrani import medya_ogesi
from araclar.olcum import dosyaya_yaz


def kaynaklari_oku(yollar):
    kayitlar = [json.loads(p.read_text()) for p in yollar]
    if any(k["sema_surumu"] != 1 or k.get("sonuc") is None for k in kayitlar):
        raise ValueError("Tamamlanmamış veya desteklenmeyen medya envanteri.")
    kosullar = {(k["deney"], k["model"], k["kip"]) for k in kayitlar}
    if len(kosullar) != 1 or len({k["kimlik"] for k in kayitlar}) != len(kayitlar):
        raise ValueError("Deney, model ve kip aynı, çalışma kimlikleri farklı olmalı.")
    deney, model, kip = kosullar.pop()
    satirlar = [{"kimlik": k["kimlik"], "grup": k["grup"], **k["sonuc"]} for k in kayitlar]
    gruplar = list(dict.fromkeys(s["grup"] for s in satirlar))
    if len(gruplar) < 2:
        raise ValueError("Karşılaştırma için en az iki grup gerekli.")
    return deney, model, kip, satirlar, gruplar


def tablo(deney, etiket, satirlar, boyut_notu):
    k = Kare(deney, etiket, "Karşılaştırma tablosu")
    k.yazi((76, 266), boyut_notu, 26, SOLUK)
    k.kutu((76, 339, 1844, 966))
    sutun = (112, 433, 713, 966, 1209, 1496)
    baslik = ("Grup", "Çalışma kimliği", "Ajan süresi", "Toplam token", "Upstream", "Bağımsız kabul")
    for x, ad in zip(sutun, baslik):
        k.yazi((x, 382), ad, 24, ALTIN, True)
    for i, s in enumerate(satirlar):
        y = 460 + i*76
        k.ciz.line((112, y-13, 1808, y-13), fill=CIZGI, width=2)
        kodlar = [s["testler"].get(ad, {}).get("cikis_kodu") for ad in ("upstream", "kabul")]
        deg = [s["grup"], s["kimlik"].rsplit("-", 1)[-1], sayi(s["sure_sn"], " sn"),
               sayi(s["toplam_token"]), *("—" if kod is None else "Geçti" if kod == 0 else f"Çıkış {kod}" for kod in kodlar)]
        for x, d in zip(sutun, deg):
            k.yazi((x, y+8), d, 27)
    k.yazi((76, 999), "Tam çalışma kimlikleri ve test ayrıntıları · kaynak-veri.json", 25, SOLUK)
    return k.resim


def grafik(deney, etiket, satirlar, gruplar, boyut_notu):
    k = Kare(deney, etiket, "Token ve süre")
    k.yazi((76, 266), boyut_notu, 26, SOLUK)
    for x, alan, baslik, birim in ((76, "toplam_token", "Toplam token · ortanca", ""),
                                 (981, "sure_sn", "Ajan süresi · ortanca", " sn")):
        ozet = {}
        for grup in gruplar:
            degerler = [s[alan] for s in satirlar if s["grup"] == grup and s[alan] is not None]
            ozet[grup] = (median(degerler) if degerler else None, len(degerler))
        olcek = max((deger for deger, _ in ozet.values() if deger is not None), default=0) or 1
        k.kutu((x, 339, x+863, 968))
        k.yazi((x+35, 373), baslik, 33, ALTIN, True)
        for i, (grup, (deger, adet)) in enumerate(ozet.items()):
            y = 449+i*81
            k.yazi((x+35, y), f"{grup}  ·  n={adet}", 25, SOLUK)
            k.yazi((x+824, y), sayi(deger, birim), 25, konum="ra")
            k.kutu((x+35, y+41, x+824, y+52), CIZGI, 6)
            if deger and deger > 0:
                k.kutu((x+35, y+37, x+35+round(789*deger/olcek), y+56), ALTIN, 8)
    k.yazi((76, 999), "Her panel sıfırdan başlar. n, ölçümü bulunan çalışma sayısıdır.", 25, SOLUK)
    return k.resim


def uret(hedef, yollar):
    deney, model, kip, satirlar, gruplar = kaynaklari_oku(yollar)
    if len(gruplar) > 6:
        raise ValueError("Bir karşılaştırma grafiği en fazla altı grup alır.")
    hedef.mkdir(mode=0o700, parents=True, exist_ok=False)
    kimlikler = [s["kimlik"] for s in satirlar]
    etiket = "YAPAY VERİ" if kip == "yapay" else "CANLI ÇALIŞMALAR"
    notu = f"{model}  ·  {len(satirlar)} çalışma  ·  {len(gruplar)} grup"
    dosyalar = []
    for bas in range(0, len(satirlar), 6):
        ad = f"karsilastirma-tablosu-{bas//6+1:02d}.png"
        tablo(deney, etiket, satirlar[bas:bas+6], notu).save(hedef / ad)
        dosyalar.append(medya_ogesi(ad, None, "png", "Çalışma ölçümleri tablosu", "Karşılaştırma"))
    grafik(deney, etiket, satirlar, gruplar, notu).save(hedef / "karsilastirma-grafigi.png")
    dosyalar.append(medya_ogesi("karsilastirma-grafigi.png", None, "png",
                              "Grup başına toplam token ve ajan süresi", "Karşılaştırma"))
    dosya = medya_ogesi("kaynak-veri.json", None, "json", "Tablo ve grafiklerin kaynak verisi", "Karşılaştırma")
    dosya["cozunurluk"] = None
    dosyalar.append(dosya)
    for d in dosyalar:
        d["calisma_kimlikleri"] = kimlikler
    dosyaya_yaz(hedef / "kaynak-veri.json", {
        "sema_surumu": 1, "deney": deney, "model": model, "kip": kip,
        "grafik_istatistigi": "grup başına ortanca ve ölçümü bulunan çalışma sayısı",
        "calismalar": satirlar,
    })
    dosyaya_yaz(hedef / "envanter.json", {
        "sema_surumu": 1, "deney": deney, "model": model, "kip": kip,
        "calisma_kimlikleri": kimlikler, "olaylar": [], "dosyalar": dosyalar,
    })


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cikti", type=Path)
    p.add_argument("envanter", type=Path, nargs="+")
    a = p.parse_args()
    try:
        uret(a.cikti, a.envanter)
    except (KeyError, OSError, ValueError) as hata:
        p.error(str(hata))


if __name__ == "__main__":
    main()
