import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from araclar.medya import ozet_bilgisi
from araclar.medya_karsilastir import uret
from araclar.medya_kontrol import kontrol
from araclar.olcum import Olcum, dosyaya_yaz


class MedyaTesti(unittest.TestCase):
    def test_ekran_olaylari_ayrintilari_aktarmaz(self):
        o = Olcum()
        o.ekle(json.dumps({"type": "item.completed", "item": {
            "id": "canary", "type": "command_execution", "exit_code": 1,
            "command": "OZEL_KOMUT", "aggregated_output": "OZEL_CIKTI"}}))
        self.assertEqual(o.ekran_olayi, ("komut_bitti", {"cikis_kodu": 1}))
        o.ekle(json.dumps({"type": "item.completed", "item": {
            "id": "canary2", "type": "file_change", "status": "failed",
            "changes": [{"path": "OZEL_YOL", "diff": "OZEL_FARK"}]}}))
        self.assertEqual(o.ekran_olayi, ("file_change", {"dosya_sayisi": 1, "uygulandi": False}))
        o.ekle(json.dumps({"type": "item.completed", "item": {
            "id": "canary3", "type": "agent_message", "text": "OZEL_MESAJ"}}))
        self.assertIsNone(o.ekran_olayi)

    def test_ozet_eksik_degeri_ve_ham_veriyi_gizler(self):
        sonuc = ozet_bilgisi({"durum": "yapay_tamamlandi",
                             "olcum": {"sure_sn": 0.75, "cikis_kodu": 0, "gizli": "DENEME"},
                             "testler": {"kabul": {"cikis_kodu": 1, "gizli": "DENEME"}},
                             "ham": "DENEME"})
        self.assertIsNone(sonuc["toplam_token"])
        self.assertIsNone(sonuc["arac_sayisi"])
        self.assertNotIn("DENEME", json.dumps(sonuc))

    def test_karsilastirma_kipleri_karistirmaz_ve_eksigi_saklar(self):
        with TemporaryDirectory() as tmp:
            alan = Path(tmp)
            yollar = [alan/"standart.json", alan/"optimize.json"]
            veri = []
            for i, (grup, p) in enumerate(zip(("standart", "optimize"), yollar)):
                veri.append({"sema_surumu": 1, "kimlik": f"test-{grup}", "grup": grup,
                             "deney": "Test", "model": "model", "kip": "yapay",
                             "sonuc": ozet_bilgisi({"olcum": {"sure_sn": i+0.1,
                                                            "toplam_token": None if i else 100}})})
                dosyaya_yaz(p, veri[i])
            hedef = alan/"medya"
            uret(hedef, yollar)
            self.assertEqual(kontrol(hedef/"envanter.json"), 3)
            kaynak = json.loads((hedef/"kaynak-veri.json").read_text())
            self.assertIsNone(kaynak["calismalar"][1]["toplam_token"])
            veri[1]["kip"] = "canli"
            dosyaya_yaz(yollar[1], veri[1])
            with self.assertRaisesRegex(ValueError, "kip aynı"):
                uret(alan/"farkli-kip", yollar)


if __name__ == "__main__":
    unittest.main()
