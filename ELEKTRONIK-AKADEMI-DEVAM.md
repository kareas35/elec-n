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

## 29 Kasım 2026 — ESP32 uygulama projesi

- `devre_esp32_role_servo_lcd` çalışması `Projeler/esp32-role-servo-lcd/` altına uygulama projesi olarak eklendi.
- Galeri sayfası proje sayfası oldu; ana sayfadaki Uygulama Projeleri bölümüne kart eklendi.
- Şema/PCB/3B çıktıları, ERC=0 ve DRC=0 raporları, ESP32 kodu, Wokwi `diagram.json` ve internetsiz çalışan `simulasyon.html` birlikte kopyalandı.
- Kaynak: GPIO19 buton, GPIO23 röle (LOW aktif), GPIO18 servo, GPIO2 LED, GPIO21/22 I2C. Röle/servo/LCD harici 5 V, tüm GND'ler ortak.
- Blogger arşivi, eski yedekler, V1 dosyaları ve doğrulanmış 5 pinli Arduino projesi değiştirilmedi.

## 29 Kasım 2026 — Selamlaşma kararları ve sohbet geçişi

- Flip-flop SVG düzeltmesi yayın dalına `bbe56f5` ile aktarıldı. Canlı sayfa `b7bbe62` ile sürümlü SVG adresini kullanıyor. Şemada kondansatör +/−, transistör E/B/C, LED anot/katot, +9 V ve GND işaretleri gösteriliyor.
- Açık iş: Reis'in isteğiyle flip-flop PCB'sini asistan hazırlayacak. Önce fiziksel parça seçimi ve 9 V gerilim kontrolleri, ardından KiCad şeması ve PCB doğrulaması.
- Sohbet çok uzadığında kaptan Reis'e yeni sohbet açıp devam etmeyi hatırlatır. Geçmeden önce son commit, açık iş ve sıradaki adım bu dosyaya yazılır. Yeni sohbet ve OpenCode bu dosyadan devam eder.

## 29 Kasım 2026 — Ders aralıkları

- Selamlaşma standardı: satır yüksekliği 1,45–1,55; paragraf arası 8–12 px; başlık altı 10–14 px; bölüm arası 20–24 px.
- İlk uygulama flip-flop sayfasında: 16 px yazı, 1,5 satır yüksekliği, 8/10/20 px aralık. Kartların ve animasyonun iç boşluğu azaltıldı. Geliştirme `dffdd5e`, yayın `1bc59a7`. Eski derslerde değişiklik tek tek incelenecek.

## 29 Kasım 2026 — Blogger yayınlarında dikey boşluk

- `348.html` örneğindeki peş peşe boş Blogger blokları için ortak yayın betiği güncellendi. Her boş blok dizisinden bir boşluk korunur. Yayın HTML kaynakları ve içerik korundu. Geliştirme `ba15a3e`, yayın `f6d522b`.

## 29 Kasım 2026 — Flip-flop parça/güvenlik doğrulaması ve KiCad üretimi

- `dogrlama/PARCA-VE-GUVENLIK.md`, `dalga_bicimi.py/.csv/.png` eklendi. Seçim: BC547B TO-92 (1=C, 2=B, 3=E), 1N4148 ters B–E kelepçesi (katot baza, anot GND), 100 µF bipolar C1/C2, 100 nF C3, 330 Ω LED ve 10 kΩ baz dirençleri.
- Kritik kontrol: kelepçesiz baz ≈ −8,1 V, BC547B `V(BR)EBO=5 V` sınırını aşıyor; 1N4148 bazı ≈ −0,7 V'da sınırlıyor. Kelepçeli `t½=0,156 s`, `T=0,312 s`, `f≈3,2 Hz`. SimulIDE animasyonu kelepçesiz olduğu için daha yavaş; orijinal `.sim1` değiştirilmedi.
- KiCad 10 projesi (`flipflop_9v.kicad_pro/.sch/.pcb`) ve tek kaynaklı üretim betikleri eklendi. ERC=0, DRC=0 (şema eşleştirmesi açık), yönlendirici 22/22 bağlantı.
- Şema PDF/SVG/PNG, PCB SVG/PNG ve iki 3B render üretildi. `kicad/cikti/gerber/` içinde Gerber + Excellon drill + drill haritası + Gerber job + `flipflop_9v_GERBER.zip` + `FAB.txt` hazır.
- ESP32 projesi için de aynı fabrikasyon paketi üretildi: ERC=0, DRC=0, `esp32_role_servo_lcd_GERBER.zip` ve `FAB.txt`. Galeri sayfasına indirme bağlantıları eklendi.
- Ders sayfasındaki sıkı dikey boşluk standardı korundu; üretim bölümü aynı aralık kurallarına göre eklendi. Her iki proje sayfası ve README'ler üretim durumu, görseller ve güvenlik sınırıyla güncellendi. Yalnızca 9 V DC / harici 5 V; şebeke yok. Fiziksel güvenlik onayı yerine geçmez.

## 30 Aralık 2026 — Elektronik Asistan Web Sürümü canlı yayında

- Elektronik Asistan Web Sürümü (`index.html`) yayın dalına (`index.html`) `1cc1f66` commit'iyle eklendi ve GitHub Pages'te yayınlandı: https://kareas35.github.io/elec-n/elektronik-asistan/
- Ana sayfada (`https://kareas35.github.io/elec-n/`) üst menüye ("Ana Sayfa" yanına) "🤖 Elektronik Asistan" bağlantısı, hero alanında "Hesaplayıcılara Git" yanına yeşil buton ve tanıtım kartı eklendi. Mevcut dersler, projeler ve menü öğeleri korundu.
- Sayfa kalıcı tarayıcı hafızası kullanmaz; ziyaretçi kendi Gemini API anahtarıyla ve kendi kotasıyla giriş yapar, çıkışta projelerini `.html` olarak kendi bilgisayarına indirir ve oturum belleği sıfırlanır.
- Açık iş (değişmedi): Flip-flop 9 V DC fiziksel prototip ölçümleri ve fiziksel güvenlik onayı (tasarım/KiCad/Gerber paketi `8c839c3` ile yayında). Sohbet uzadığında "Reis, seyir defterini güncelleyip yeni sohbette devam edelim" kuralı geçerli.

## 30 Aralik 2026 — Elektronik Asistan web: "Bu bilgisayarda beni hatirla" eklendi

- Yayin dalina `b07f77a` commit'i ile islendi: https://kareas35.github.io/elec-n/elektronik-asistan/
- Giris ekranindaki "Bu bilgisayarda beni hatirla" kutusu varsayilan KAPALI; yalniz sahibi kendi PC'sinde isaretlerse API anahtarini o tarayiciya (`ea_web_owner_remember_v1`) kaydeder ve sonraki acilislarda anahtar sormadan iceri girer.
- Projeler/sohbetler yine hicbir yerde saklanmaz; kisisel programin anahtar/arşiv kayitlarina (`ea_gemini_api_key_v1`, `ea_saved_projects_v1`) dokunulmaz. Ziyaretciler kendi cihazlarinda yine kendi anahtarlarini girer.
- Cikis penceresine "Anahtari Silerek Cik", giris ekranina "Kayitli Anahtarla Hemen Gir" ve "Beni Unut" butonlari eklendi.

## 30 Aralik 2026 — Elektronik Asistan: "Failed to fetch" ag dayanikliligi eklendi

- Yayin dali `4d57977` commit'i ile guncellendi: https://kareas35.github.io/elec-n/elektronik-asistan/
- Neden: Kullanici arsivdeki drone projesini AI'ya sorarken "Failed to fetch" aldi. Tanida DNS/HTTPS/CORS ve temiz Chrome'un Google API'ye ulastigi, hatanin tek seferlik fetch kopmasinda aninda pes edilmesinden (yeniden deneme ve zaman asimi yoktu) kaynaklandigi dogrulandi.
- Cozum (hem kisisel Elektronik_Asistan.html hem web surumu): `fetchWithNetRetry` (ag kopmasinda 4 denemeye kadar otomatik yeniden deneme, 90 sn uretim / 25 sn model listesi zaman asimi, 400/403/404/429 HTTP hatalarinda bosuna tekrar yok), hata balonunda "🔄 Son Soruyu Tekrar Gonder" dugmesi (`retryLastAiMessage`, yazilan soruyu korur, aiHistory'yi kirletmez), "🩺 Ag Tanisi" dugmesi (`diagnoseAiNetwork`, Gemini API ile genel Google sunucusunu ayri ayri olcer).
- Testler: Tum mevcut regresyon testleri + yeni `test_ea_netretry.js` (6 senaryo, hem kisisel hem web) gecti.

## 30 Aralik 2026 — Elektronik Asistan: "Gorsel Ekle" (devre/semma/komponent fotografi) destegi

- Yayin dali `9d824a4` commit'i ile islendi: https://kareas35.github.io/elec-n/elektronik-asistan/
- Kullanici mevcut devre/sema/komponent fotografini ekleyip gelistirme onerisi almak istedi. Hem kisisel Elektronik_Asistan.html hem web surumune "📷 Gorsel Ekle" dugmesi, onizleme + kaldirma, Ctrl+V ekran goruntusu yapistirma ve sadece-gorselle gonderme eklendi.
- Gorsel FileReader + Image + canvas ile en fazla 1536px'e kucultulup JPEG (0.85) olarak `inlineData` ile gonderiliyor; yalnizca kullanicinin kendi Gemini API anahtariyla gider.
- Gorsel base64'u kalici hafizaya, indirilen arsive, .txt ciktisina ve `aiHistory`'ye YAZILMIYOR (aiHistory'de sadece metin notu tutulur). `retryLastAiMessage` gorseli de yeniden gonderir.
- Testler: Tum mevcut regresyonlar + yeni `test_ea_image.js` (hem kisisel hem web) + gercek Chrome uctan-uca canvas/JPEG testi (3200x2000 PNG -> ~22 KB JPEG, fetch taklitli, sifir dis istek) gecti.

## 30 Aralık 2026 — Elektronik Asistan web: üst bant ve meta Türkçe karakter düzeltmesi

- Search Console URL denetimi "Görünüm" çıktısında web üst bandında ve `<meta name="description">` içinde Türkçe harfler/emoji yerine düz `?` karakteri görüldü (eski PowerShell borusuyla yazım hatası). Kişisel HTML ve ana sayfa temizdi.
- `build_web_version.js` içindeki `webHeader`, `description` ve `og:description` metinleri temiz UTF-8 Türkçe/emoji ile düzeltildi; yeni Türkçe açıklamalarda "görsel analiz" de yer aldı.
- Tüm regresyon testleri (web A–J, canlı proje, kütüphane, otomatik model, gizlilik, ağ yeniden deneme, görsel) yeniden koşuldu ve geçti. Zip paketi yenilendi.
- Yayın commit'i: `c3e53eb` (dal: `index.html`, yalnız `elektronik-asistan/index.html`).

## 30 Aralık 2026 — Google Search Console kurulumu tamamlandı

- Mülk (`https://kareas35.github.io/elec-n/`) doğrulandı (Blogger/Google hesabı üzerinden; HTML meta etiketi gerekmedi). Ana sayfa zaten Google dizinindeydi.
- 28 Kas tarihli eski hatalı sitemap kaydı silinip `sitemap.xml` sıfırdan gönderildi -> **"Site haritası başarıyla gönderildi"** alındı (16 URL).
- `https://kareas35.github.io/elec-n/elektronik-asistan/` için URL Denetimi üzerinden **"Dizine eklenmesini istendi"** onayı alındı (öncelikli tarama kuyruğunda). Tekrar tekrar göndermenin faydası yok.
- Canlıda `sitemap.xml` (16 URL) ve `elec-n/robots.txt` HTTP 200 doğrulandı. Kök `https://kareas35.github.io/robots.txt` 404 (normal, engelleme değil; ayrı `kareas35.github.io` kullanıcı sitesi reposu yok).
- SEO meta/üst bant Türkçe düzeltmesi `c3e53eb` ile yayında.
- Sıradaki isteğe bağlı adım: Topluluk/YouTube tanıtım metinleri hazırlamak (Reis'ten YouTube kanal bilgisi, sahip olduğu platformlar/Blogger adresi ve öne çıkarılacak özellik beklenecek). Takip için Google'da `site:kareas35.github.io/elec-n` araması.

## 30 Aralık 2026 — Ana sayfaya Elektronik Asistan bağlantıları eklendi (dizinleme desteği)

- URL Denetimi `/elektronik-asistan/` için "Tarandı – şu anda dizine eklenmiş değil", "Yönlendiren sayfa: Hiç yönlendiren sayfa algılanmadı" ve "Site Haritaları: Geçici işleme hatası" gösteriyordu (son tarama sitemap düzeltmesinden 17 dk önceydi).
- Kontrolde canlı ana sayfada (`index.html`) Elektronik Asistan'a giden hiçbir `<a href>` olmadığı görüldü.
- Ana sayfadaki menüye (`Elektronik Asistan (AI)`) ve hero altına `.card` tasarımıyla tanıtım kartına `<a href="elektronik-asistan/">` eklendi ve yayınlandı (commit `79c9229`, dal `index.html`, yalnız kök `index.html` değişti).
- Sonraki adım: Google'ın ana sayfayı yeniden tarayıp linke tıklaması için ana sayfa URL denetiminden 1 kez dizine ekleme istenecek; harici link (Blogger/YouTube) eklenecek.

## 30 Aralık 2026 — Ana sayfa dizine ekleme isteği tamam + Yeni sohbet hafıza kurulumu

- Ana sayfa (`https://kareas35.github.io/elec-n/`) URL Denetimi sonucu: **"URL Google'da mevcut"** ve **"Dizine eklenmesi istendi → Sayfa dizine eklendi"** alındı. Artık ana sayfadaki yeni `Elektronik Asistan (AI)` linklerinin Google tarafından görülüp `/elektronik-asistan/` sayfasını dizine ekletmesi beklenecek (birkaç gün–2 hafta). Takip: Google'da `site:kareas35.github.io/elec-n` araması.
- Reis yeni sohbet açtığında asistanın onu tanımaması üzerine kalıcı OpenCode hafızası kuruldu:
  - `C:\\Users\\karea\\.config\\opencode\\AGENTS.md` (tüm klasörlerde Reis kimliği + seyir defterini otomatik okuma kuralı)
  - `C:\\SalonAsistan\\ElektronikAsistan\\AGENTS.md` (proje dosya yolları, yayın kuralları, testler, UTF-8 tuzağı, gizlilik kuralları)
  - `C:\\SalonAsistan\\yatirim_takip\\AGENTS.md` (bu çalışma alanında Elektronik konularında yönlendirme)
  - Yerel seyir defteri aynası: `C:\\SalonAsistan\\ElektronikAsistan\\ELEKTRONIK-AKADEMI-DEVAM.md` (bundan sonra her seyir defteri commit'inde bu yerel kopya da güncellenmeli!)
- Açık / sonraki isteğe bağlı işler:
  1. Google dizinini birkaç gün içinde `site:kareas35.github.io/elec-n` ile kontrol etmek.
  2. (İsteğe bağlı) Blogger bloguna Elektronik Asistan tanıtım yazısı + link koymak (dizinleme hızlandırıcı harici link).
  3. (İsteğe bağlı) Reis isterse YouTube / DonanımHaber / Technopat / Facebook için hazır tanıtım metinleri (Reis'ten platform/YouTube kanal bilgisi beklenecek).

## 30 Aralık 2026 — Blogger tanıtım yazısı yayınlandı + sohbet kapatma notu

- Reis, hazırlanan Elektronik Asistan tanıtım metnini Blogger'a HTML olarak yayınladı. Blog ana sayfa: https://16f84pic.blogspot.com/
- Yazının kalıcı linki: https://16f84pic.blogspot.com/2026/12/merhaba-elektronik-projeler-icin.html
- Yazıda iki hedef link var: https://kareas35.github.io/elec-n/elektronik-asistan/ ve https://kareas35.github.io/elec-n/
- Bu dış link, Google'ın /elektronik-asistan/ sayfasını daha hızlı fark etmesine yardımcı olabilir.
- Açık/isteğe bağlı işler değişmedi: birkaç gün içinde `site:kareas35.github.io/elec-n` ile dizin kontrolü; istenirse YouTube/DonanımHaber/Technopat/Facebook tanıtım metinleri. Flip-flop 9 V DC fiziksel prototip ölçümleri/güvenlik onayı hâlâ açık.
- Bu sohbet burada kapatıldı; yeni sohbette seyir defteri okunarak buradan devam edilecek.

## 30 Aralık 2026 - ASCII şema kaldırıldı, Gerçek Görsel SVG Bağlantı Şeması + API anahtar temizliği eklendi

- Reis, Elektronik Asistan ve Elektronik Akademi (web) cevaplarındaki "Bağlantı Şeması (Görsel ASCII Blok Şeması)" metin çiziminin kaldırılmasını, bağlantıları ve devrenin neye benzediğini gösteren gerçek görsel bir şema verilmesini istedi ("elektronik akademi de bu kodu vereceğine").
- Yapılanlar (kaynak: `C:\SalonAsistan\ElektronikAsistan\Elektronik_Asistan.html`, web çıktısı `build_web_version.js` ile üretildi):
  - `#aiAskSchematic` etiketi: "Pin-pin bağlantı tablosu ve görsel bağlantı şeması (SVG) ekle" olarak güncellendi.
  - `AI_SYSTEM_PROMPT` madde 3 ve `sendAiMessage` ek istemleri (schematic + görsel analiz): ASCII şema kesinlikle yasaklandı; yerine pin-pin tablo + ````semaskema` ... ```` JSON bloğu isteniyor (`title`, `subtitle`, `blocks[{id,label,sub,col,row,role}]`, `wires[{from,to,fromPin,toPin,label,type}]`, `notes[]`).
  - `formatAiMarkdown` artık `semaskema` (ve `devre-semasi`/`circuit`) bloklarını `parseSemaskemaBlock` + `buildCircuitDiagramSvg` ile gerçek, renkli SVG görsel şemaya dönüştürüyor: renk kodlu roller (power/control/driver/sensor/load), pin isim pill etiketleri, ok uçları, tel renk lejantı ve güvenlik notları. "⬇️ Şemayı SVG olarak indir" linki (data URI) ekleniyor.
  - A* otomatik kablo yönlendirme (`routeCircuitWiresAStar`, Hanan ızgara + engel kaçınma + viraj/yığılma maliyeti) ile teller blok kutularının içinden GEÇMİYOR. Çakışmasız tel etiketi yerleşimi ve pin sayısına göre blok boyutlandırma eklendi. Boşuna pin/header çakışmaları da giderildi.
  - Güvenlik: SVG metinleri `escAi` ile kaçışlanıyor (XSS testi PASS); bozuk JSON gelirse güvenli `<pre>` blokuna düşer (sondaki virgül toleransı var). Model ham ```svg kodu verirse `sanitizeRawSvgMarkup` ile script/on* attribute temizlenerek gösterilir. Normal kod blokları (`cpp`, `arduino`, `text` vb.) değişmedi.
  - Kayıtlı Projeler arşivine kaydedilen HTML (`it.html`) içinde SVG gömülü olduğundan arşivde görüntüleme ve HTML dışa aktarımında da görsel şema korunuyor.
  - API anahtarı kaynaklı "String contains non ISO-8859-1 code point" hatasına kalıcı çözüm: `cleanApiKey()` yalnızca `[A-Za-z0-9_-]` tutar (Türkçe karakter, boşluk, satır sonu, BOM, zero-width temizlenir); `getAiKey`, `persistAiKey`, `initAiPanel` ve web girişi (`build_web_version.js`) bunu kullanır. `sanitizeFetchHeaders` tüm istek başlıklarını ASCII güvenli hale getirir; `fetchWithNetRetry` `non ISO-8859-1`/`RequestInit` hatasında 4 kez boşuna denemez, `buildAiHeaderFailText` ile net Türkçe çözüm adımlarını gösterir.
  - `Kullanim_Kilavuzu.txt` güncellendi, `Elektronik_Asistan_Web_Paketi.zip` (yalnız `index.html`) yenilendi.
- Testler: Tüm eski regresyon testleri (test_ea, liveproject, library kişisel+web, auto, privacy, web A-J, netretry kişisel+web, image kişisel+web) + yeni `test_ea_circuit_svg.js` (kişisel+web) geçti. Geometri stres denetimi (`audit_svg_stress.js`): 8-blok/10-blok/auto-layout senaryolarında Bezier eğrisi örneklemesinde kutu içinden geçen tel=0, pin etiket çakışması=0, tel etiketi-blok ve tel etiketi-etiket çakışması=0, etiket yerleşimi %100, süre ~10-90 ms.
- Web yayın dosyası: `refs/heads/index.html` dalında yalnızca `elektronik-asistan/index.html` güncellendi (izole GIT_INDEX_FILE + commit-tree + force'suz push; `.git/index` ve working tree değişmedi).

## 30 Aralık 2026 - Web sürümü "Bu bilgisayarda beni hatırla" düzeltmesi (giriş ekranı artık gösterilmiyor, 403'te anahtar silinmiyor)

- Reis, ana sayfadaki (`https://kareas35.github.io/elec-n/` kök `index.html`, dal `index.html`) karttaki **"Elektronik Asistan'ı Aç →"** (`href="elektronik-asistan/"`) düğmesine tıkladığında yeni giriş ekranının gelmesinden şikayet etti. Seçeneklerden **"Web sürümü bu PC'de beni unutmasın"** seçeneğini seçti.
- Tespit edilen nedenler:
  - Otomatik giriş olsa bile `webDoLogin` model listesini doğrularken (`await fetchModelsListRaw`, 30 sn'ye kadar) `webLoginOverlay` açık kalıyor ve anahtar kutusunu / giriş formunu gösteriyordu.
  - Hatırlanan anahtarla otomatik girişte `403` dönerse kod "kesin anahtar hatası" sayıp `__webOwnerStore` kaydını **siliyordu** (oysa 403 çoğu zaman referrer/alan adı kısıtı, kota veya geçici yetki sorunudur). Elle girişte 403 de önceden hatırlanmış sağlam anahtarı siliyordu.
  - Sayfadan çıkışta (`pagehide`) `webLoginBusy` sıfırlanmadığı için devam eden eski giriş isteği yeni girişi kilitleyebiliyor; geç gelen eski cevap silinmiş oturumu geri açabiliyordu.
- Yapılan değişiklikler (`C:\Users\karea\AppData\Local\Temp\opencode\build_web_version.js` düzenlendi, kişisel `Elektronik_Asistan.html` değişmedi, `Web_Surumu\index.html` yeniden üretildi):
  - `webDoLogin({..., silentRestore: true})`: Hatırlanan kayıt varsa (`__webOwnerStore.read()`) ve URL'de `#cikis` yoksa giriş ekranı **hiç gösterilmeden** uygulama kabuğu anında açılıyor (`webAppShell` block, `webLoginOverlay` none), model listesi arka planda doğrulanıyor. Açılış IIFE, `pageshow` (bfcache) ve `ownerQuickLogin` bu modu kullanıyor.
  - `silentRestore` modunda yalnızca **HTTP 400** (kesin `API_KEY_INVALID`) hatırlanan kaydı siler ve giriş ekranına döner (`showWebLoginGate`). **403 / 429 / 503 / ağ kopması / zaman aşımı** durumlarında hatırlanan kayıt SİLİNMEZ (`unlockWebSessionWithWarning`) ve kullanıcı doğrudan içeri alınır; `aiStatus` uyarı yazar.
  - Elle girişte (normal buton) 400 davranışı korundu (reddedilir, bellek temizlenir); 403'te ise artık PC'de önceden hatırlanmış sağlam anahtar silinmiyor, giriş ekranında açıklayıcı mesaj gösteriliyor ve `webOwnerRememberBar` üzerinden tek tıkla kayıtlı anahtarla girilebiliyor.
  - `webLoginAttemptSeq` deneme numarası eklendi: `wipeWebSessionMemory` (pagehide/çıkış/bfcache) sayacı artırıp `webLoginBusy = false` yapıyor; eski devam eden isteğin geç gelen cevabı yok sayılıyor, yeni giriş kilitlenmiyor.
  - Arka plan doğrulaması biterken kullanıcı başka sekmeye geçtiyse sekme zorla `projects`'e çekilmiyor (`unlockWebSession(name, msg, { keepTab: true })`).
  - Giriş kutusundaki hatırlama etiketi ve açıklaması netleştirildi ("sonraki girişlerde giriş ekranı ve anahtar sormasın, doğrudan açılsın"). Ziyaretçi gizliliği korundu: kutu varsayılan KAPALI, opt-in olmadan kalıcı depoya yazma yok, kişisel programın `ea_gemini_api_key_v1` / `ea_saved_projects_v1` anahtarlarına hiç dokunulmuyor.
- Testler:
  - `test_ea_web.js` (A–J + yeni J7–J10: otomatik girişte 403/429/503/ağ kopmasında giriş ekranı hiç görünmemesi ve anahtarın korunması, elle girişte 403'ün kayıtlı anahtarı silmemesi, pagehide sonrası eski isteğin oturumu geri açamaması) geçti.
  - Gerçek tarayıcı E2E (`e2e_remember_browser.js`, başsız Edge + yerel HTTP sunucusu + gerçek tarayıcı localStorage'ı + simüle 403): PASS (`webLoginOverlay` display:none, `webAppShell` display:block, anahtar kaydı korundu).
  - Web regresyonları (privacy, library, netretry, image, circuit_svg) geçti. `Elektronik_Asistan_Web_Paketi.zip` yenilendi.
  - Yayın: `index.html` dalında yalnızca `elektronik-asistan/index.html` izole GIT_INDEX_FILE + commit-tree + force'suz push ile güncellendi; `.git/index` SHA256 ve çalışma ağacı değişmedi.

## 30 Aralık 2026 - 400 API_KEY_INVALID anahtar hatası tanısı ve akıllı anahtar ayıklama

- Reis web girişinde `Giriş başarısız: API anahtarı geçersiz (400)...` mesajı aldı. `400 API_KEY_INVALID` Google'ın anahtarın kendisini tanımadığını gösterir (Wi-Fi/kota değildir; kota=429, referrer kısıtı=403).
- Riskli bulgu: eski `cleanApiKey` yalnızca ASCII dışını siliyordu; `key=AIza...` veya `API Anahtarı: AIza...` gibi bir metin yapıştırılırsa `keyAIza...` / harfleri birleştirip Google'a bozuk anahtar gönderebiliyordu. Ayrıca çift yapıştırma (78 karakter) kontrolü yoktu.
- Yapılanlar (`Elektronik_Asistan.html` `cleanApiKey` + `geminiErrorMessage` ve `build_web_version.js` web girişi):
  - `cleanApiKey` artık zero-width/BOM temizledikten sonra metin içinde `/AIza[A-Za-z0-9_-]{15,}/` eşleşmesini arar; etiketli metinden gerçek anahtar parçasını ayıklar. Anahtar 45 karakterden uzunsa ve içinde ikinci bir `AIza` varsa (çift yapıştırma) ilk anahtarda keser. Eşleşme yoksa eski temizliğe düşer (geriye dönük uyumlu).
  - `geminiErrorMessage` 400 metni güncellendi: bunun internet/kota değil anahtar sorunu olduğunu, AI Studio'dan Kopyala düğmesiyle yeniden kopyalamayı veya listede yoksa `Create API key` ile yenisini oluşturmayı söylüyor.
  - Web girişinde `describeApiKeyShape` eklendi: 400 hatasında anahtar uzunluğunu ve son 4 hanesini gösterir; 39 karakter + `AIza` ile başlıyorsa "biçim doğru, anahtar Google'da silinmiş/yenilenmiş olabilir" der, değilse standart uzunluk uyarısı verir.
  - Giriş ekranındaki durum kutusunun hemen altına `https://aistudio.google.com/apikey` adresini yeni sekmede açan mavi `🔑 Google AI Studio'yu Aç` düğmesi eklendi.
  - Elle girişte 400 alınsa bile `__webOwnerStore` kaydı yalnızca hatalı anahtar hatırlanan kaydın kendisiyse temizlenir (elle yanlış anahtar denemek önceden kayıtlı anahtarı artık silmez).
- Testler: tüm regresyonlar (test_ea, liveproject, library, auto, privacy, web A–J + J7–J10, netretry, image, circuit_svg + yeni 6b akıllı anahtar ayıklama senaryoları) kişisel ve web için geçti. `Elektronik_Asistan_Web_Paketi.zip` yenilendi. Kişisel `Elektronik_Asistan.html` yalnızca yerelde güncellendi (genel repoya yüklenmedi).
