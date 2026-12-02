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

Ayrıntılar: [deney planı](plan.md), [görev](istemler/gorev.md), [deney ayarları](deney.yaml).

## Durum

- [x] Kaynak proje ve başlangıç commit'i seçildi.
- [x] Görev ve deney planı hazırlandı.
- [ ] Yerel kurulum ve bağımlılıkların sabitlenmesi.
- [ ] Mevcut testlerin ve bağımsız doğrulama testlerinin kontrolü.
- [ ] Ölçüm betiği ve deneme çalışması.
- [ ] Asıl deneyler ve ekran kayıtları.
- [ ] Sonuçların değerlendirilmesi ve video.

Henüz deney yapılmadı. Bu nedenle paylaşabileceğimiz bir ölçüm sonucu yok.
