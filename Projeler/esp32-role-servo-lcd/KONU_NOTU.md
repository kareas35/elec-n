# ESP32 projesi — konu notu (hata → düzeltme)

## 1. Ekteki devrede görülen / şüphelenilen eksikler

| Görülen durum | Neden yanlış | Doğrusu |
|---|---|---|
| Röle/servo/LCD beslemesi belirsiz | ESP32 USB 5V'u motor ve bobin için yeterli değil | Harici 5V: röle VCC, servo V+, LCD VCC |
| GND'ler ayrı görünüyor | Sinyal referansı oluşmaz, servo titreyebilir | Tüm GND'ler ortak |
| LCD SDA/SCL bağlantısı | Yanlış GPIO I2C çalışmaz | SDA=GPIO21, SCL=GPIO22, adres 0x27 |
| Buton GND'ye değil | `INPUT_PULLUP` ile okunmaz | Buton GPIO19 ↔ GND |
| Servo gücü sinyalden alınmış olabilir | GPIO akımı servo için yetersiz | Sinyal GPIO18, güç harici 5V |

> OCR ile GPIO numaraları net okunamadı; pin listesi kullanıcının önceki
> sketch'inden alındı. Birebir doğrulama için `diagram.json` gerekiyor.

## 2. Yazılım hataları ve düzeltmeleri

| # | Hata | Etkisi | Düzeltme |
|---|---|---|---|
| 1 | `<Wire.h>` yok, `Wire.begin()` `lcd.init()` sonrasında | LCD init çalışmaz / boş ekran | Include eklendi, `Wire.begin(21,22)` önce |
| 2 | `LED_PIN` tanımı yok | LED hiç yanmıyor | GPIO2, 330R, start/stop ile kontrol |
| 3 | `{0,15,30,90,180,90,30,15}` | İstenen 60° adımı eksik, iniş fazı fazla | `{0,15,30,60,90,180}` |
| 4 | İki debounce değişkeni karışık | Tek basışta çift toggle / takılma | `stableButton` + `lastReading`, 50 ms |
| 5 | I2C taraması init sonrası | LCD bulunamıyor | `I2C_SCAN=false`, isteğe bağlı |

## 3. Çalışma mantığı

```
setup: Wire.begin(21,22) → LCD.init → servo 0° → LED/röle kapalı
loop:  buton LOW (kararlı) → running ? stop() : start()
       running && 900 ms geçti → sonraki açı
start: röle AÇIK, LED YANIK, açı 0
stop:  röle KAPALI, LED SÖNÜK, servo 0°, LCD "DURDU"
```

Röle çoğu modülde **LOW aktif** olduğundan `RELAY_ACTIVE_LOW = true` kullanılır;
modül ters çalışıyorsa bu sabit `false` yapılmalıdır.

## 4. Donanım üretim notları

- ESP32-WROOM-32 anten keepout'u iz yönlendirmede engel olarak işlendi.
- Termal via delikleri 0.2 mm → 0.3 mm'ye yükseltildi (DRC kuralı).
- `+3V3` için ayrı `PWR_FLAG` eklenmedi; regülatör çıkışı zaten power output
  olduğundan ERC "power output-power output çakışması" veriyordu.
- SMD pad'lere yalnızca kendi katmanından iz çekiliyor; B.Cu dangling stub'ları
  kaldırıldı.
- Kritik sinyaller (SDA/SCL/servo) önce yönlendiriliyor; GND en sonda.
- Çok uçlu netlerde iz, A*'ın gerçek kaynak noktasından çiziliyor. Eskiden her
  iz ilk pedden başladığı için GND kısa devreleri oluşuyordu (38 short + 26 geçiş).
  Düzeltme sonrası yönlendirme 61/61, DRC 0 ihlal.
