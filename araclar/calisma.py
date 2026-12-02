"""İzole çalışma dizini, tutulan kayıtlar ve temiz Git başlangıcı."""
from datetime import datetime, timezone
import os
from pathlib import Path
import subprocess
from uuid import uuid4

TERIMLER = {"turn.started": "Tur başladı", "turn.completed": "Tur tamamlandı",
            "turn.failed": "Tur başarısız", "command_execution": "Kabuk komutu",
            "file_change": "Dosya değişikliği", "mcp_tool_call": "MCP çağrısı",
            "web_search": "Web araması", "collab_tool_call": "Ajan çağrısı",
            "dynamic_tool_call": "Dinamik araç çağrısı"}


def alan_ac(kok: Path, deney, grup):
    tarih = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    kimlik = f"{deney}-{tarih}-{grup}-{uuid4().hex[:12]}"
    alan = kok / kimlik
    alan.mkdir(mode=0o700, parents=True, exist_ok=False)
    for ad in ("ham-kayitlar", "medya", "test-sonuclari"):
        (alan / ad).mkdir(mode=0o700)
    return alan


def temiz_kaynak(temel, commit, hedef, gunluk):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    komutlar = [
        ("init", "--quiet", "--template="),
        ("-c", "protocol.file.allow=always", "fetch", "--quiet", "--no-tags", "--depth=1", str(temel), commit),
        ("checkout", "--quiet", "--detach", "FETCH_HEAD"),
    ]
    hedef.mkdir(mode=0o700)
    with gunluk.open("xb") as log:
        for komut in komutlar:
            subprocess.run(["git", *komut], cwd=hedef, env=env, check=True,
                           stdout=log, stderr=log, timeout=60)
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=hedef, env=env, timeout=10)
        durum = subprocess.check_output(["git", "status", "--porcelain"], cwd=hedef, env=env, timeout=10)
        if head.decode().strip() != commit or durum:
            raise RuntimeError("Sabit commit veya temiz başlangıç doğrulanamadı.")


def terminal(kimlik, olay):
    saat = datetime.now().strftime("%H:%M:%S")
    print(f"[{saat}] {kimlik.rsplit('-', 1)[-1]}  {TERIMLER.get(olay, olay)}", flush=True)
