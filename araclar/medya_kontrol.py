"""Medya envanterindeki zamanları ve gerçek dosya biçimlerini doğrular."""
from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image

from araclar.medya import BOYUT


def kontrol(envanter):
    veri = json.loads(envanter.read_text())
    if veri["sema_surumu"] != 1:
        raise ValueError("Desteklenmeyen envanter sürümü.")
    zamanlar = [o["video_sn"] for o in veri["olaylar"]]
    utc = [datetime.fromisoformat(o["utc"]) for o in veri["olaylar"]]
    if zamanlar != sorted(zamanlar) or utc != sorted(utc):
        raise ValueError("Olay zamanları sıralı değil.")
    kimlikler = set(veri.get("calisma_kimlikleri") or [veri["kimlik"]])
    beklenen = {envanter.name}
    videolar = 0
    for oge in veri["dosyalar"]:
        ad = oge["dosya"]
        if ad in beklenen or Path(ad).name != ad or not ad or oge["yayin_uygunlugu"] != "inceleme_bekliyor":
            raise ValueError(f"Tekrarlı, kapsam dışı veya yayın durumu beklenmeyen dosya {ad}.")
        beklenen.add(ad)
        if set(oge.get("calisma_kimlikleri") or [oge["calisma_kimligi"]]) != kimlikler:
            raise ValueError(f"Çalışma kimliği uyuşmuyor {ad}.")
        if oge["olay"] is not None and oge["olay"] not in veri["olaylar"]:
            raise ValueError(f"Kareye ait olay bulunamadı {ad}.")
        yol = envanter.parent / ad
        if yol.is_symlink() or not yol.is_file():
            raise ValueError(f"Dosya bulunamadı {ad}.")
        cozunurluk = oge["cozunurluk"]
        tur = oge["tur"]
        if tur in {"png", "mp4"} and (cozunurluk["genislik"], cozunurluk["yukseklik"]) != BOYUT:
            raise ValueError(f"Envanter çözünürlüğü uyuşmuyor {ad}.")
        if tur == "png":
            with Image.open(yol) as resim:
                if resim.format != "PNG" or resim.size != BOYUT:
                    raise ValueError(f"PNG biçimi veya çözünürlüğü uyuşmuyor {ad}.")
                resim.verify()
        elif tur == "mp4":
            videolar += 1
            probe = json.loads(subprocess.check_output(
                ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                 "stream=codec_name,width,height:format=duration", "-of", "json", yol], timeout=15))
            akim, sure = probe["streams"][0], float(probe["format"]["duration"])
            if akim["codec_name"] != "h264" or (akim["width"], akim["height"]) != BOYUT:
                raise ValueError(f"Video biçimi veya çözünürlüğü uyuşmuyor {ad}.")
            if abs(sure - oge["sure_sn"]) > 0.001 or any(not 0 <= sn <= sure for sn in zamanlar):
                raise ValueError(f"Video süre veya zaman damgaları uyuşmuyor {ad}.")
        elif tur == "json":
            if set(s["kimlik"] for s in json.loads(yol.read_text())["calismalar"]) != kimlikler:
                raise ValueError("Grafik verilerindeki kimlikler uyuşmuyor.")
        else:
            raise ValueError(f"Medya türü desteklenmiyor {tur}.")
    if "kimlik" in veri and videolar != 1:
        raise ValueError("Çalışma paketinde bir video olmalı.")
    if {p.name for p in envanter.parent.iterdir()} != beklenen:
        raise ValueError("Paket dizini envanterle uyuşmuyor.")
    return len(beklenen)-1


if __name__ == "__main__":
    for ad in sys.argv[1:]:
        yol = Path(ad)
        print(f"{yol} · {kontrol(yol)} dosya doğrulandı")
