# 220 V / 30 W Havya — Arduino Uno Isı Kontrolü

Havyanın gücünü bir TRIAC ile kırparak uç sıcaklığını ayarlanabilir hale getiren deneysel proje.
Kart, **Arduino Uno R3** + **MOC3063 sıfır geçiş optotriyaki** + **BTA16-600B** üzerine kuruludur.
Varsayılan çalışma **açık çevrim güç yüzdesi**dir; uç izole/topraklıysa **K tipi termokupl + MAX6675**
ile kapalı çevrim PID kullanılabilir.

> ⚠ **220 V ölümcüldür.** Bu tasarım eğitim/deney amaçlıdır; CE/UL sertifikası yoktur.
> Şebeke tarafı kapalı, topraklı bir kutuya alınmadan ve seri lamba/RCD ile test edilmeden fişe takmayın.

| | |
|---|---|
| Havya | 30 W, 220 V AC, 2 telli (topraksız olabilir) |
| Anahtarlama | BTA16-600B, 1 s burst penceresi, %1 çözünürlük |
| Tetikleme | MOC3063, sıfır geçişte; DC bileşen ve anahtarlama gürültüsü yok |
| Beyin | Arduino Uno R3 (ATmega328P, 16 MHz) |
| Besleme | HLK-PM01 5 V / 0,6 A → Uno **5V** pini (VIN değil) |
| Arayüz | 0,96" SSD1306 OLED, EC11 enkoder, aktif buzzer, durum LED'i |
| Ölçüm (opsiyonel) | MAX6675 + K tipi termokupl, SPI |
| Kart | 150 × 100 mm, 2 katman; Uno kartın üzerinde değil, 14 telli şeritle bağlı |
| Simülasyon | `sim/sim_havya.py` (Python) + `sim/simulasyon.html` (tarayıcıda interaktif) |

## Neden faz kırpma değil de burst-fire?

30 W rezistansın termal zaman sabiti ~2 dakikadır. Her yarım dalgada tetikleme açısını kaydırmak
(faz kontrolü) gereksiz EMI, harmonik ve filtreleme getirir. Bunun yerine 1 s'lik pencerede
**%1 = 1 yarım dalga** olacak şekilde tam dalgalar hâlinde anahtarlama yapılır:

- 50 Hz şebekede 1 s = 100 yarım dalga → %1 çözünürlük.
- MOC3063 sıfır geçişte tetiklediği için TRIAC her zaman akım sıfırından geçer.
- DC bileşen oluşmaz; trafo/rezistans üzerinde gerilim darbesi birikmez.
- Snubber (100 Ω + 100 nF X2) endüktif kablolama ve dV/dt için yedektir.

## Blok şema

```text
220 V ~ ── F1 250 mA ── RV1 ──┬── HLK-PM01 ── 5 V ── D1 ── Uno 5V
                              │                              │
                              └── L_F ── MT2 [BTA16] MT1 ── J2_L ── HAVYA ── N
                                            │  │
                         MOC3063 pin 6 ─────┘  │
                         MOC3063 pin 4 ── R2 360R ── GATE
                                                │
                                           R4 1k ── J2_L
```

- **L** hattı sigorta + varistörden geçtikten sonra (`L_F`) TRIAC'ın **MT2** ucuna gider; TRIAC'ın
  **MT1** ucu havyanın bir ucudur (`J2_L`), havyanın diğer ucu **N**'dir. TRIAC kapalıyken havya
  L'den ayrılmış olur (snubber üzerinden yalnızca çok küçük kaçak kalır). Yine de iki telli fişte
  L/N yer değiştirebildiği için havya gövdesine dokunmadan önce fişi çekin.
- HLK-PM01 şebekeden izole 5 V üretir; çıkışı D1 (1N5819) üzerinden Uno'nun 5V pinine gider.
  USB takılıyken HLK yüksüz kalır. **Programlama sırasında 220 V fişini çekin.**
- Uno'nun VIN'i kullanılmaz; 5V pinine 5 V vermek onboard regülatörü devre dışı bırakır.
- D0/D1 seri port için boş bırakılır; USB ile aynı anda kullanılabilir.

## Uno R3 pin haritası

| Pin | Görev | Not |
|---|---|---|
| D2 | Enkoder CLK (A) | INPUT_PULLUP, 4 geçiş = 1 tık |
| D3 | Enkoder DT (B) | INPUT_PULLUP |
| D4 | Enkoder SW | Kısa basış: mod, uzun basış: EEPROM'a kaydet |
| D5 | MOC3063 LED | R1 330 Ω, ~10 mA |
| D6 | Buzzer | Aktif 5 V |
| D7 | Durum LED'i | 330 Ω |
| D10 | MAX6675 CS | SPI |
| D12 | MAX6675 SO | SPI MISO |
| D13 | MAX6675 SCK | SPI clock (onboard LED de burada) |
| A4 | OLED SDA | I2C 400 kHz |
| A5 | OLED SCL | I2C |
| 5V | HLK-PM01 +5 V | D1 üzerinden |
| GND | Ortak 0 V | OLED, enkoder, MAX6675, HLK, Uno |
| D0/D1 | Boş | USB seri haberleşme |
| D8, D9, D11, A0–A3 | Boş | İleride NTC / buzzer PWM / kart ucu |

## Çalışma modları

### 1) Açık çevrim (varsayılan, termokupl gerekmez)

Enkoder ile %0–100 arası güç seçilir. Ekranda hedef yüzde ve anlık çıkış görünür.
Aşağıdaki kalibrasyon tablosu, modeldeki 30 W havyanın kararlı hâl sıcaklıklarıdır; **gerçek havyanızda
ölçmeden bu değerlere güvenmeyin.**

| Hedef | Güç | Kararlı hâl |
|---:|---:|---:|
| 150 °C | %32 | 150 °C |
| 200 °C | %44,8 | 200 °C |
| 250 °C | %57,7 | 250 °C |
| 300 °C | %70,5 | 300 °C |
| 320 °C | %75,6 | 320 °C |
| 350 °C | %83,3 | 350 °C |
| 380 °C | %91,0 | 380 °C |
| 400 °C | %96,1 | 400 °C |

Kalibrasyon: havayı sabit %50 güçte 10 dakika ısıtın, uç sıcaklığını tip termometresi/termokupl ile
kaydedin; aynı işlemi %75 ve %100 için tekrarlayın. Doğrusal interpolasyonla kendi tablonuzu çıkarın.

### 2) Kapalı çevrim PID (yalnızca izole/topraklı uçta)

MAX6675 varsa kısa basışla PID moduna geçilir. Hedef 100–420 °C arasındadır. Modelde
**Kp = 0,30 · Ki = 0,003 · Kd = 0** (PI), türev filtresi 2 s; 320 °C hedefte aşım yok,
±%2 banda yerleşme 187 s, kararlı hâlde ~%76 güç. 1 s burst penceresi türev terimini gürültüyle
büyüttüğü için Kd varsayılan olarak kapalıdır (gerekirse 0,5'e kadar açılabilir). Gerçek havyada
uç kütlesi, sensör konumu ve kayıplar değişeceği için bu değerler başlangıç noktasıdır.

**Termokuplu ancak şu şartlarda bağlayın:** havyanın rezistansı ile uç arasında galvanik izolasyon
varsa **ve** uç PE'ye bağlıysa. Ucun gövdeye/şebekeye kaçak yaptığı bir havyada termokupl, MAX6675 ve
Uno üzerinden şebeke gerilimi taşır. Emin değilseniz termokuplu hiç bağlamayın; açık çevrim kullanın.

**Termokuplun uca bağlanması** ayrı bir belgede adım adım anlatılır: [`TERMOKUPL.md`](TERMOKUPL.md)
ve `termokupl_montaj.png`. Özet:

1. **Ölç:** fiş çekikken uç ↔ L/N **OL**, uç ↔ ısıtıcı **≥ 100 MΩ**, uç ↔ PE **0 Ω**. Üçü de
   tamamsa devam; değilse termokupl yok.
2. **Boncuk:** ucun tabanındaki paslanmaz kılıfın altına yaylı kelepçe ile bastırın (ilk deneme).
   Alternatif: 1,6 mm delik + setskur veya 1200 °C seramik yapıştırıcı. Boncuk ısıtıcı sargısına
   değil, **ucun kendisine** temas etmeli.
3. **Kablo:** K tipi bükümlü çift, 200 °C fiberglas kılıf içinde; 220 V kablosundan ayrı,
   tutamakta gerilme boşaltmalı. Ekran varsa yalnız MAX6675 GND'sinde.
4. **Bağla:** MAX6675 VCC **5 V**, GND **sinyal GND**, SCK **D13**, CS **D10**, SO **D12**;
   K tipi **+ sarı**, **− kırmızı**.
5. **Kalibre:** 300 °C'de uç sıcaklığını dış termometreyle ölç; sapma = gerçek − ekran. Hedefi sapma
   kadar kaydır veya koda `TC_OFFSET_C` ekle. Tipik montaj sapması 5–30 °C'dir.

![Termokupl montajı: üç yöntem, MAX6675 bağlantısı, izolasyon ölçümü ve kalibrasyon](termokupl_montaj.png)

## Kullanım

| İşlem | Sonuç |
|---|---|
| Enkoderi yavaş çevir | Güç modunda %1, sıcaklık modunda 5 °C adım |
| Enkoderi hızlı çevir | Güçte %5, sıcaklıkta 25 °C adım |
| Kısa basış | Güç ↔ PID (termokupl yoksa geçiş yapmaz) |
| 0,9 s basılı tut | Ayarları EEPROM'a yaz, çift bip |
| 30 dk dokunma | Uyku: çıkış kapalı, ekranda UYKU |
| Hata | Çıkış kapalı, LED hızlı yanıp söner, uzun bip |

Hata kodları: `HATA TC` (termokupl açık/kopuk veya 60 s'de 10 °C yükselmeme), `ASIRI SICAK`
(>420 °C; 350 °C altına inince temizlenir). Her iki durumda da TRIAC kapalıdır.

## PCB ve montaj

- Kart **150 × 100 mm**; Uno kartın üzerine oturmaz. J6 (2×7) üzerinden 14 telli şerit kablo ile
  bağlanır; pin adları J6'nın içine basılmıştır.
- Şebeke bölgesi ile düşük gerilim bölgesi arasında **~2 mm freze yalıtım yuvası** ve en az
  **6 mm yüzey yalıtım mesafesi** vardır. Kart üzerinde 220 V taşıyan yollar kalın ve kısa tutulur.
- TRIAC, HLK-PM01, sigorta ve klemensler şebeke tarafındadır; OLED/enkoder/MAX6675 düşük gerilim
  tarafındadır. Topraklama (PE) yalnızca kutuya ve varsa havyanın toprak iletkenine gider; sinyal
  GND'si PE'ye **bağlanmaz** (tek nokta değil, tamamen ayrı).
- Görseller: `pcb/pcb_ust.png` (üstten yerleşim + net etiketleri), `pcb/pcb_monte.png` (aynı
  yerleşime gerçek parçaların çizildiği montaj görünümü), `pcb/baglanti.png`
  (Uno, HLK, TRIAC, havya, OLED ve enkoder bağlantıları), `termokupl_montaj.png` (uca termokupl
  bağlama yöntemleri, MAX6675 bağlantısı, izolasyon ölçümü ve kalibrasyon).
- Üretim dosyası (Gerber) bu projede yoktur; görsel yerleşim ve şema elle çizilmiştir.
  PCB'yi bastırmadan önce kendi DRC/creepage kontrolünüzü yapın.

## İlk enerji verme (sıra önemli)

1. **Yalnızca USB ile** (220 V fişi çekili) kartı besleyin; OLED, enkoder ve 5 V rayını kontrol edin.
2. Multimetre ile L–N, L–PE ve N–PE arasını ölçün: kısa devre olmamalı; PE ile sinyal GND'si
   arasında direnç okunmamalı.
3. Havya yerine **60–100 W ampul** bağlayın; seri lamba/RCD ile ilk denemeyi yapın. %10 güçte
   ampulun kısık yandığını, %100'de tam yandığını görün.
4. Havya bağlıyken açık çevrimde %10 ile başlayın; 1–2 dakikada ısındığını doğrulayın.
5. Kutu kapalı ve topraklıyken, kablo rakorları takılıyken son testi yapın.
6. Termokuplu en son ekleyin; PID modunda hedefi 150 °C'ye alıp ölçümün makul olduğunu görün.

## Maliyet (yaklaşık, 2026 TR)

| Grup | TL |
|---|---:|
| Arduino Uno R3 klon + USB | 260 |
| TRIAC + optotriak + pasifler + sigorta/MOV | 145 |
| HLK-PM01 + giriş sigortası/filtre/kordon | 165 |
| OLED + enkoder + buzzer + LED | 110 |
| MAX6675 + K tipi termokupl (opsiyonel) | 150 |
| Kutu, klemens, kablo, işçilik | 140 |
| PCB (150 × 100, 2 katman) | 60 |
| **Toplam (termokuplsuz)** | **880** |
| **Toplam (termokupl dahil)** | **1030** |

Kalem kalem liste: [`bom.csv`](bom.csv). Fiyatlar tek adet, perakende ve kargo hariçtir.

## Dosyalar

| Dosya | İçerik |
|---|---|
| `sema.svg` / `sema.png` | 7 panelli şema: güç, besleme, Uno, TRIAC, OLED, termokupl, maliyet |
| `sema_uret.py` | Şemayı SVG olarak üretir (metin çakışması kontrolü dahil) |
| `svg2png.py` | SVG → PNG (Chrome headless, UTF-8 gömülü) |
| `pcb/pcb_ust.png` | PCB üstten yerleşim, net etiketleri, yalıtım yuvası |
| `pcb/pcb_monte.png` | Aynı yerleşime gerçek parçaların çizildiği temsilî montaj render'ı + malzeme listesi |
| `pcb/baglanti.png` | Sistem bağlantı/bağlama şeması |
| `pcb/pcb_yerlesim.py` | PCB ve bağlantı görsellerini üretir; `--check` metin çakışması raporu |
| `pcb/pcb_monte.py` | Gerçek malzeme montaj görünümünü üretir; `--check` etiket çakışması raporu |
| `TERMOKUPL.md` | Termokuplun uca bağlanması: izolasyon ölçümü, üç montaj yöntemi, kablolama, MAX6675, kalibrasyon, sorun giderme |
| `termokupl_montaj.png` | Termokupl montaj/bağlantı/ölçüm/kalibrasyon görseli |
| `termokupl_ciz.py` | `termokupl_montaj.png` üretir; `--check` etiket çakışması raporu |
| `sim/sim_havya.py` | İki düğümlü termal model, PID, kalibrasyon; PNG + `sonuc.json` |
| `sim/simulasyon.html` | Tarayıcıda interaktif simülasyon (kaydırıcı, mod, PID, burst dalgası) |
| `sim/cikti/` | Simülasyon çıktıları |
| `yazilim/havya_kontrol.ino` | Uno firmware'i (OLED, enkoder, burst, PID, EEPROM, watchdog) |
| `bom.csv` | Malzeme listesi |
| `gorsel/index.html` | Galeri: tüm görseller, tablolar, güvenlik ve simülasyon bağlantısı |
| `KONU_NOTU.md` | Kısa proje notu / karar günlüğü |

## Simülasyonu çalıştırma

```powershell
# İnteraktif simülasyon: tarayıcıda dosyayı açın
start sim\simulasyon.html

# Python modeli ve grafikler
python sim\sim_havya.py
```

İnteraktif sayfada mod (güç/PID), hedef, ortam sıcaklığı, simülasyon hızı ve PID kazançları
değiştirilebilir. Grafikler: uç sıcaklığı, çıktı gücü, 1 s burst penceresi ve havya görünümü.
Sayfa tek dosyadır, ağ bağlantısı gerektirmez.

## Görselleri ve şemayı yeniden üretme

```powershell
python sema_uret.py                 # sema.svg (metin kontrolü ile)
python svg2png.py                   # sema.png
python pcb\pcb_yerlesim.py --check  # pcb_ust.png + baglanti.png + çakışma raporu
python pcb\pcb_monte.py --check      # pcb_monte.png + etiket çakışma raporu
python termokupl_ciz.py --check     # termokupl_montaj.png + etiket çakışma raporu
python sim\sim_havya.py             # sim/cikti/*.png + sonuc.json
arduino-cli compile --fqbn arduino:avr:uno yazilim\havya_kontrol.ino
```

Derleme sonucu (Arduino AVR 1.8.8): **21.584 bayt (%66) flash, 717 bayt (%35) RAM**.
Gerekli kütüphaneler: Adafruit SSD1306 2.5.18, Adafruit GFX 2.0.1, Adafruit BusIO.

## Doğrulama özeti

- Şema: 1920 × 1200, 221 metin, **0 çakışma / 0 taşma**.
- PCB: 115 metin, **0 çakışma**; bağlantı görseli: 56 metin, **0 çakışma**.
- Montaj render'ı: 2584 × 1425, 90 etiket, **0 çakışma**; BOM'daki tüm parçalar yerleşim noktalarında.
- Termokupl görseli: 2584 × 1710, 87 etiket, **0 çakışma**; üç montaj yöntemi + MAX6675 bağlantısı.
- Firmware: `arduino:avr:uno` için hatasız derleme.
- Model: 320 °C PI kontrolü, aşım ≈ 0 °C, ±%2 bant yerleşme 187 s; kalibrasyon tablosu `sonuc.json`.
- İnteraktif simülasyon: tarayıcı konsolunda hata yok; güç ve PID modları, burst penceresi ve
  göstergeler çalışıyor.

## Kalite değerlendirmesi — kabul edilebilir mi?

**Kısa hüküm: hobi/atölye kullanımı için şartlı evet; profesyonel/üretim için hayır.**

- **Açık çevrim (% güç)** bir sıcaklık kontrolü değildir: şebeke %5 değişince uç sıcaklığı
  ±20–30 °C kayar, ortam 10 °C soğursa uç ~10 °C düşer. Bu mod yalnızca güç ayarıdır.
- **Kapalı çevrim (K tipi + PI)** boncuğu düzgün sabitler; ama boncuk uç tabanında olduğu için
  ekrandaki değer ile lehim yüzeyi arasında **10–30 °C** fark kalır. **Kararlılık ≠ doğruluk:**
  kalibrasyon yapılmazsa "çok stabil ama yanlış" bir istasyon olur.

| Ölçüt | Bu istasyon (beklenen) | Giriş seviyesi ticari | Sonuç |
|---|---|---|---|
| Boşta kararlılık | ±2–5 °C | ±1–2 °C | Hobi için kabul, sınırda |
| Setpoint doğruluğu | Kalibrasyonsuz 10–30 °C; kalibreli ±5 °C | ±2–5 °C | **Kalibrasyon zorunlu** |
| Küçük THT eklemde düşme | 10–30 °C | 5–10 °C | Kabul edilebilir |
| Büyük pad / ground plane | 50–100+ °C, %100'de bile zorlanır | 10–20 °C | **Yetersiz** |
| Toparlanma | 20–60 s | 2–5 s | **Zayıf** |
| Isınma (25 → 320 °C) | 2–4 dk | 30–60 s | Hobi için sorun değil |
| Yüksek sıcaklık marjı | 380 °C'de %9 | Bol | Düşük şebekede riskli |
| Tekrarlanabilirlik | Her uç değişiminde kalibrasyon | Fabrika | Zayıf |
| Güvenlik | PE + RCD + izolasyon ölçümü şartıyla | Sertifikalı | **Deneysel**; CE/UL yok |

Modelden çıkan sayılar: 320 °C'de güç ihtiyacı **%76** (7,3 W marj), 380 °C'de **%91** (2,7 W).
%1 güç adımı 0,3 W → kararlı hâlde **≈3,9 °C** kuantalama. 220 → 207 V'ta cihaz 380 °C'ye çıkamaz
(tavan ≈370 °C). Modelde yerleşme 187 s; gerçekte sensör gecikmesiyle **2–4 dk**.

**Kabul için üç ölçüm** (dış termometre/termokupl ile):

1. **Boşta kararlılık:** 320 °C'de 10 dk bekle; max−min **≤ 5 °C**.
2. **Doğruluk:** 250 / 320 / 380 °C'de sapma **≤ ±10 °C** (kalibrasyon sonrası).
3. **Yük:** 10 × 10 mm, 1,5 mm² bakır plakaya 3 s lehim; düşme **≤ 40 °C**, **60 s** içinde dönüş.

**Kaliteyi yükseltecek değişiklikler (etki sırasıyla):**

1. 50–65 W ısıtıcı (veya 24 V DC kalem) — toparlanma ve tavan marjı.
2. Boncuğu uç yüzeyine yaklaştırmak (seramik yapıştırma / ince uç tipi TC).
3. Pencereyi 1 s → 100 ms veya faz kontrolü — kuantalama ve burst ripple'ı.
4. İki noktalı kalibrasyon (offset + kazanç); tek offset her aralıkta tutmaz.
5. Donanımsal termal sigorta + EMC filtresi + kapalı kutu.

Sonuç: **hobi/öğrenme için 6,5/10; profesyonel kullanım için 3/10.** Kurşunsuz lehim, toprak düzlemi,
SMD rework ve seri üretim bu tasarımın dışındadır.

## Bilinen sınırlar

- Termal model temsilîdir; gerçek havyanın ısınma eğrisi ölçülerek katsayılar güncellenmelidir.
- MAX6675 soğuk uç telafisi yapar ama uç sıcaklığını doğrudan ölçmez; sensör konumu hata yaratır.
- Açık çevrim modunda şebeke gerilimi düşerse güç de düşer; % değeri gerilimden bağımsız değildir.
- Devrede izolasyon transformatörü, RCD veya akım ölçümü yoktur; bunlar dışarıdan sağlanmalıdır.
- PCB yalnızca taşıyıcıdır; Uno ve modüller ayrı monte edilir. Gerber/DRC çıktısı yoktur.
- 30 W'dan büyük havya, 16 A'dan büyük yük ve 400 °C üzeri kullanım bu tasarımın kapsamı dışındadır.

## Lisans / sorumluluk

Eğitim amaçlı, garanti yok. Uygulama ve güvenlik sorumluluğu kullanıcıdadır. Şebeke gerilimi
üzerinde çalışırken yetkin değilseniz yapmayın.

---

Galeri: [`gorsel/index.html`](gorsel/index.html) · İnteraktif simülasyon: [`sim/simulasyon.html`](sim/simulasyon.html)
