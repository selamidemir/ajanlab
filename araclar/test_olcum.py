import contextlib
import io
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from araclar.calisma import alan_ac, terminal
from araclar.olcum import Olcum, akisi_kaydet


class OlcumTesti(unittest.TestCase):
    def sonuc(self, *olaylar, kod=0):
        olcum = Olcum()
        for olay in olaylar:
            olcum.ekle(json.dumps(olay))
        return olcum.sonuc(kod, 1.23456)

    def test_ayni_arac_tek_cagri_ve_onbellek_toplama(self):
        oge = {"id": "item_1", "type": "command_execution"}
        sonuc = self.sonuc(
            {"type": "item.started", "item": oge},
            {"type": "item.updated", "item": oge},
            {"type": "item.completed", "item": oge},
            {"type": "turn.completed", "usage": {
                "input_tokens": 120, "cached_input_tokens": 40, "output_tokens": 30,
                "reasoning_output_tokens": 10}},
        )
        self.assertEqual(sonuc["toplam_token"], 150)
        self.assertEqual(sonuc["arac_cagrilari"], {"command_execution": 1})
        self.assertEqual(sonuc["sure_sn"], 1.235)

    def test_eksik_kullanim_ve_basarisiz_tur(self):
        self.assertIsNone(self.sonuc({"type": "turn.completed"})["toplam_token"])
        self.assertIsNone(self.sonuc({"type": "turn.completed", "usage": {
            "input_tokens": 0, "output_tokens": 0}})["toplam_token"])
        self.assertEqual(self.sonuc({"type": "turn.failed"})["ajan_durumu"], "basarisiz")
        self.assertEqual(self.sonuc({"type": "turn.completed"}, kod=1)["ajan_durumu"], "basarisiz")
        self.assertEqual(self.sonuc(*[{"type": "turn.completed"}] * 2)["ajan_durumu"], "eksik_kayit")

    def test_ham_akis_ve_terminal_ayrimi(self):
        with TemporaryDirectory() as tmp:
            kok = Path(tmp)
            ham = b'{"type":"turn.started"}\nbozuk veri\n{"type":"agent_message","text":"HAM"}\n'
            komut = [sys.executable, "-c", f"import sys; sys.stdout.buffer.write({ham!r}); print('hata', file=sys.stderr)"]
            normal = io.StringIO()
            with contextlib.redirect_stdout(normal):
                sonuc = akisi_kaydet(komut, b"", kok, None, kok, 5, lambda e: terminal("yapay", e))
            self.assertEqual((kok / "codex.jsonl").read_bytes(), ham)
            self.assertEqual((kok / "codex.stderr").read_text(), "hata\n")
            self.assertIn("Tur başladı", normal.getvalue())
            self.assertNotIn("HAM", normal.getvalue())
            self.assertEqual(sonuc["bozuk_satir"], 1)
            self.assertEqual(sonuc["ajan_durumu"], "eksik_kayit")

    def test_zaman_asimi_ve_ayri_calisma_kimlikleri(self):
        with TemporaryDirectory() as tmp:
            kok = Path(tmp)
            biri = alan_ac(kok, "D001", "standart")
            digeri = alan_ac(kok, "D001", "standart")
            self.assertNotEqual(biri.name, digeri.name)
            komut = [sys.executable, "-c", "import time; time.sleep(5)"]
            o = akisi_kaydet(komut, b"", biri, None, biri / "ham-kayitlar", 0.1, lambda _: None)
            self.assertEqual(o["ajan_durumu"], "zaman_asimi")
            self.assertIsNone(o["toplam_token"])


if __name__ == "__main__":
    unittest.main()
