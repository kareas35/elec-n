# Arduino Uno — 4 Uçlu I2C LCD Animasyonu

Elektronik Akademi yolu: `Projeler/arduino-lcd-animasyon/`

Kaynak klasör: `C:\SalonAsistan\yatirim_takip\elec-n\Projeler\arduino-lcd-animasyon`

## Amaç

Arduino Uno'ya **4 uçlu (VCC, GND, SDA, SCL) I2C arka plan aydınlatmalı
16×2 LCD** bağlayıp üç bölümlü bir animasyon çalıştırmak:

1. **Kayan yazı** — 16 karakterlik pencerede kayan mesaj + dönen spinner.
2. **Yüzde ve dolum çubuğu** — `YUKLENIYOR %NN` ve `[####------]`.
3. **Zıplayan top** — alt satırda sağa-sola giden `O` ve yanındaki izler.

Her bölüm **7 saniye** sürer ve otomatik olarak bir sonrakine geçer. Wokwi
simülasyonu: <https://wokwi.com/projects/482232348744230913> (herkese açık;
giriş yapmadan açılır).

Çalışma yalnızca **düşük gerilim** kapsamındadır; fiziksel güvenlik onayı
yoktur. Gerçek donanım kurulumundan önce kablolama ve besleme gözden
geçirilmelidir.

## Pin haritası

| LCD (4 pin) | Bağlanan | Not |
|---|---|---|
| **VCC** | LM2596 **OUT+** (5.00 V) | Arduino 5V'a **aynı anda bağlanmaz** |
| **GND** | LM2596 **OUT−** + Arduino **GND** | Ortak toprak |
| **SDA** | Arduino **A4** | I2C veri |
| **SCL** | Arduino **A5** | I2C saat |

> Wokwi simülasyonunda LCD, Arduino'nun `5V` çıkışından beslenir (simülatörde
> LM2596 yoktur). Gerçek devrede LCD beslemesi LM2596 çıkışından gelir;
> Arduino USB'den beslenir ve **GND ortaktır**.

## LM2596 bağlantısı

| LM2596 terminali | Bağlantı |
|---|---|
| **IN+** | Güç kaynağı **+** (ör. 12 V DC adaptör) |
| **IN−** | Güç kaynağı **−** |
| **OUT+** | LCD **VCC** |
| **OUT−** | LCD **GND** + Arduino **GND** (ortak) |

```text
12 V adaptör +  ──> LM2596 IN+
12 V adaptör −  ──> LM2596 IN−

LM2596 OUT+ ─────> LCD VCC
LM2596 OUT− ─────> LCD GND ────> Arduino GND

Arduino A4 ──────> LCD SDA
Arduino A5 ──────> LCD SCL
Arduino USB  ────> bilgisayar / 5 V adaptör (LCD VCC'ye bağlanmaz)
```

### Voltaj ayarı (LCD bağlı değilken)

1. LM2596 girişine besleme ver, çıkışa **LCD'yi bağlama**.
2. Multimetreyi **OUT+ / OUT−** arasına bağla.
3. Modüldeki küçük potansiyometreyi çevir; çıkışı **5.00 V** yap.
4. Voltaj sabitlendikten sonra LCD'yi bağla.

> Bu LCD 5 V'luk HD44780 + PCF8574 kartıdır. LM2596 çıkışını 3.3 V'a
> düşürme; 5.00 V kullan. LM2596 bir **şarj cihazı değildir**.

## Parça listesi

| Parça | Adet | Not |
|---|---:|---|
| Arduino Uno R3 | 1 | USB ile beslenir |
| 16×2 karakter LCD + I2C backpack (PCF8574) | 1 | 4 pin: VCC, GND, SDA, SCL; adres genelde `0x27` |
| LM2596 ayarlı DC-DC buck modülü | 1 | Çıkış 5.00 V'a ayarlanır |
| 12 V DC adaptör (en az 0.5 A) | 1 | LM2596 girişi; 7–35 V aralığı uygundur |
| Jumper kablo / 4'lü DuPont kablo | yeterince | LCD ve Arduino bağlantıları |
| Multimetre | 1 | LM2596 çıkışını ayarlamak için |
| 100 µF / 16 V elektrolit kapasitör | 1 | İsteğe bağlı; LCD besleme girişine paralel |
| 100 nF seramik kapasitör | 1 | İsteğe bağlı; LCD besleme girişine paralel |
| USB kablo | 1 | Arduino programlama / besleme |

I2C backpack üzerinde **kontrast potansiyometresi** ve **arka ışık seri
direnci** hazır olduğu için harici 10 kΩ pot veya 220 Ω direnç gerekmez.

## Animasyonun çalışması

- `MODE_MS = 7000` → her bölüm 7 saniye.
- Kayan yazı: `ELEKTRONIK AKADEMI * LCD ANIMASYON * ARDUINO UNO *`
  mesajı 280 ms'de bir bir karakter kayar; alt satırda 150 ms'de bir dönen
  spinner (`| / - \`) ve sabit `Arduino + LCD` yazısı vardır.
- Dolum çubuğu: yüzde 80 ms'de bir artar; 14 hücreli `[####----------]`
  çubuğu doldurulur.
- Zıplayan top: 120 ms'de bir bir hücre ilerler; 0→15→0 arasında gidip
  gelir, yanında `.` izleri bırakır.

## I2C adresi

Kodda `LiquidCrystal_I2C lcd(0x27, 16, 2);` kullanılır. Bazı backpack'ler
**0x3F** adresindedir. Ekran açılıp yazı görünmüyorsa:

1. Kontrast potunu yavaşça çevir.
2. Arduino'ya bir I2C tarayıcı yükle; bulunan adresi koddaki `0x27` ile
   değiştir.
3. SDA/SCL hatlarının A4/A5'e doğru bağlandığını ve GND'nin ortak olduğunu
   kontrol et.

## Teslim edilenler

- **Wokwi projesi (herkese açık):**
  <https://wokwi.com/projects/482232348744230913>
- `sim/sketch.ino` — Arduino kodu (LiquidCrystal_I2C).
- `sim/diagram.json` — Wokwi diyagramı (Arduino Uno + I2C LCD + bağlantılar).
- `sim/libraries.txt` — Wokwi kütüphane listesi (`LiquidCrystal I2C`).
- `sim/wokwi.toml` — yerel Wokwi CLI / VS Code eklentisi ayarı.
- `sim/build/sketch.ino.hex/.elf` — Arduino CLI derleme çıktıları.
- `gorsel/index.html` — bağlantı, parça listesi ve animasyon özeti.
- `KONU_NOTU.md` — istek / karar notu.

## Klasör yapısı

| Yol | İçerik |
|---|---|
| `sim/sketch.ino` | Arduino kodu |
| `sim/diagram.json` | Wokwi diyagramı |
| `sim/libraries.txt` | Wokwi kütüphane listesi |
| `sim/wokwi.toml` | Wokwi CLI ayarı |
| `sim/build/` | Arduino CLI derleme çıktıları |
| `gorsel/index.html` | Görsel özet / bağlantı sayfası |
| `gorsel/varliklar/` | İndirilebilir sketch/diagram kopyaları |
| `KONU_NOTU.md` | Kısa konu / karar notu |

## Wokwi kullanımı

1. <https://wokwi.com/projects/482232348744230913> adresini aç.
2. **Start the simulation** düğmesine bas.
3. LCD'de sırasıyla kayan yazı, dolum çubuğu ve zıplayan top animasyonlarını
   izle. Kütüphane `libraries.txt` içinde tanımlıdır.
4. Kendi projeni oluşturacaksan `sim/sketch.ino`, `sim/diagram.json` ve
   `sim/libraries.txt` içeriklerini Wokwi'ye yapıştır.

## Doğrulama sonuçları

| Kontrol | Sonuç | Kayıt |
|---|---|---|
| Arduino derlemesi | **Başarılı** — 4480 B flash (%13), 318 B RAM (%15) | `arduino:avr:uno`, `sim/build/sketch.ino.hex/.elf` |
| Wokwi derlemesi | **Başarılı** — `LiquidCrystal I2C` kütüphanesi ile | Wokwi projesi |
| Wokwi simülasyonu | **Kayan yazı + spinner doğrulandı**; LCD hücreleri teker teker okundu (`LCD ANIMASYON`, `Arduino + LCD`) | <https://wokwi.com/projects/482232348744230913> |
| Herkese açık erişim | **Doğrulandı** — giriş yapmadan proje ve kod görüntülenebiliyor | Wokwi URL |
| Konsol hatası | **Yok** | Wokwi tarayıcı konsolu |

> Simülasyon ortamında Wokwi yavaş çalıştığı için 7 saniyelik mod geçişleri
> uzun sürdü; kayan yazı modu canlı doğrulandı. Diğer iki mod aynı döngü
> içinde 7 saniye sonra otomatik devreye girer.

## Kapsam dışı

Kullanıcının söktüğü **7 pinli (5 + 2) özel segment LCD** bu projede
kullanılmaz. O panel, orijinal kartındaki sürücü IC tarafından AC dalga
biçimleriyle sürülür; LM2596 ile doğrudan beslenemez. Bu proje, standart
**4 uçlu I2C backpack'li 16×2 LCD** içindir.
