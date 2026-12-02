# D001 betikleri

[sabit bağımlılıkları kurmak için yerel hazırlık kaydına](../ilerleme.md#ortamı-yeniden-kurma) bakın. `kaynak-hazirla.sh` sabit csvkit commit'ini AjanLab dışındaki yeni bir dizine indirir ve push adresini kapatır. Yürütücü sonraki çalışmalarda bu yerel kopyayı okur ve her seferinde yeni bir Git deposuna yalnızca sabit commit'i getirir.

AjanLab kökünden, `temel` ve `python` değişkenlerini kendi dış dizinlerinize göre ayarlayın:

```bash
d001=deneyler/D001-token-optimizasyonu
temel=/var/tmp/ajanlab-D001-pilot/csvkit
python=/var/tmp/ajanlab-D001-pilot/.venv/bin/python
kayitlar=/var/tmp/ajanlab-D001-kayitlar

python3 "$d001/betikler/calistir.py" --grup standart \
  --temel "$temel" --python "$python" --alan "$kayitlar" \
  --yapay "$d001/testler/ornekler/codex-yapay.jsonl"

python3 "$d001/betikler/calistir.py" --grup optimize \
  --temel "$temel" --python "$python" --alan "$kayitlar" \
  --izolasyon-kontrolu
```

`--yapay` komutu örnek JSONL'yi süreç üzerinden oynatır ve başlangıç testlerini çalıştırır. `--izolasyon-kontrolu` model kullanmadan Codex izin profilini sınar ve başlangıç testlerini aynı sandbox ile yeniden çalıştırır. Her iki kipte de beklenen test çıkış kodları upstream için 0, kabul için 1. Yapay kip `/tmp` altında çalışabilir. Codex kiplerinde kayıt kökü ve sanal ortam `/tmp` dışında olmalı. Bash süreçleri için ağ kapalıdır. Codex'in açıkça izin verilen çalıştırılabilir dosyası ve sanal ortamı salt okunur, kaynak ve çalışmaya ait geçici dizin yazılabilir. Yerel izolasyon kontrolü başarısız olursa komut çıkış 2 ile durur.

Yetkilendirilmiş sonraki çalışmada `--canli` ayrı bir kiptir ve dışarıdaki yerel ChatGPT `auth.json` dosyasını `--kimlik-dosyasi` ile ister. Yürütücü bu dosyayı yerel izin kontrolünden sonra geçici oturum ortamına alır ve normal çıkışta veya yakalanan hatada kopyayı kaldırır. Süreç zorla öldürülürse çalışmaya ait `codex-ev/auth.json` yerelde kalabilir. Çalışma dizini bu nedenle paylaşılmadan önce incelenir. `--canli` komutunu çalıştırmadan önce yetki ve ayrılmış hesabın hazır olması gerekir.

## Çalışma çıktıları

Her çalışma UTC zaman damgası, grup ve UUID parçasından oluşan bir D001 kimliği alır. Tam kimlik terminal başında ve kayıt adlarında, kısa parça terminalin olay satırlarında görünür.

| Yol | İçerik |
| --- | --- |
| `<kimlik>/kaynak/` | Temiz, ayrık HEAD ile başlayan kaynak |
| `<kimlik>/olcum.json` | Grup ve kaynak, profil özetleri, durum, süre, tokenlar ve araç sayıları |
| `<kimlik>/ham-kayitlar/` | Codex JSONL, standart hata, kaynak ve izin kontrolü günlükleri |
| `<kimlik>/test-sonuclari/` | Upstream ve bağımsız test günlükleri, kimlikle ilişkili çıkış kodları ve süreler |
| `<kimlik>/medya/` | `<kimlik>-baslangic.mp4`, `<kimlik>-test-sonu.png` gibi yerel dosyalar |

JSONL'de aynı araç öğesinin başlangıç, güncelleme ve bitiş olayları kimlikle birleştirilir. Terminal yalnızca olay türlerini ve özeti gösterir. Eksik token değerleri boş kalır. Canlı çalışmanın testleri geçerse durum manuel patch incelemesi beklediğini belirtir. Profil sırası ve süre sınırları [çalışma ayarında](../yapilandirmalar/calisma.toml). Ortak araçlar [AjanLab araç dizininde](../../../araclar/README.md).

## Otomatik medya

Yapay ve canlı kiplerde ekran kaydı varsayılan olarak açık. `--medyasiz` aynı yapay akışın kayıt yükü karşılaştırmasında kullanılır. İzolasyon kontrolü kipinde ekran açılmaz. Kullanılan görüntü ve paket biçimi [ortak medya paketi sözleşmesinde](../../../araclar/MEDYA-PAKETI.md).
