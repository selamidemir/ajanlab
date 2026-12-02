# Ortak deney araçları

- `calisma.py` çalışma kimliği ve yerel dizinleri oluşturur. Yerel Git kaynağından sabit commit'i yeni bir depoya alır, HEAD'i ve temizliği doğrular. Kısa Türkçe olay özetlerini terminale yazar.
- `olcum.py` tek turlu süreçte ham standart çıktı ve hatayı ayrı dosyalara yazar. Süreyi, çıkış kodunu, turları, araç öğelerini ve token alanlarını ölçer. Zaman aşımında süreç grubunu durdurur.
- `test_olcum.py` örnek olaylar ve yerel alt süreçlerle ölçüm testlerini çalıştırır. AjanLab kökünden `python3 -m unittest -v araclar.test_olcum`.

Deneyin istemi, kaynak commit'i, profili, kabul ölçütleri ve deney giriş noktası ilgili deney dizininde tutulur. D001 kullanımı için [çalıştırma belgesine](../deneyler/D001-token-optimizasyonu/betikler/README.md) bakın.

Ortak kayıt ekranı, H.264 üretimi, envanter, karşılaştırma ve doğrulama için [medya paketi sözleşmesine](MEDYA-PAKETI.md) bakın. D001 giriş noktası ekranı olay özetleriyle besler. Medya paketini doğrulamak için `python3 -m unittest -v araclar.test_medya` kullanılabilir.
