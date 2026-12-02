# D001 - Yapay zeka ajanlarında token tasarrufu

Aynı görevi iki ajana verdiğimizde ikisi de aynı miktarda token harcamıyor. Peki çalışma şeklini değiştirerek daha az token harcamalarını sağlayabilir miyiz? Daha az token harcayan ajan aynı işi yapabilecek mi?

Bu deneyde bu sorulara cevap arayacağız.

## Üzerinde çalışacağımız proje

[csvkit](https://github.com/wireservice/csvkit), Python ile geliştirilmiş, CSV dosyaları üzerinde işlem yapmak için kullanılan bir araçlar topluluğu. İçerisindeki csvgrep aracı ile belirli şartlara uyan satırları bulabiliyoruz.

Mesela elimizde aşağıdaki gibi bir dosya olduğunu düşünelim.

```csv
name,status
Ahmet,active
Mehmet,inactive
Ayse,active
```

```sh
csvgrep -c status -r '^active$' users.csv
```

Bu komut eşleşen satırları başlık ile birlikte verir. Biz csvgrep aracına --count parametresi ekleteceğiz. Aynı komuta --count eklendiğinde sadece 2 yazmasını istiyoruz.

Kullanacağımız [kaynak commit](https://github.com/wireservice/csvkit/commit/43d09bf1f39382bc2d66c4f892c9814901179ff8) üzerinde --count seçeneği bulunmuyor. Kaynak kodlar bu depoya kopyalanmayacak.

## Deneyi nasıl yapacağız?

Bir ajanı normal çalışma şartlarında, diğerini token tüketimini azaltmaya yönelik kurallarla çalıştıracağız. Model, görev, kaynak kod, araçlar ve akıl yürütme seviyesi aynı olacak. Her grup için beş çalışma planlıyoruz.

Ajanların yaptığı değişiklikleri kendi yazdıkları testlerin yanı sıra bağımsız testlerle de kontrol edeceğiz. Bir ajanın az token harcaması, istenen işi yapamadıysa tek başına bir anlam ifade etmeyecek.

[Deney planı](plan.md) · [Görev](istemler/gorev.md) · [Deney ayarları](deney.yaml) · [Yerel hazırlık ve ilerleme kaydı](ilerleme.md)

## Durum

- [x] Kaynak proje ve başlangıç commit'i seçildi.
- [x] Görev ve deney planı hazırlandı.
- [x] Yerel kurulum ve bağımlılıkların sabitlenmesi.
- [x] Mevcut testlerin, `--count` durumunun ve kaynak projedeki hazır seçeneklerin kontrolü.
- [x] Codex JSONL şemasının ve ekran kaydı aşamalarının ön kontrolü.
- [x] Bağımsız doğrulama testlerinin hazırlanması ve sabit kaynakta kontrolü.
- [x] Eşit çalışma profilleri, temiz başlangıç, terminal görünümü ve yapay JSONL ölçümünün doğrulanması.
- [x] Ortak 1080p kayıt, medya envanteri ve yapay karşılaştırma doğrulaması.
- [x] Standart ve optimize gruplarında birer canlı pilot ve medya paketi doğrulaması.
- [ ] Asıl deneyler ve ekran kayıtları.
- [ ] Sonuçların değerlendirilmesi ve video.

İki pilot, kayıt ve ölçüm altyapısını doğrulamak için kullanıldı. Asıl deney serisi henüz başlamadı.
