"""JSONL kayıt, terminal özeti ve ölçüm. Yalnızca Python standart kütüphanesi."""
from collections import Counter
import json
import os
from pathlib import Path
import signal
import subprocess
from threading import Event, Timer
from time import monotonic

ARACLAR = {"command_execution", "file_change", "mcp_tool_call",
           "collab_tool_call", "web_search", "dynamic_tool_call"}


class Olcum:
    def __init__(self):
        self.ogeler = {}
        self.turn = []
        self.bozuk = 0
        self.ekran_olayi = None

    def ekle(self, satir):
        self.ekran_olayi = None
        try:
            olay = json.loads(satir)
        except (ValueError, UnicodeError):
            self.bozuk += 1
            return None
        if not isinstance(olay, dict):
            self.bozuk += 1
            return None
        tur = olay.get("type")
        if tur in ("turn.completed", "turn.failed"):
            self.turn.append(olay)
            self.ekran_olayi = (tur, {})
            return tur
        if tur not in ("item.started", "item.completed", "item.updated"):
            if tur == "turn.started":
                self.ekran_olayi = (tur, {})
                return tur
            return None
        oge = olay.get("item")
        if not isinstance(oge, dict):
            return None
        kimlik, ad = oge.get("id"), oge.get("type")
        if not isinstance(kimlik, str) or not isinstance(ad, str) or ad not in ARACLAR:
            return None
        yeni = kimlik not in self.ogeler
        self.ogeler[kimlik] = ad
        if ad == "command_execution" and tur == "item.completed":
            kod = oge.get("exit_code")
            self.ekran_olayi = ("komut_bitti", {"cikis_kodu": kod if type(kod) is int else None})
        elif ad == "file_change" and tur == "item.completed":
            degisiklik = oge.get("changes")
            self.ekran_olayi = (ad, {"dosya_sayisi": len(degisiklik) if isinstance(degisiklik, list) else None,
                                     "uygulandi": oge.get("status") != "failed"})
        elif yeni and ad != "file_change":
            self.ekran_olayi = (ad, {})
        return ad if yeni else None

    def sonuc(self, kod, sure, zaman_asimi=False, kesildi=False):
        bitis = self.turn[0] if len(self.turn) == 1 else {}
        durum = bitis.get("type")
        kullanim = bitis.get("usage") if durum == "turn.completed" else None
        kullanim = kullanim if isinstance(kullanim, dict) else {}
        tokenlar = {}
        for ad in ("input_tokens", "cached_input_tokens", "output_tokens",
                   "reasoning_output_tokens", "cache_write_input_tokens"):
            deger = kullanim.get(ad)
            tokenlar[ad] = deger if type(deger) is int and deger >= 0 else None
        girdi, cikti = tokenlar["input_tokens"], tokenlar["output_tokens"]
        toplam = None if girdi is None or cikti is None else (girdi + cikti or None)
        if girdi == cikti == 0:
            tokenlar = dict.fromkeys(tokenlar)
        if zaman_asimi:
            gorev = "zaman_asimi"
        elif kesildi:
            gorev = "kesildi"
        elif durum == "turn.failed" or kod != 0:
            gorev = "basarisiz"
        elif durum != "turn.completed" or self.bozuk:
            gorev = "eksik_kayit"
        else:
            gorev = "tur_tamamlandi"
        return {"sure_sn": round(sure, 3), "cikis_kodu": kod, "ajan_durumu": gorev,
                "son_olay": durum, "son_olay_sayisi": len(self.turn),
                "bozuk_satir": self.bozuk, "tokenlar": tokenlar, "toplam_token": toplam,
                "arac_cagrilari": dict(Counter(self.ogeler.values()))}


def akisi_kaydet(komut, istem, konum, env, ham, sure, goster, medya=None):
    once = monotonic()
    zaman_asimi = Event()
    kesildi = False
    olcum = Olcum()
    with (ham / "codex.jsonl").open("xb") as stdout, (ham / "codex.stderr").open("xb") as stderr:
        with subprocess.Popen(komut, cwd=konum, env=env, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=stderr, start_new_session=True) as surec:
            def durdur():
                try:
                    os.killpg(surec.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass

            def sure_doldu():
                zaman_asimi.set()
                durdur()

            alarm = Timer(sure, sure_doldu)
            alarm.start()
            try:
                try:
                    with surec.stdin:
                        surec.stdin.write(istem)
                except BrokenPipeError:
                    pass
                for satir in surec.stdout:
                    stdout.write(satir)
                    stdout.flush()
                    olay = olcum.ekle(satir)
                    if olay:
                        goster(olay)
                    if medya and olcum.ekran_olayi:
                        ad, degerler = olcum.ekran_olayi
                        medya(ad, **degerler)
                kod = surec.wait()
            except KeyboardInterrupt:
                kesildi = True
                durdur()
                kod = surec.wait()
            finally:
                alarm.cancel()
                alarm.join()
    return olcum.sonuc(kod, monotonic() - once, zaman_asimi.is_set(), kesildi)


def dosyaya_yaz(hedef: Path, deger):
    gecici = hedef.with_suffix(".tmp")
    gecici.write_text(json.dumps(deger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    gecici.replace(hedef)
