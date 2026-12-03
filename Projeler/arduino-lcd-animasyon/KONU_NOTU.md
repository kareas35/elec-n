# Arduino 4 Uçlu I2C LCD Animasyonu — konu notu

## İstek

Sökülen 7 pinli özel LCD yerine **standart 4 uçlu I2C LCD** ile çalışan bir
devre hazırlanması; devrenin **Wokwi'de animasyon olarak** yayınlanması.
Besleme **LM2596 DC-DC buck modülü** ile yapılacak.

## Kararlar

- Klasör slug'ı: **`Projeler/arduino-lcd-animasyon/`** (yeni proje; mevcut
  projelere dokunulmadı).
- LCD tipi: **16×2 HD44780 + PCF8574 I2C backpack**, 4 pin
  (`VCC, GND, SDA, SCL`), varsayılan adres `0x27`.
- Bağlantı: `VCC → LM2596 OUT+ (5.00 V)`, `GND → LM2596 OUT− + Arduino GND`,
  `SDA → A4`, `SCL → A5`. Arduino USB'den beslenir; LCD VCC Arduino 5V'a
  bağlanmaz.
- Wokwi'de LM2596 simüle edilemediği için LCD, simülasyonda Arduino `5V`
  çıkışından beslenir; şema notunda gerçek LM2596 bağlantısı belirtilir.
- Animasyon üç bölümlüdür: kayan yazı, yüzde/dolum çubuğu, zıplayan top.
  Bölüm süresi `MODE_MS = 7000` ms'dir.
- Wokwi projesi **Public** olarak yayınlandı:
  <https://wokwi.com/projects/482232348744230913>.
- Yayın yalnızca yerel site + Wokwi ile sınırlı tutuldu; GitHub'a push veya
  Blogger'a yayın yapılmadı.
- Bu bir deneysel eğitim tasarımıdır; fiziksel güvenlik onayı yoktur.

## Güvenlik / kapsam

- LM2596 bir **şarj entegresi değildir**; Li-ion pil şarjı için kullanılmaz.
- Sökülen 7 pinli segment LCD, orijinal sürücü IC'si olmadan bu projede
  kullanılmaz.
- LM2596 çıkışı LCD bağlanmadan **5.00 V**'a ayarlanır.
- Tüm GND'ler (LM2596 OUT−, LCD GND, Arduino GND) ortaktır.

## Doğrulama

- Arduino CLI derlemesi: **4480 B flash (%13), 318 B RAM (%15)**.
- Wokwi derlemesi ve simülasyonu: **başarılı**; kayan yazı ve spinner canlı
  olarak LCD hücrelerinden okunarak doğrulandı.
- Wokwi projesine **giriş yapmadan** erişim doğrulandı.
- Tarayıcı konsolunda hata yok.
