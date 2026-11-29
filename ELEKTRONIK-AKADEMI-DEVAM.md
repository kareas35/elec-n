# Elektronik Akademi - Seyir Defteri

## GitHub
Repo: kareas35/elec-n
Gelistirme: elektronik-akademi-v3.8-multistep
Yayin: index.html
Canli site: https://kareas35.github.io/elec-n/

## 28 Kasim 2026 - Son durum
- Optokuplorlu 4 kanalli, 5 pinli role projesi yayinda.
- PC817 + BC547 devresi, KiCad ve gorseller eklendi.
- Manuel role kontrolleri canli sitede test edildi.
- Simulasyon duzeltmesi: 328b429.
- Google SEO aciklamasi ve sitemap.xml yayinlandi.
- Google Search Console sahipligi dogrulandi.
- Site haritasi gonderildi; ilk durum Getirilemedi.
- Sitemap tarayicida acildi; Google sonucu takip edilecek.

## 28 Kasım 2026 — Flip-flop şema kontrolü

- Dalın doğrulanan başlangıç commit'i `b9e2db5`. Röle güvenliği commit'i `1fd89b6` bu commit'in atası.
- Flip-flop eğitim sayfasının kavramsal SVG'si SimulIDE dosyasındaki sekiz ağ esas alınarak düzeltildi. LED yönleri, NPN uçları ve çapraz kondansatör bağlantıları gösteriliyor. Orijinal SimulIDE kaynağı korundu.
- Bir sonraki adım fiziksel prototip için NPN parça ve kılıf seçimi, 9 V'ta ters B–E gerilimi ve kondansatör uçlarındaki gerilim dalga biçiminin doğrulanması. Sonrasında KiCad şema ve ERC, yerleşim ve DRC. Üretim dosyası hazırlığı bu kontrollerden sonra.
- Röleye geri dönüldüğünde ULN2003A `PCB-V2` taslağında J1-1 bakır ağına bağlı değil, ancak fiziksel soket altı pinli. J2-1 +5 V, J2-2 GND. Kontak yolları 0,5 mm. Optokuplörlü ayrı tasarımda J1 beş pinli, J2 tek röle besleme girişi ve GND_A/GND_B ayrı ağlar. Kontak yolları 0,25 mm. PC817 CTR sınıfı ve BC547 baz akımı, dört kanal açıkken bobin gerilimi ve giriş koruması fiziksel onaydan önce incelenecek. 230 V kapsam dışı.

## Siradaki proje
SimulIDE ile tasarlanan flip-flop devresi.
Eğitim sayfası ve animasyon geliştirme dalında hazır. Sonraki adım fiziksel devre ve KiCad doğrulaması.
Orijinal SimulIDE dosyasini koru.

## Yayin kurallari
- Dersler kompakt ve okunabilir olacak.
- Gereksiz paragraf ve satir boslugu olmayacak.
- V1, Blogger arsivi, Gerber ve yedekler korunacak.
- PCB fiziksel guvenlik onayi olmadan satilmayacak.
- Her oturum sonunda bu dosya guncellenecek.

## Is hedefi
Once ziyaretci ve geri bildirim.
Sonra dusuk maliyetli gelir denemesi.
Ilk 1 TL ugur parasi olarak saklanacak.

## 29 Kasım 2026 — Windows checkout düzeltmesi

- Windows ile uyumsuz dosya adı hem geliştirme dalından (`2458b70`) hem varsayılan yayın dalı `index.html` üzerinden (`6d6fa4f`) kaldırıldı.
