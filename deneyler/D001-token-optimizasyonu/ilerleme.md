# D001 yerel hazırlık ve ilerleme kaydı

## 2 Aralık 2026 · Yerel ön kontrol

[AjanLab çalışma kuralları](../../AGENTS.md), [lisans kapsamı](../../LISANS-KAPSAMI.md), [deney planı](plan.md), [grup ayarları](yapilandirmalar/) ve [görev istemi](istemler/gorev.md) incelendi. AjanLab başlangıç commit'i `9758201d22856e448ad8345f9415c327db1856e3` idi. D001 hazırlık aşamasında. Çalışma grupları için oturum açılmadı ve token ölçümü alınmadı.

| İşlem | Ölçülen süre | Doğrulama |
| --- | ---: | --- |
| Mevcut betikle csvkit'i indirme ve sabit commit'e geçme | 16 sn | Çıkış 0. HEAD, `43d09bf1f39382bc2d66c4f892c9814901179ff8` ile eşleşti. Kaynak MIT lisanslı ve `COPYING` dosyası korundu. Push adresi `disabled://upstream`. |
| İlk Python ortamı ve `pip install --ignore-installed '.[test]'` | 2 sn + 12 sn | Ortam AjanLab ve csvkit dizinlerinin dışında. `pip check` başarılı. |
| Tam test paketi | 5,42 sn | Çıkış 0. 367 geçti, 4 atlandı, 59 uyarı. Satır kapsamı %91. |
| Filtreleme ve csvgrep testleri | 0,06 sn | Çıkış 0. 32 test ve 2 alt test geçti. 24 uyarı. |
| `--count` ve mevcut komut zincirinin CLI kontrolü | 0,67 sn | Doğrudan çağrıda beklenen argüman hatası. Üç zincir örneğinde iki komut da çıkış 0. |
| `C.UTF-8` ile tam test paketi | 5,36 sn | Çıkış 0. İlk paketle aynı test ve kapsam sonuçları. |
| Sabit bağımlılıklarla ikinci ortam ve tam test paketi | 14 sn | Kurulum ve sürüm karşılaştırması 8 sn, pytest 5,25 sn. Çıkış 0. 367 geçti, 4 atlandı, 59 uyarı, kapsam %91. |
| Belgelenen kurulumun yeni kaynak kopyasında doğrulanması | pytest 5,30 sn | Komut dizisi çıkış 0. Test ve kapsam sonuçları aynı. `git status --porcelain` boş. |

Kurulum ve indirme süreleri kabukta tam saniyeyle, test süreleri pytest çıktısından, CLI kontrol süresi monotonik saatle kaydedildi. Belge incelemesi, GitHub taraması ve araç incelemesi ayrı ayrı zamanlanmadı.

İlk testte upstream CI'daki `LANG=en_US.UTF-8` ve `PYTHONUTF8=1` kullanıldı. Sistemin yerel ayar listesinde `en_US.UTF-8` bulunmadığı görüldü. İkinci çalışmada ve yeniden kurulum doğrulamasında sistemdeki `C.UTF-8` ve `PYTHONUTF8=1` kullanıldı. Dört atlama Windows'a özgü `csvjoin`, `csvsql` ve `csvstack` testleriydi. Uyarılara Python 3.14'teki `argparse.FileType` kullanımı, agate'in CSV biçimi ve başlık uyarıları ile openpyxl'in uzantı uyarısı dahildi. Coverage, kaynak ağacında izlenmeyen `.coverage` dosyası üretti. Aşağıdaki tekrar komutunda bu dosya dışarı yönlendiriliyor.

### Kaynak ve mevcut testler

Sabit commit, csvkit 2.2.0 sürümünü bildiriyor. Git'in izlediği 216 dosya 40.918.796 bayt. Bunun 40.414.228 baytı `examples/` altındaki 109 dosyaya ait. `csvkit/` altında 23 Python dosyasında 3.499 fiziksel satır, `tests/` altında 23 Python dosyasında 3.221 fiziksel satır sayıldı. Satır sayımına boş ve yorum satırları dahil.

- `csvkit/cli.py` ortak CLI seçeneklerini ve G/Ç'yi, `csvkit/utilities/` 14 komutun giriş noktalarını, `csvkit/convert/` dönüşüm modüllerini içeriyor. `csvkit/cleanup.py` veri temizleme yardımcılarını barındırıyor.
- `csvkit/utilities/csvgrep.py` argümanlar ve komut akışı, `csvkit/grep.py` satır filtreleme için. Kullanıcı belgesi `docs/scripts/csvgrep.rst`, man sayfası `man/csvgrep.1`.
- 18 `test_*.py` dosyası ortak CLI, temizleme, dönüştürme, filtreleme ve komut davranışlarını kapsıyor. `tests/test_grep.py` başlıksız girdi, ters seçim, sütun seçimi ve çok satırlı alanları da sınar. `tests/test_utilities/test_csvgrep.py` komut seçeneklerini, metin/regex/dosya eşleşmesini, eşleşme olmamasını ve UTF-8 girdisini kapsar. [Upstream test komutu](https://github.com/wireservice/csvkit/blob/43d09bf1f39382bc2d66c4f892c9814901179ff8/.github/workflows/ci.yml)

### Hazır çözüm taraması

`--count`, sabit commit'teki csvgrep kaynak kodu, belgesi, man sayfası ve kurulu aracın yardım çıktısında bulunmadı. Dosyadan yapılan normal filtreleme örneğinde başlık ve iki veri satırı geldi. Aynı çağrı `--count` ile standart çıktıyı boş bıraktı ve `unrecognized arguments: --count` hatasıyla 2 döndü.

GitHub issue ve PR'ları açık/kapalı durumlarıyla `csvgrep` + `count`, `--count` ve `number of rows` terimleri kullanılarak tarandı. İndirilen Git geçmişinde csvgrep CLI dosyasının `--count` ve `count_only` değişiklikleri de arandı. Taramada görevdeki seçeneği sağlayan bir uygulama çıkmadı. Kapalı #441'de mevcut iki aracı zincirlemek önerilmiş. Kapalı #1067'nin sonucu, `csvstat --count` çıktısının yalnızca sayı olmasıyla ilgili. [#441](https://github.com/wireservice/csvkit/issues/441) · [#1067](https://github.com/wireservice/csvkit/issues/1067)

```bash
set -o pipefail
printf 'name,status\nAhmet,active\nMehmet,inactive\nAyse,active\n' |
  csvgrep -c status -r '^active$' |
  csvstat --count
```

Zincir standart girdide iki eşleşme için `2\n`, eşleşme yokken `0\n`, tırnak içinde satır sonu olan tek eşleşme için `1\n` verdi. Bu, bugünkü araçlarla satır sayma yolu. Görevin kabul şartları doğrudan `csvgrep --count` çağrısını ve `--names` ile argüman hatasını da içeriyor.

### Ortamı yeniden kurma

Ubuntu 26.04.1 LTS (x86_64), Git 2.53.0, Python 3.14.4, pip 25.1.1. Doğrudan ve geçişli çalışma/test bağımlılıkları [sürüm listesinde](bagimliliklar-py314.txt). Csvkit 2.2.0, sabit kaynak commit'inden kurulur. Yeniden kurulumda pip'in geçici derleme ortamı setuptools 84.2.1 kullandı. Liste bu platformda doğrulanan sürümleri sabitler. Paket karmaları ve geçici derleme ortamı listeye dahil değildir.

AjanLab kök dizininden, aynı Python sürümüyle:

```bash
set -euo pipefail
kilit="$PWD/deneyler/D001-token-optimizasyonu/bagimliliklar-py314.txt"
alan=$(mktemp -d "${TMPDIR:-/var/tmp}/ajanlab-D001.XXXXXXXX")
bash deneyler/D001-token-optimizasyonu/betikler/kaynak-hazirla.sh "$alan/csvkit"
python3 -m venv "$alan/.venv"
export PATH="$alan/.venv/bin:$PATH"
export LANG=C.UTF-8 PYTHONUTF8=1 COVERAGE_FILE="$alan/.coverage"
cd "$alan/csvkit"
python -m pip install -r "$kilit"
python -m pip install --no-deps .
python -m pip check
python -m pytest --cov csvkit -ra
```

### Codex CLI ve token ölçümü

`codex --version` → `codex-cli 0.172.0`. Yerel kullanıcı ayarında `gpt-6.2-sol` ve `medium` görüldü. `codex login status` ChatGPT oturumu bildirdi. Kullanıcı ayarıyla `codex mcp list --json` 5 tanımlı, 4 etkin sunucu gösterdi. Kullanıcı beceri dizininde 6 `SKILL.md` bulundu ve açık bir beceri geçersiz kılma ayarı görülmedi. Bunlar yerel envanter değerleri. Deneyde kullanılacak profil, etkin MCP ve beceri kapsamı ile ajan süreçlerinin ağ ve dosya erişimi çalışmalardan önce iki grup için aynı şekilde sabitlenecek.

- `codex exec --help`, `--json` seçeneğini doğruladı. Yetkilendirilmiş ölçümde her çalışma yeni ve tek turlu bir oturum olacak. Standart çıktıdaki JSONL ve standart hata ayrı yerel dosyalara alınacak. Çıkış kodu ve başlatmadan süreç bitişine kadar geçen süre ayrıca kaydedilecek. [Codex etkileşimsiz çalışma kılavuzu](https://learn.chatgpt.com/docs/non-interactive-mode#make-output-machine-readable)
- Bu sürüm, `turn.completed.usage` alanına son bildirilen birikimli kullanımı koyuyor. `input_tokens`, `cached_input_tokens` ve `output_tokens` ayrı kaydedilecek. Toplam = girdi + çıktı. Önbellekten gelen girdi, girdinin içinde sayılır. Varsa `cache_write_input_tokens` ve `reasoning_output_tokens` ayrı alanlarda saklanabilir. `turn.failed` kullanım alanı taşımıyor. Tamamlanan bir turda kullanım bildirimi alınmamışsa CLI varsayılan sıfırlar üretebildiğinden, eksik değerler ve açıklanamayan tümü sıfır kayıtlar doğrulanana kadar eksik ölçüm sayılacak. [0.172.0 olay şeması](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/exec/src/exec_events.rs#L47-L73) · [JSONL olay işlemcisi](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/exec/src/event_processor_with_jsonl_output.rs#L120-L130)
- Komut çalıştırmaları ve MCP çağrıları JSONL'de öğe kimliğiyle izlenecek. Aynı öğenin başlangıç ve bitiş olayları iki çağrı olarak sayılmayacak. Okunan dosyalar, gözlemlenebilen komut ve öğelerden çıkarılabildiği ölçüde raporlanacak.
- `jq` 1.8.1 ile yapay JSONL örnekleri kullanıldı. 120 girdi, 40 önbellekli girdi ve 30 çıktı için toplam 150 bulundu. Eksik alan, tümü sıfır ve başarısız tur örneklerinde toplam boş bırakıldı. Canlı JSONL ve kesilen çalışmalardaki ölçüm kapsamı sonraki yetkilendirilmiş denemede doğrulanacak.

### Ekran görüntüsü ve video

| Aşama | Kaydedilecek görüntü |
| --- | --- |
| Kurulum ve başlangıç | Commit, araç sürümleri ve başlangıç test özeti için ekran görüntüsü. Kurulumdan kısa video kesiti. |
| Grup başlangıcı | Ortak görev ve grup talimatlarının ekran görüntüsü. İki grubun başlangıç video kesitleri. |
| Ajan çalışması | Temsil edici gerçek çalışmalarda komut, hata ve test tekrarlarından kısa video kesitleri. Her kesitle çalışma kimliği kaydedilir. |
| Doğrulama | Upstream test özeti, bağımsız değerlendirme sonucu ve incelenmiş patch özeti için ekran görüntüsü. |
| Sonuçlar | Tamamlanan çalışmaların ölçüm tablosu için ekran görüntüsü. Rapor ve video için gözden geçirilmiş kesitler. |

Yerel oturum GNOME Shell 50.1 ve Wayland kullanıyor. Screenshot ve ScreenCast arayüzleri oturum portalında göründü. GNOME ekran yakalama aracı aday, FFmpeg 8.0.1 yerelde video kesme ve dönüştürme için mevcut. Yakalama oturumu açılmadı, kayıt aracı uygulamalı denenmedi. Ham dosyalar Git dışında tutulacak. Yayın kopyaları hesap bilgileri, anahtarlar, kişisel bilgiler ve özel test içeriği açısından incelenecek.

### Sonraki deneylerde tekrar kullanılabilecek adımlar

1. Var olan kaynak hazırlama betiğindeki sabit commit, yeni dış dizin, lisans ve kapalı push adresi kontrollerini kullan. Temiz başlangıcı `git rev-parse HEAD` ve `git status --porcelain` ile kaydet.
2. Önce upstream CI komutunu bul. Python ortamını ayır, `pip check` ve sürüm listesini kaydet. Sabit sürümlerle yeniden kurarak başlangıç testini tekrarla. Test koşulu, atlanan testler, uyarılar, süre ve çıkış kodu kayıtta yer alsın.
3. Görevin başlangıç durumunu kaynak, belge ve komut davranışı üzerinden doğrula. Upstream issue ve PR aramasının tarihini, terimlerini ve bulunan geçici çözümleri kaydet.
4. Token şemasını kurulu araç sürümünün kaynak koduyla karşılaştır. Önce yapay veride toplam, eksik alan ve başarısız tur davranışını sına. Gerçek çalışma kayıtlarını ve medya kesitlerini çalışma kimliğiyle eşleştir.

Bu ön kontrolün ardından bağımsız testlerin ve deney altyapısının doğrulanması ikinci aşamaya ayrıldı. İkinci aşamanın kaydı aşağıda.

## 2 Aralık 2026 · Deney yürütücüsü ve yerel doğrulama

Ortak Git başlangıcı, kayıt ve ölçüm kodu [araclar/](../../araclar/README.md) altında. D001'e özgü [yürütücü](betikler/calistir.py), [grup tanımları](yapilandirmalar/gruplar.toml), [ortak Codex ayarı](yapilandirmalar/ortak.toml) ve [kabul testi özeti](testler/kabul.sha256) deney dizininde. Her çalışmanın kaynağı, ham akışı, testleri ve medyası benzersiz kimlikle ayrı yerel dizinde tutuluyor.

| İşlem | Sonuç |
| --- | --- |
| Kabul paketi | 13 denetim, yaklaşık 1 sn. 11 yeni özellik denetimi beklendiği gibi başarısız. 2 mevcut davranış denetimi geçti. Çıkış 1. |
| Ölçüm birim testleri | 4 geçti. Olay birleştirme, önbellek muhasebesi, eksik ve bozuk kayıt, ham/terminal ayrımı, zaman aşımı ve kimlikler sınandı. |
| İki grubun yapay çalışması | Standart 0,740 sn, optimize 0,739 sn. Her akışta 120 girdi, 40 önbellekli girdi, 30 çıktı ve 150 toplam. Bir komut, bir dosya değişikliği. Ham dosyalar örnekle bayt düzeyinde eşleşti. |
| İki grubun yerel Codex izolasyon kontrolü | Her grup yaklaşık 8 sn. Kabuğun çalışma alanına yazabildiği, Python bağımlılıklarını yükleyebildiği, özel test dosyasını, AjanLab talimatını ve gizli çalışma dosyalarını okuyamadığı, ev sahibinin yerel TCP dinleyicisine erişemediği doğrulandı. Ayrı Codex ortamında tanımlı MCP sunucusu yoktu. Sandbox içinde upstream çıkış 0 ve kabul çıkış 1. |
| Sanal ekranda yerel kayıt | `D001-20261202T165549Z-standart-b6b244a5f1ae` çalışmasında 1280×600 PNG ve 5 sn H.264 MP4. Video 75 kare, 72 farklı kare içeriyor ve FFmpeg ile baştan sona açıldı. PNG test bitişini gösteriyor. |

Yapay grup kayıtlarında kaynak commit, ortak istem, ayarlar ve kabul dosyası özetleri eşleşti. Yalnızca optimize profilde ek talimat özeti var. Süreler yerel araç akışına ve testlere ait. Deney gruplarının performansı veya token tasarrufu hakkında ölçüm alınmadı.

Yürütücü tek çalışma başlatır. Planlanan sıra standartla başlayan dönüşümlü on çalışma. Otuz dakikalık ajan ve paket başına 120 saniyelik test sınırları başlamadan kaydedildi. Bağımsız test sürücüsü ajan alanı dışında çalışır ve aday komutların çalıştırıldığı izin politikasını paylaşır. Kod farkı için manuel değerlendirme gerekir.

### Karşılaşılan sorunlar ve çıkarılan dersler

- İlk kabul denetimi `-m` seçeneğini tam eşleşme gibi ele aldı. Csvgrep alt dize arıyor. Birbiriyle örtüşen örnek değerler değiştirildi ve mevcut davranış denetimleri geçti. Kabul özeti bu düzeltmeden sonra sabitlendi.
- İlk sandbox denemesinde kısıtlı oturumun soket ve kullanıcı ad alanı izinleri kurulumu engelledi. Yerel araç çağrısı onayıyla tekrar edildi. `/tmp` okumaları kapalıyken çalışma kökü `/var/tmp` altında tutuldu. Codex'in gerçek çalıştırılabilir dosyasına salt okuma verildi. Bu iki ayar, geniş bir kullanıcı dizini iznine gerek bırakmadan sınamayı geçirdi.
- Bağımsız test alt sürecine giden sandbox argümanları JSON'a çevrilmeden önce yol dizelerine dönüştürüldü. Düzeltmeden sonra iki grupta hem dosya/ağ sınaması hem testler yeniden çalıştırıldı.
- İlk ekran görüntüsü pencere görünür olmadan alındı. Pencerenin görünür durumu kontrol edilerek ve terminalin olay satırlarında kısa kimlik gösterilerek kayıt tekrarlandı. Çalışma kimliğinin tamamı başlık satırında ve dosya adında korunuyor.

### Doğrulanan medya yöntemi

Yerelde `xvfb-run -a -s '-screen 0 1280x600x24 -nolisten tcp'` ve ayrı bir `dbus-run-session` ile boş ekran açıldı. Ptyxis, `GDK_BACKEND=x11` ve `GSETTINGS_BACKEND=memory` ile başlatıldı. Bu ekranda yalnızca yapay yürütücü görünüyordu. Yerel ekranın görünür olduğu `xwininfo` ile doğrulandı. Terminal çıktısı bittikten sonra PNG, başlangıç sırasında MP4 alındı. Aynı Xvfb oturumunda kullanılan yakalama komutları:

```bash
import -window root "$medya/$kimlik-test-sonu.png"
ffmpeg -nostdin -f x11grab -video_size 1280x600 -framerate 15 \
  -i "$DISPLAY" -t 5 -c:v libx264 -pix_fmt yuv420p "$medya/$kimlik-baslangic.mp4"
```

Gerçek çekimde süre ve aşama adı çalışma kaydına göre seçilir. Bu doğrulama, GNOME Wayland masaüstü kaydını kapsamıyor. Özel test dosyası ve ham kayıtlar Git dışında tutuldu. Yerelde görülen Codex giriş türüyle canlı hizmet erişimi, gerçek JSONL olayları ve başarıyla tamamlanan bir aday patch ileride yetkilendirilmiş denemede doğrulanacak.

## 2 Aralık 2026 · Otomatik medya üretimi

Ortak ekran, kayıt, envanter, karşılaştırma ve denetim bileşenleri [medya paketi sözleşmesinde](../../araclar/MEDYA-PAKETI.md) belgelendi. D001 yürütücüsü kaynak ve izin kontrollerinden sonra Xvfb ekranını açıyor. Video, ajan süreci başlamadan kayıt alıyor ve doğrulama ile sonuç ekranından sonra kapanıyor. Deney kimliği, grup, yapılandırılan model, ajan süresi ve gerçek olayların güvenli özetleri ekranla eşleşiyor.

İlk yapay açılışta Pillow'un `ImageTk` bileşeni sistem paketinde yoktu. Ekran resmi, mevcut Tk'nin PPM okuyucusuyla aktarılınca sistem paketi değiştirilmeden çalıştı. İki yapay pakette olay zamanları sıralı ve video süresi içindeydi. PNG'ler ile H.264 videoları 1920×1080 doğrulandı. İki paketin her birinde yedi PNG ve bir MP4, yapay karşılaştırmada iki PNG ve bunların JSON kaynak verisi oluştu. Ölçüm ve medya birim testlerinin yedisi geçti.

Kayıt yükü denetiminde 14 araç olayı üreten aynı yapay alt süreç beş kez kayıt açık, beş kez kayıt kapalı çalıştırıldı. Çiftlerde hangi kipin önce geldiği dönüşümlüydü. Başlatma ve sonlandırma ölçüm aralığının dışında tutuldu. Eşleştirilmiş süre farkları +2, −1, 0, −1 ve +2 ms. Ortanca fark 0 ms ve önceden belirlenen %5 yerel kontrol eşiğinin içinde. Bu ölçüm kısa yapay akış için. İki canlı pilot da kayıt açıkken yürütüldü.

Her grupta birer canlı pilot ayrı temiz kaynak kopyasında çalıştı. Kaynak, ortak görev, çalışma profili ve kabul testi özetleri eşleşti. Yalnızca optimize grubun ek talimatı vardı.

| Grup ve çalışma kimliği | Ajan süresi | Girdi / önbellekli girdi / çıktı | Toplam token | Video | PNG |
| --- | ---: | ---: | ---: | ---: | ---: |
| Standart · `D001-20261202T172113Z-standart-bfb8b92fcb5d` | 114,600 sn | 487.047 / 450.048 / 4.264 | 491.311 | 123,53 sn | 18 |
| Optimize · `D001-20261202T172345Z-optimize-3c52f8ae4009` | 109,169 sn | 317.109 / 278.656 / 4.231 | 321.340 | 118,07 sn | 15 |

İkisinde de 370 upstream test ve 13 bağımsız kabul testi geçti. Upstream paketinde dörder test atlandı. Aday değişikliklerinin dosya farkları ve `git diff --check` incelendi. Toplam token girdi ve çıktının toplamı. Her grupta tek gözlem olduğundan bu kayıtlar altyapı pilotu olarak tutuluyor.

Standart videonun 1.853, optimize videonun 1.771 karesi 1920×1080 H.264 ve 15 kare/s olarak doğrulandı. Videolar FFmpeg ile baştan sona çözümlendi. Başlangıç, orta ve sonuç video kareleri ile tüm PNG'ler görsel olarak incelendi. Standart envanterindeki 44 ve optimize envanterindeki 49 olay zaman sıralı ve video aralığında. Envanterlerde ve incelenen karelerde hesap, anahtar, özel test veya ham komut içeriği görülmedi. Kopyalanan yerel kimlik dosyaları süreç bitiminde kaldırıldı. Ham dosyalar yerelde tutuldu ve envanterin yayın durumu inceleme bekliyor olarak bırakıldı.

Karşılaştırma komutu iki pilot için bir PNG tablo, bir PNG grafik, bir kaynak veri JSON'u ve bir envanter üretti. Paket ve dosyalar yerel teslim listesinde tam yollarıyla tutuldu. SahneOps için yalnızca aktarım sözleşmesi belgelendi. D001'in asıl çalışma serisi başlatılmadı.
