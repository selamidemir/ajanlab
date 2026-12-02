"""Olayları deney sürecinden bağımsız ekran kaydına aktarır."""
import json
import os
from pathlib import Path
from queue import SimpleQueue
import selectors
import signal
import subprocess
import sys
from threading import Thread
from time import monotonic

BOYUT = (1920, 1080)
FPS = 15
ARACLAR = {"command_execution", "file_change", "mcp_tool_call",
           "web_search", "collab_tool_call", "dynamic_tool_call"}
DURUMLAR = {"hazirlaniyor", "kesildi", "altyapi_hatasi", "basarisiz",
            "yapay_tamamlandi", "yapay_beklenmeyen_sonuc",
            "testler_gecti_patch_incelemesi_bekliyor"}


def ozet_bilgisi(veri):
    """Paketlere yalnızca kimlik, denetimli durum ve sayısal ölçümler girer."""
    olcum = veri.get("olcum") or {}
    testler = veri.get("testler") or {}
    return {
        "durum": veri["durum"] if veri.get("durum") in DURUMLAR else None,
        "sure_sn": olcum.get("sure_sn"),
        "toplam_token": olcum.get("toplam_token"),
        "arac_sayisi": sum(olcum["arac_cagrilari"].values()) if "arac_cagrilari" in olcum else None,
        "testler": {ad: {"cikis_kodu": t.get("cikis_kodu"), "sure_sn": t.get("sure_sn"),
                         "zaman_asimi": t.get("zaman_asimi")}
                    for ad, t in testler.items() if ad in {"upstream", "kabul"}},
    }


class Kayit:
    def __init__(self, medya: Path, deney, kimlik, grup, model, kip):
        self.medya = medya
        self.kuyruk = SimpleQueue()
        env = {"PATH": os.environ.get("PATH", os.defpath), "LANG": "C.UTF-8", "LIBGL_ALWAYS_SOFTWARE": "1"}
        komut = ["xvfb-run", "-a", "-s", "-screen 0 1920x1080x24 -nolisten tcp", sys.executable,
                 "-m", "araclar.medya_ekrani", str(medya), deney, kimlik, grup, model, kip]
        with (medya.parent / "ham-kayitlar" / "medya.stderr").open("wb") as log:
            self.surec = subprocess.Popen(
                komut, cwd=Path(__file__).resolve().parents[1], env=env,
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log, text=True, start_new_session=True,
            )
        try:
            with selectors.DefaultSelector() as secici:
                secici.register(self.surec.stdout, selectors.EVENT_READ)
                if not secici.select(20) or self.surec.stdout.readline().strip() != "HAZIR":
                    raise RuntimeError("Medya ekranı başlatılamadı.")
        except BaseException:
            self.surec.stdin.close()
            self._durdur()
            raise
        finally:
            self.surec.stdout.close()
        self.isci = Thread(target=self._aktar, daemon=True)
        self.isci.start()

    def _aktar(self):
        try:
            with self.surec.stdin as kanal:
                while (olay := self.kuyruk.get()) is not None:
                    kanal.write(json.dumps(olay, ensure_ascii=False) + "\n")
                    kanal.flush()
        except BrokenPipeError:
            pass  # Kapanışta süreç çıkışı ve envanter denetlenir.

    def olay(self, ad, **degerler):
        self.kuyruk.put({"ad": ad, "an": monotonic(), **degerler})

    def _durdur(self):
        if self.surec.poll() is not None:
            return
        try:
            os.killpg(self.surec.pid, signal.SIGTERM)
            self.surec.wait(timeout=5)
        except ProcessLookupError:
            pass
        except subprocess.TimeoutExpired:
            os.killpg(self.surec.pid, signal.SIGKILL)
            self.surec.wait()

    def kapat(self):
        self.kuyruk.put(None)
        self.isci.join(30)
        try:
            if self.isci.is_alive() or self.surec.wait(timeout=30) != 0:
                raise RuntimeError("Medya ekranı güvenli biçimde kapanmadı.")
        except BaseException:
            self._durdur()
            raise
        envanter = self.medya / "envanter.json"
        if not envanter.is_file():
            raise RuntimeError("Medya envanteri oluşmadı.")
        return envanter
