# Bağımsız kabul testleri

Paket, bu bilgisayarda Git tarafından yok sayılan `../ozel-testler/kabul.py` dosyasındadır. Çalıştırıcı yerel dosyayı [SHA-256 özetiyle](kabul.sha256) eşleştirir. Test dosyası ve ayrıntılı günlükler Git'e eklenmez. Yeni bilgisayarda test dosyası yetkili kişiden yerel olarak alınır.

Değerlendirme sürücüsü ajan alanının dışında çalışır. Test edilen csvgrep süreçleri Codex kiplerinde aynı dosya ve ağ kısıtlarıyla çalıştırılır. Testlerin içeriği, deney planı ve kayıt dizinleri sandbox tarafından okunamamalı. Bu sınır, model çağrısından önce yerel olarak sınanır.

Sabit kaynakta 13 denetimden 11'i yeni özellik bulunmadığı için başarısız, mevcut davranışı sınayan ikisi başarılıdır. [Yapay JSONL örneği](ornekler/codex-yapay.jsonl) paylaşılabilir test verisidir.
