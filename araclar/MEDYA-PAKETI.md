# AjanLab medya paketi

AjanLab deneyin ekranını, ölçümünü, doğrulamasını ve ham varlıklarını üretir. İleride SahneOps, incelenmiş paketleri senaryo, sahne planı, seslendirme, kurgu ve nihai video için kullanabilir. Bu akış SahneOps'a dosya göndermez.

## Yerel kayıt

- Bağımlılıklar Python 3 ve Tk, Pillow, DejaVu Sans, Xvfb, xauth, FFmpeg ve ffprobe. D001'de bunlar yürütücünün Python'una aittir. Deney ajanının sanal ortamına kurulmaz.
- `Kayit`, masaüstünden ayrı, TCP dinlemeyen bir Xvfb ekranı açar. Ekran 1920×1080 ve video H.264, 15 kare/s, yuv420p. Standart masaüstü, ses ve işaretçi yakalanmaz.
- Deney ana süreci yalnızca güvenli olay özetlerini bir kuyruğa bırakır. Başlatma, PNG render ve video sonlandırma zamanlayıcının dışındadır. Komut metni ve çıktısı, kod satırları, istem, hesap, dosya yolları, ham JSONL ve özel test ayrıntıları kayıt ekranına aktarılmaz. Ekran olay türünü, varsa komut çıkış kodunu veya değişen dosya sayısını gösterir.
- Başlangıç, doğrulama başlangıcı, her test paketinin bitişi ve sonuç için birer PNG yazılır. İlk sekiz tamamlanan komut ve ilk sekiz kod değişikliği de kareye alınır. Ek olaylar videoda ve envanter zaman çizelgesinde kalır. Kaydedilmiş ajan süresi ve token ölçümü yoksa ekran bunu belirtir.
- Medya durumu yürütücünün `olcum.json` kaydında ayrıca tutulur. `--medyasiz` kayıt yükü karşılaştırması içindir. Aynı deneyin iki grubunda aynı kip kullanılmalıdır.

## Dosya sözleşmesi

Her çalışma kopyasının `medya/` dizininde `envanter.json`, çalışma kimliğiyle adlandırılmış PNG'ler ve tek bir MP4 bulunur. `sema_surumu` mevcut yapıda `1`. `dosyalar[]` öğelerindeki yollar envanter dizinine görelidir. Her öğe çalışma kimliği, tür, açıklama, aşama, çözünürlük, süre, ilgili olay ve yayın uygunluğu taşır. Süresi ölçülmeyen PNG ve JSON için süre `null`.

`olaylar[]` önemli olayların UTC zamanını ve video başlangıcına göre saniye karşılığını taşır. Başlangıç, yerel video yakalama sürecinin açıldığı anı ifade eder. Video kodlayıcısının ilk örneklemesi ve ekranın yeniden çizimi nedeniyle kurgu yapılırken zaman damgası yakınındaki kareler incelenir. Ses üretilmez. Yayın uygunluğu başlangıçta `inceleme_bekliyor`. Eğitim veya video için kullanılacak varlıklar ayrıca gözden geçirilir.

Karşılaştırma paketi ayrı bir dizine yazılır. `kaynak-veri.json` tablonun ve grafiğin kullandığı çalışma kimliklerini, grup, süre, token ve test özetlerini taşır. Grafik, her ölçüm için mevcut değerlerin grup ortancasını ve örnek sayısını gösterir. Eksik veri `null` kalır. Yapay ve canlı çalışmaların birleştirilmesi reddedilir.

```bash
python3 -m araclar.medya_kontrol /yerel/kimlik/medya/envanter.json
python3 -m araclar.medya_karsilastir /yerel/karsilastirma \
  /yerel/standart/medya/envanter.json /yerel/optimize/medya/envanter.json
python3 -m araclar.medya_kontrol /yerel/karsilastirma/envanter.json
```

SahneOps'a aktarılacak paket, envanter, seçili PNG/MP4 ve varsa karşılaştırma kaynak verisini aynı göreli dosya düzeninde taşıyabilir. `ham-kayitlar/`, `ozel-testler/`, kimlik dosyaları ve adayın kaynak kopyası paket dışında tutulur.
