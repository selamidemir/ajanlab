# Deney planı

## Hazırlık

Kaynak commit sabit. Yerel bilgisayarda Python ve Codex sürümünü, bağımlılıkların tam sürümlerini, modeli, akıl yürütme seviyesini ve etkin araçları kaydedeceğiz. Başlangıç testleri geçmeden deneye başlamayacağız. Açık PR ve issue'larda aynı göreve hazır çözüm olup olmadığını da kontrol edeceğiz.

Her çalışma için AjanLab deposundan bağımsız, yeni bir kaynak kopyası ve yeni oturum kullanılacak. Kullanıcı düzeyindeki ajan talimatları, MCP ve skill ayarları iki grupta aynı olmalı. Ajanın deney planına, diğer çalışmalara, ölçümlere ve bağımsız testlere erişimi olmamalı. Kaynak proje dışında çözüm aramaya izin verilmeyecek. Bu sınırlar iki grup için de aynı olacak.

## İki grup arasındaki fark

Standart grupta csvkit'in kendi talimatları ve ortak deney koşullarındaki Codex çalışma şekli korunacak. Gereksiz talimat veya uzun çıktılar özellikle üretilmeyecek.

Optimize grupta aynı göreve ek olarak kısa çalışma kuralları kullanılacak: hedefli dosya arama, ihtiyaç kadar okuma, gerektiğinde kapsam genişletme, test ve log çıktılarının ölçülü kullanımı. Mevcut proje kuralları korunacak. Ayrıntılı hata bilgileri kaybedilmeyecek.

Bu ilk deney üç yöntemin birlikte etkisini araştırıyor. Her yöntemin ayrı ayrı katkısını ölçmeyecek.

## Çalıştırma ve ölçüm

Her grup beş kez çalıştırılacak. Sıra önceden belirlenip kaydedilecek; gruplar zaman etkisini azaltmak için dönüşümlü çalışacak. Her çalışma temiz kopyadan başlayacak, çözüm veya konuşma aktarılmayacak. Süre sınırı ve hata halinde izlenecek yol çalışmalardan önce sabitlenecek. Pilot sonuçlar asıl ölçümlere dahil edilmeyecek. [Çalışma ayarı](yapilandirmalar/calisma.toml) standartla başlayan dönüşümlü sırayı, ajan için 30 dakikayı ve test paketi başına 120 saniyeyi sabitler. Yarım kalan çalışmanın kayıtları korunur. Otomatik tekrar yapılmaz. Ayrı bir tekrar gerektiğinde yeni kimlik kullanılır ve önceki kimlik ile tekrar gerekçesi ilerleme kaydına yazılır.

Her çalışma için girdi tokenı, önbelleğe alınmış girdi tokenı, çıktı tokenı, toplam token (girdi + çıktı), süre, araç çağrıları, belirlenebildiği ölçüde okunan dosyalar, test sonuçları ve bitiş durumu kaydedilecek. Önbellek tokenları girdi tokenına zaten dahilse tekrar toplanmayacak. Codex JSON olaylarının alanları yerel sürümde kontrol edilecek; eksik değerler sıfır sayılmayacak.

Abonelik kotası, API maliyeti ve toplam token aynı ölçüm değildir. Fiyatlandırma doğrulanmadan parasal tasarruf hesaplanmayacak.

Başarısız çalışmalar çıkarılmayacak. Grup başına başarı oranı, tüm geçerli çalışmalardaki token tüketimi ve başarılı çalışmaların ayrı karşılaştırması; ortanca ve dağılım ile verilecek. Az sayıda tekrar ve tek görev nedeniyle sonuçlar tüm ajanlara genellenmeyecek.

## Doğrulama

Mevcut csvkit testleri, yeni özelliğin kabul şartları ve kod farkı bağımsız olarak incelenecek. Ajanların yazdığı testler bu değerlendirmeyi tek başına belirlemeyecek. Bağımsız testler çalışmalardan önce hazırlanıp sabitlenecek, deney sırasında ajanlara gösterilmeyecek.

## Ekran kayıtları

Kurulum ve başlangıç durumunu, iki grubun talimatlarını, çalışma sırasında anlamlı terminal görüntülerini, test sonuçlarını ve ölçüm tablosunu kaydedeceğiz. Ham kayıtlar ve özel testler yerel kalacak. Yayın için seçilen örnekler gerçek bir çalışmaya ait olacak; örneğin çalışma numarası raporda belirtilecek. Hesap, anahtar ve kişisel bilgiler kontrol edilmeden kayıtlar paylaşılmayacak.

Hangi aşamada ekran görüntüsü veya video alınacağı [ilerleme kaydındaki çekim planında](ilerleme.md#ekran-görüntüsü-ve-video) belirtiliyor. Ortak kayıt aracı, yapay doğrulama ve canlı pilotlarda ayrı bir Xvfb ekranından çalışma videosu ve aşama PNG'leri üretir. Bu çıkışlar çalışma kimliğiyle aynı medya envanterine bağlanır. Pilot karşılaştırma grafikleri altyapı doğrulamasıdır. Asıl deney sonuçları ayrı değerlendirilir. Senaryo, seslendirme ve kurgu SahneOps aşamasına aittir.
