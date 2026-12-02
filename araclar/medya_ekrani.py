"""Xvfb ekranına güvenli olay özetlerini çizer ve video kaydeder."""
from collections import Counter
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
from queue import Empty, SimpleQueue
import subprocess
import sys
from threading import Thread
from time import monotonic
import tkinter as tk

from araclar.medya import ARACLAR, BOYUT, FPS
from araclar.medya_cizim import calisma_karesi
from araclar.olcum import dosyaya_yaz

OLAYLAR = {
    "baslangic": ("Başlangıç", "Temiz kaynak ve çalışma profili hazır"),
    "ajan_basladi": ("Ajan çalışması", "Ajan süreci başlatıldı"),
    "turn.started": ("Ajan çalışması", "Tur başladı"),
    "command_execution": ("Ajan çalışması", "Kabuk komutu başlatıldı"),
    "komut_bitti": ("Ajan çalışması", "Kabuk komutu tamamlandı"),
    "file_change": ("Ajan çalışması", "Kod değişikliği kaydedildi"),
    "mcp_tool_call": ("Ajan çalışması", "MCP aracı çağrıldı"),
    "collab_tool_call": ("Ajan çalışması", "Ajan aracı çağrıldı"),
    "web_search": ("Ajan çalışması", "Web araması başladı"),
    "dynamic_tool_call": ("Ajan çalışması", "Dinamik araç çağrıldı"),
    "turn.completed": ("Ajan çalışması", "Tur tamamlandı"),
    "turn.failed": ("Ajan çalışması", "Tur başarısız"),
    "ajan_bitti": ("Ajan çalışması", "Ajan süresi kaydedildi"),
    "test_basladi": ("Doğrulama", "Bağımsız değerlendirme başladı"),
    "upstream_bitti": ("Doğrulama", "Upstream test süreci tamamlandı"),
    "kabul_bitti": ("Doğrulama", "Kabul test süreci tamamlandı"),
    "sonuc": ("Çalışma sonucu", "Çalışma sonucu kaydedildi"),
}
KARE_OLAYLARI = {"baslangic", "komut_bitti", "file_change",
                 "test_basladi", "upstream_bitti", "kabul_bitti", "sonuc"}


def medya_ogesi(dosya, kimlik, tur, aciklama, asama, damga=None, sure=None):
    return {"dosya": dosya, "calisma_kimligi": kimlik, "tur": tur, "aciklama": aciklama,
            "asama": asama, "cozunurluk": {"genislik": BOYUT[0], "yukseklik": BOYUT[1]},
            "sure_sn": sure, "olay": damga, "yayin_uygunlugu": "inceleme_bekliyor"}


def akista_oku(kuyruk):
    try:
        for satir in sys.stdin:
            kuyruk.put(json.loads(satir))
    finally:
        kuyruk.put(None)


class Ekran:
    def __init__(self, medya, bilgi):
        self.medya, self.bilgi = medya, bilgi
        self.kuyruk = SimpleQueue()
        self.olaylar, self.dosyalar = [], []
        self.kare_sayilari = Counter()
        self.asama, self.sonuc = "Başlangıç", None
        self.ajan_baslangici, self.ajan_suresi = None, None
        self.kok = tk.Tk()
        self.kok.overrideredirect(True)
        self.kok.geometry(f"{BOYUT[0]}x{BOYUT[1]}+0+0")
        self.etiket = tk.Label(self.kok, bd=0, highlightthickness=0)
        self.etiket.pack()
        self.ciz()
        self.kok.update()
        self.video_baslangici = monotonic()
        self.video_utc = datetime.now(timezone.utc)
        self.video_adi = f"{bilgi['kimlik']}-calisma.mp4"
        self.ffmpeg = subprocess.Popen(
            ["ffmpeg", "-nostats", "-loglevel", "error", "-f", "x11grab", "-draw_mouse", "0",
             "-video_size", f"{BOYUT[0]}x{BOYUT[1]}", "-framerate", str(FPS),
             "-i", os.environ["DISPLAY"], "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "19", "-threads", "2", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
             str(medya / self.video_adi)], stdin=subprocess.PIPE,
        )

    def ciz(self):
        sure = self.ajan_suresi
        if self.ajan_baslangici is not None and self.ajan_suresi is None:
            sure = max(0, monotonic() - self.ajan_baslangici)
        resim = calisma_karesi(self.bilgi, self.asama,
                              [(o["ekran_zamani"], o["aciklama"]) for o in self.olaylar[-8:]],
                              sure, self.sonuc)
        baslik = f"P6\n{BOYUT[0]} {BOYUT[1]}\n255\n".encode("ascii")
        self.tk_resim = tk.PhotoImage(data=baslik + resim.tobytes(), format="PPM")
        self.etiket.configure(image=self.tk_resim)
        return resim

    def ekle(self, veri):
        ad = veri["ad"]
        if ad not in OLAYLAR:
            return
        an = max(0, veri["an"] - self.video_baslangici)
        utc = self.video_utc + timedelta(seconds=an)
        asama, metin = OLAYLAR[ad]
        if ad == "file_change" and veri.get("uygulandi") is False:
            metin = "Kod değişikliği uygulanamadı"
        if ad == "ajan_basladi":
            self.ajan_baslangici = veri["an"]
        if ad in {"ajan_bitti", "upstream_bitti", "kabul_bitti", "sonuc"}:
            self.sonuc = veri.get("sonuc")
            self.ajan_suresi = self.sonuc.get("sure_sn") if self.sonuc else None
            if ad == "ajan_bitti":
                self.ajan_baslangici = None
        for anahtar, etiket in (("cikis_kodu", "çıkış"), ("dosya_sayisi", "dosya")):
            if type(veri.get(anahtar)) is int:
                metin += f" · {etiket} {veri[anahtar]}"
        damga = {"olay": ad, "asama": asama, "aciklama": metin,
                 "utc": utc.isoformat(timespec="milliseconds"),
                 "video_sn": round(an, 3), "ekran_zamani": f"+{an:07.2f} sn"}
        self.asama = asama
        self.olaylar.append(damga)
        limit = 8 if ad in ARACLAR or ad == "komut_bitti" else 1
        if ad in KARE_OLAYLARI and self.kare_sayilari[ad] < limit:
            self.kare_sayilari[ad] += 1
            dosya = f"{self.bilgi['kimlik']}-{ad}-{self.kare_sayilari[ad]:02d}.png"
            self.ciz().save(self.medya / dosya, compress_level=3)
            self.dosyalar.append(medya_ogesi(dosya, self.bilgi["kimlik"], "png", metin, asama, damga))

    def izle(self, son_cizim=0):
        try:
            for _ in range(24):
                olay = self.kuyruk.get_nowait()
                if olay is None:
                    self.ciz()
                    self.kok.after(850, self.kok.quit)
                    return
                self.ekle(olay)
                son_cizim = 0
        except Empty:
            pass
        if monotonic() - son_cizim >= 0.5:
            self.ciz()
            son_cizim = monotonic()
        self.kok.after(60, self.izle, son_cizim)

    def calistir(self):
        try:
            self.kok.after(350, self.hazir)
            self.kok.mainloop()
        finally:
            if self.ffmpeg.poll() is None:
                try:
                    self.ffmpeg.communicate(b"q\n", timeout=15)
                except subprocess.TimeoutExpired:
                    self.ffmpeg.kill()
                    self.ffmpeg.wait()
            self.kok.destroy()
        if self.ffmpeg.returncode != 0:
            raise RuntimeError("H.264 video yazılamadı.")
        yol = self.medya / self.video_adi
        sure = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                     "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", yol], timeout=10))
        self.dosyalar.insert(0, medya_ogesi(
            self.video_adi, self.bilgi["kimlik"], "mp4", "Başlangıçtan çalışma sonucuna kesintisiz ekran",
            "Tüm çalışma", sure=sure))
        dosyaya_yaz(self.medya / "envanter.json", {
            "sema_surumu": 1, **self.bilgi, "video_baslangici_utc": self.video_utc.isoformat(),
            "olaylar": self.olaylar, "dosyalar": self.dosyalar, "sonuc": self.sonuc,
        })

    def hazir(self):
        if self.ffmpeg.poll() is not None:
            self.kok.quit()
            return
        Thread(target=akista_oku, args=(self.kuyruk,), daemon=True).start()
        print("HAZIR", flush=True)
        self.izle()


if __name__ == "__main__":
    dizin, *degerler = sys.argv[1:]
    bilgi = dict(zip(("deney", "kimlik", "grup", "model", "kip"), degerler, strict=True))
    Ekran(Path(dizin), bilgi).calistir()
