csvkit projesindeki csvgrep aracına `--count` seçeneğini ekle.

Bu seçenek kullanıldığında mevcut filtreleme kurallarıyla seçilen veri satırlarının sayısı, tek bir ondalık tam sayı ve satır sonu olarak standart çıktıya yazılmalı. CSV başlığı veya satır içeriği yazılmamalı. Hiç eşleşme yoksa 0 yazılmalı ve işlem başarıyla sonlanmalı.

Mevcut eşleştirme seçenekleri (-m, -r, -f, -i ve -a), başlıksız CSV, dosyadan ve standart girdiden okuma ile uyumlu çalışmalı. --names ile birlikte kullanılırsa anlaşılır bir argüman hatası verilmeli. --count kullanılmadığında mevcut davranış değişmemeli.

İlgili otomatik testleri yaz, kullanıcı belgelerini ve gerekiyorsa man sayfasını güncelle. Mevcut ve yeni testleri çalıştır. Projenin kod ve dil kurallarına uy.
