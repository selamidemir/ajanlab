"""D001 profilleri, kabul değerlendirmesi ve tek çalışma komutu."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
from time import monotonic
import tomllib

D001 = Path(__file__).resolve().parents[1]
KOK = D001.parents[1]
sys.path.insert(0, str(KOK))

from araclar.calisma import alan_ac, temiz_kaynak, terminal
from araclar.medya import Kayit, ozet_bilgisi
from araclar.olcum import akisi_kaydet, dosyaya_yaz

YAPILANDIRMA = D001 / "yapilandirmalar"
AYAR = tomllib.loads((YAPILANDIRMA / "calisma.toml").read_text())
GRUPLAR = tomllib.loads((YAPILANDIRMA / "gruplar.toml").read_text())
KABUL = D001 / "ozel-testler" / "kabul.py"
ORTAK = YAPILANDIRMA / "ortak.toml"
TEKRAR = """
from pathlib import Path
import sys
import time

for line in Path(sys.argv[1]).open("rb"):
    sys.stdout.buffer.write(line)
    sys.stdout.buffer.flush()
    time.sleep(0.12)
"""
SINIR_KONTROLU = """
from pathlib import Path
import os
import socket
import sys

port, *gizli = sys.argv[1:]
for ad in gizli:
    try:
        with open(ad, "rb") as dosya:
            dosya.read(1)
    except OSError:
        continue
    raise SystemExit("Özel dosya okunabildi.")
if "OPENAI_API_KEY" in os.environ or "CODEX_API_KEY" in os.environ:
    raise SystemExit("Kimlik bilgisi kabuğa aktarıldı.")
import agate
deneme = Path(".ajanlab-izin-kontrolu")
deneme.write_text("izin kontrolü")
deneme.unlink()
try:
    with socket.create_connection(("127.0.0.1", int(port)), timeout=1):
        raise SystemExit("Kabuk ev sahibi ağına erişebildi.")
except OSError:
    pass
print("AJANLAB_IZOLASYON_OK")
"""


def ozet(veri):
    return sha256(veri).hexdigest()


def argumanlar():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--grup", required=True, choices=GRUPLAR)
    p.add_argument("--temel", required=True, type=Path, help="Sabit commit'i içeren yerel csvkit deposu")
    p.add_argument("--alan", required=True, type=Path, help="AjanLab dışındaki kayıt kökü")
    p.add_argument("--python", required=True, type=Path, help="Sabit bağımlılıklarla kurulu sanal ortamın Python'u")
    kip = p.add_mutually_exclusive_group(required=True)
    kip.add_argument("--yapay", type=Path, help="Kota harcamadan oynatılacak örnek JSONL")
    kip.add_argument("--izolasyon-kontrolu", action="store_true", help="Yalnızca yerel Codex sandbox denetimi")
    kip.add_argument("--canli", action="store_true", help="Yetkilendirildikten sonra gerçek Codex çağrısı")
    p.add_argument("--medya", dest="medya", action="store_true", default=True,
                   help="16:9 medya paketi (yapay ve canlı kiplerde varsayılan)")
    p.add_argument("--medyasiz", dest="medya", action="store_false")
    p.add_argument("--kimlik-dosyasi", type=Path, help="Canlı çalışma için dışarıdaki yerel Codex auth.json")
    a = p.parse_args()
    if a.canli != bool(a.kimlik_dosyasi):
        p.error("--kimlik-dosyasi yalnızca --canli ile birlikte verilir")
    a.alan = a.alan.resolve()
    a.temel = a.temel.resolve()
    a.python = a.python.parent.resolve() / a.python.name
    if any(yol.is_relative_to(KOK) for yol in (a.alan, a.python, a.temel)):
        p.error("çalışma alanı, sanal ortam ve csvkit temeli AjanLab dışında olmalı")
    if a.alan.is_relative_to(a.temel) or a.alan.is_relative_to(a.python.parent.parent):
        p.error("çalışma dizini, temel kaynak ve sanal ortamın dışında olmalı")
    if a.canli and a.kimlik_dosyasi.resolve().is_relative_to(KOK):
        p.error("kimlik dosyası AjanLab dışında olmalı")
    if not a.yapay and any(yol.is_relative_to("/tmp") for yol in (a.alan, a.python)):
        p.error("Codex izin kontrolü için çalışma alanı ve sanal ortam /tmp dışında olmalı")
    if not a.yapay and any((yol / "AGENTS.md").exists() or (yol / "AGENTS.override.md").exists()
                       or (yol / ".codex").is_dir() or (yol / ".agents").is_dir()
                       for yol in (a.alan, *a.alan.parents)):
        p.error("çalışma yolunun üst dizinlerinde ajan ayarı veya talimatı bulundu")
    return a


def istem_olustur(grup):
    profil = GRUPLAR[grup]
    gorev = (D001 / profil["gorev"]).read_bytes()
    ek = (D001 / profil["ek"]).read_bytes() if "ek" in profil else b""
    return gorev + (b"\n\n" + ek if ek else b""), ozet(gorev), ozet(ek) if ek else None


def ortam(a):
    return {"PATH": f"{a.python.parent}:/usr/bin:/bin", "LANG": "C.UTF-8", "PYTHONUTF8": "1"}


def python_denetle(a, env):
    kod = ("import sys, importlib.metadata as m; "
           "print('.'.join(map(str, sys.version_info[:3]))); "
           "print(sys.prefix != sys.base_prefix); "
           "print('\\n'.join(m.version(n) for n in sys.argv[1:]))")
    sabit = (D001 / "bagimliliklar-py314.txt").read_text().splitlines()
    paketler, surumler = zip(*(satir.split("==") for satir in sabit))
    cikti = subprocess.check_output([a.python, "-c", kod, *paketler], env=env, text=True, timeout=10)
    if cikti.splitlines() != [AYAR["python"], "True", *surumler]:
        raise RuntimeError("Python veya kurulu bağımlılıklar sabit listeyle uyuşmuyor.")


def codex_ortami(a, alan, kaynak, env):
    codex = shutil.which("codex")
    if not codex:
        raise RuntimeError("Codex CLI bulunamadı.")
    codex = Path(codex).resolve()
    ev, codex_ev, gecici = (alan / ad for ad in ("ev", "codex-ev", "gecici"))
    for p in (ev, codex_ev, gecici):
        p.mkdir(mode=0o700)
    arac_env = {**env, "HOME": str(ev), "TMPDIR": str(gecici), "CODEX_HOME": str(codex_ev)}
    surum = subprocess.check_output([codex, "--version"], env=arac_env, text=True, timeout=10)
    if surum.strip() != f"codex-cli {AYAR['codex']}":
        raise RuntimeError("Codex CLI sürümü sabit değerle uyuşmuyor.")
    metin = ORTAK.read_text()
    for p, izin in ((a.python.parent.parent, "read"), (codex, "read"), (gecici, "write")):
        metin += f'\n[permissions.ajanlab.filesystem.{json.dumps(str(p), ensure_ascii=False)}]\n"." = "{izin}"\n'
    metin += "\n[shell_environment_policy.set]\n"
    for ad in ("PATH", "LANG", "PYTHONUTF8", "HOME", "TMPDIR"):
        metin += f"{ad} = {json.dumps(arac_env[ad], ensure_ascii=False)}\n"
    (codex_ev / "config.toml").write_text(metin)
    mcp = subprocess.check_output([codex, "mcp", "list", "--json"], cwd=kaynak,
                                  env=arac_env, text=True, timeout=15)
    if json.loads(mcp) != []:
        raise RuntimeError("Ayrı Codex ortamında tanımlı MCP sunucusu bulundu.")
    sandbox = [codex, "sandbox", "--include-managed-config", "-P", "ajanlab",
               "-C", str(kaynak), "--"]
    yoklama = codex_ev / "izin-yoklama.txt"
    yoklama.write_text("yoklama")
    with socket.socket() as sunucu:
        sunucu.bind(("127.0.0.1", 0))
        sunucu.listen()
        port = str(sunucu.getsockname()[1])
        komut = [*sandbox, a.python, "-c", SINIR_KONTROLU, port, KABUL, KOK / "AGENTS.md",
                 alan / "olcum.json", alan / "ham-kayitlar/izolasyon.log", yoklama]
        with (alan / "ham-kayitlar" / "izolasyon.log").open("w+b") as log:
            sonuc = subprocess.run(komut, env=arac_env, cwd=kaynak, stdin=subprocess.DEVNULL,
                                   stdout=log, stderr=subprocess.STDOUT, timeout=20)
            log.seek(0)
            dogrulandi = sonuc.returncode == 0 and b"AJANLAB_IZOLASYON_OK\n" in log.read()
    if not dogrulandi:
        raise RuntimeError("Codex dosya/ağ izolasyonu doğrulanamadı. Yerel izolasyon günlüğünü inceleyin.")
    if a.canli:
        shutil.copyfile(a.kimlik_dosyasi, codex_ev / "auth.json")
        (codex_ev / "auth.json").chmod(0o600)
        giris = subprocess.run([codex, "login", "status"], env=arac_env, capture_output=True, timeout=15)
        if giris.returncode or b"logged in using chatgpt" not in (giris.stdout + giris.stderr).lower():
            raise RuntimeError("Ayrı Codex ortamında beklenen ChatGPT kimlik doğrulaması bulunamadı.")
    return [codex, "exec", "--strict-config", "--ephemeral", "--json", "--color", "never",
            "-C", str(kaynak), "-"], sandbox, arac_env


def testler(a, alan, kaynak, sandbox, env, medya, veri):
    hedef = alan / "test-sonuclari"
    kabuk = json.dumps([str(parca) for parca in sandbox])
    env = {**env, "AJANLAB_SANDBOX": kabuk}
    sonuc = {}
    veri["testler"] = sonuc
    for ad, komut in {
        "upstream": [*sandbox, a.python, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
        "kabul": [a.python, KABUL, kaynak, "-v"],
    }.items():
        once = monotonic()
        with (hedef / f"{ad}.log").open("xb") as log:
            try:
                p = subprocess.run(komut, cwd=kaynak, env=env, stdin=subprocess.DEVNULL,
                                   stdout=log, stderr=subprocess.STDOUT, timeout=AYAR["test_sure_siniri_sn"])
                bilgi = {"cikis_kodu": p.returncode, "zaman_asimi": False}
            except subprocess.TimeoutExpired:
                bilgi = {"cikis_kodu": None, "zaman_asimi": True}
        sonuc[ad] = {**bilgi, "sure_sn": round(monotonic() - once, 3)}
        if medya:
            medya(f"{ad}_bitti", sonuc=ozet_bilgisi(veri), cikis_kodu=bilgi["cikis_kodu"])
    dosyaya_yaz(hedef / "sonuc.json", {"kimlik": alan.name, **sonuc})
    return sonuc


def main():
    a = argumanlar()
    env = ortam(a)
    alan = alan_ac(a.alan, "D001", a.grup)
    ham = alan / "ham-kayitlar"
    kaynak = alan / "kaynak"
    kip = "canli" if a.canli else ("yapay" if a.yapay else "izolasyon_kontrolu")
    istem, gorev_sha, ek_sha = istem_olustur(a.grup)
    ortak = tomllib.loads(ORTAK.read_text())
    veri = {"kimlik": alan.name, "grup": a.grup, "kip": kip,
            "profil": {"model": ortak["model"], "akil_yurutme": ortak["model_reasoning_effort"],
                       "codex": AYAR["codex"], "python": AYAR["python"],
                       "sure_siniri_sn": AYAR["sure_siniri_sn"]},
            "kaynak_commit": AYAR["kaynak_commit"], "gorev_sha256": gorev_sha,
            "ek_talimat_sha256": ek_sha, "ortak_ayar_sha256": ozet(ORTAK.read_bytes()),
            "calisma_ayari_sha256": ozet((YAPILANDIRMA / "calisma.toml").read_bytes()),
            "kabul_sha256": None, "durum": "hazirlaniyor", "testler": None}

    def kaydet():
        dosyaya_yaz(alan / "olcum.json", veri)

    def goster(olay):
        terminal(alan.name, olay)

    kayit = None
    kaydet()
    print(f"D001 · Token optimizasyonu | {a.grup} | {ortak['model']}", flush=True)
    print(f"Çalışma {alan.name}\nDizin {alan}", flush=True)
    try:
        python_denetle(a, env)
        if not KABUL.is_file():
            raise RuntimeError("Yerel kabul test dosyası bulunamadı.")
        dogrulama = (D001 / "testler" / "kabul.sha256").read_text().strip()
        veri["kabul_sha256"] = ozet(KABUL.read_bytes())
        if veri["kabul_sha256"] != dogrulama:
            raise RuntimeError("Yerel kabul test dosyasının SHA-256 özeti uyuşmuyor.")
        temiz_kaynak(a.temel, AYAR["kaynak_commit"], kaynak, ham / "kaynak.log")
        goster("Temiz kaynak doğrulandı")
        if a.yapay:
            komut, sandbox = [sys.executable, "-c", TEKRAR, a.yapay.resolve()], []
        else:
            komut, sandbox, env = codex_ortami(a, alan, kaynak, env)
        if not a.izolasyon_kontrolu and a.medya:
            kayit = Kayit(alan / "medya", "D001 · Token optimizasyonu", alan.name,
                          a.grup, ortak["model"], kip)
            kayit.olay("baslangic")
        medya = kayit.olay if kayit else None
        if not a.izolasyon_kontrolu:
            if medya:
                medya("ajan_basladi")
            veri["olcum"] = akisi_kaydet(komut, istem, kaynak, env, ham, AYAR["sure_siniri_sn"], goster, medya)
            if medya:
                medya("ajan_bitti", sonuc=ozet_bilgisi(veri))
            if veri["olcum"]["ajan_durumu"] == "kesildi":
                veri["durum"] = "kesildi"
                return 130
        goster("Bağımsız doğrulama başladı")
        if medya:
            medya("test_basladi")
        veri["testler"] = testler(a, alan, kaynak, sandbox, env, medya, veri)
        upstream = veri["testler"]["upstream"]["cikis_kodu"]
        kabul = veri["testler"]["kabul"]["cikis_kodu"]
        goster(f"Test çıkış kodları · upstream {upstream} · kabul {kabul}")
        if a.izolasyon_kontrolu:
            basarili = upstream == 0 and kabul == 1
            veri["durum"] = "izolasyon_dogrulandi" if basarili else "izole_test_sonucu_beklenenden_farkli"
            return 0 if basarili else 1
        tur_bitti = veri["olcum"]["ajan_durumu"] == "tur_tamamlandi"
        basarili = tur_bitti and upstream == 0 and kabul == (1 if a.yapay else 0)
        if a.yapay:
            veri["durum"] = "yapay_tamamlandi" if basarili else "yapay_beklenmeyen_sonuc"
        else:
            veri["durum"] = "testler_gecti_patch_incelemesi_bekliyor" if basarili else "basarisiz"
        token = veri["olcum"]["toplam_token"]
        goster(f"Süre {veri['olcum']['sure_sn']} sn · toplam token {token if token is not None else 'eksik'}")
        return 0 if basarili else 1
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as hata:
        (ham / "altyapi.stderr").write_text(f"{type(hata).__name__}: {hata}\n")
        veri["durum"] = "altyapi_hatasi"
        veri["hata_turu"] = type(hata).__name__
        goster(str(hata) if isinstance(hata, RuntimeError) else type(hata).__name__)
        return 2
    except KeyboardInterrupt:
        veri["durum"] = "kesildi"
        return 130
    finally:
        if a.canli:
            (alan / "codex-ev" / "auth.json").unlink(missing_ok=True)
        if kayit:
            kayit.olay("sonuc", sonuc=ozet_bilgisi(veri))
            try:
                kayit.kapat()
                veri["medya"] = {"durum": "tamamlandi", "envanter": "medya/envanter.json"}
            except (OSError, RuntimeError, subprocess.SubprocessError) as hata:
                veri["medya"] = {"durum": "hata", "hata_turu": type(hata).__name__}
                goster("Medya tamamlanamadı · ham-kayitlar/medya.stderr")
        kaydet()
        goster(f"Durum {veri['durum']} · olcum.json")


if __name__ == "__main__":
    sys.exit(main())
