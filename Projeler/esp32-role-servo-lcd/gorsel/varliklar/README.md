# ESP32 — Röle + LED + Servo + I2C LCD + START/STOP buton

Elektronik Akademi yolu: `Projeler/esp32-role-servo-lcd/`

Kaynak klasör: `C:\SalonAsistan\yatirim_takip\devre_esp32_role_servo_lcd`

Bu, ekteki ESP32 devresi için oluşturulmuş **yeni** projedir. Doğrulanmış
`devre_4role_5pin_duzeltilmis` klasörüne dokunulmadı.

## Davranış (istenen)

- Butona **bir kez basılınca** açı döngüsü başlar; **tekrar basılınca durur**.
- Döngü adımları: **0 → 15 → 30 → 60 → 90 → 180°** (0,9 s/adım).
- LCD 16x2 (I2C 0x27) üzerinde anlık açı ve `CALISIYOR` / `DURDU` durumu yazılır.
- Durdurunca LED söner, röle kapanır ve servo **0°** konumuna döner.

## Pin haritası

| GPIO | İşlev | Not |
|---|---|---|
| 19 | BUTON | `INPUT_PULLUP`, diğer uç GND |
| 23 | RÖLE IN | `RELAY_ACTIVE_LOW = true` (LOW aktif) |
| 18 | SERVO sinyali | SG90 sinyal pini, güç harici 5V |
| 2 | LED | 330R seri direnç; DevKit onboard LED |
| 21 | LCD SDA | I2C veri |
| 22 | LCD SCL | I2C saat |

Şema/PCB'de ESP32-WROOM-32 paket pinleri: 24=IO2, 30=IO18, 31=IO19,
33=IO21, 36=IO22, 37=IO23.

## Konnektörler

| Konnektör | Pinler |
|---|---|
| J1 | USB +5V / GND (DevKit beslemesi) |
| J2 | Röle IN / +5V_EXT / GND |
| J3 | Servo SIG / +5V_EXT / GND |
| J4 | LCD +5V_EXT / GND / SDA / SCL |
| J5 | Yük COM / NO |

**Önemli:** Röle bobini, servo ve LCD harici 5V kullanır; tüm GND'ler ortaktır.
LCD modülü 5V ise SDA/SCL için 3V3 uyumlu seviye kaydırıcı önerilir (şemada
4k7 pull-up'lar 3V3'e çekilidir).

## Önceki sketch'te düzeltilenler

1. `<Wire.h>` eksikti ve `Wire.begin(21,22)` çağrısı `lcd.init()`'ten **sonraydı** →
   include eklendi, I2C başlatma LCD'den önceye alındı.
2. LED kontrolü hiç yoktu → `LED_PIN = 2` eklendi; start ile yanar, stop ile söner.
3. Açı listesinde **60°** eksikti → `{0,15,30,60,90,180}` kullanıldı.
4. `lastButtonState` / `stableState` karışık debounce → tek kararlı state + 50 ms.
5. I2C adres taraması `lcd.init()` sonrasında çalışıyordu → isteğe bağlı (`I2C_SCAN=false`).

## Ekteki görsel hakkında

Ekran görüntüsü OCR ile sınırlı okundu: ESP32, röle modülü, I2C LCD (SDA/SCL)
ve servo (`15 derece`) ayırt edildi; GPIO numaraları net okunamadı. Bu yüzden pin
haritası kullanıcının paylaştığı önceki sketch üzerinden sabitlendi. Birebir
doğrulama için Wokwi `diagram.json` veya link paylaşılabilir.

## Dosyalar

| Yol | İçerik |
|---|---|
| `kicad/design.py`, `gen_sch.py`, `gen_pcb.py` | Tek kaynaklı şema/PCB üretimi |
| `kicad/esp32_role_servo_lcd.kicad_pro/.sch/.pcb` | KiCad 10 projesi |
| `kicad/erc.json`, `kicad/drc.json` | ERC/DRC raporları |
| `kicad/cikti/sema.png/.svg/.pdf` | Şema çıktıları |
| `kicad/cikti/pcb.png/.svg` | PCB görünümü |
| `kicad/cikti/3d_ust.png`, `3d_izometrik.png` | 3B render'lar |
| `kicad/cikti/bom.csv` | Malzeme listesi |
| `kicad/cikti/gerber/` | Gerber + Excellon drill + `esp32_role_servo_lcd_GERBER.zip` + `FAB.txt` |
| `sim/sketch.ino` | ESP32 kodu (düzeltilmiş) |
| `sim/diagram.json`, `sim/wokwi.toml`, `sim/build/` | Wokwi projesi / derleme |
| `sim/simulasyon.html` | İnternetsiz, tarayıcıda çalışan canlı simülasyon |
| `sim/build_sim.py` | Tam sketch'i HTML'ine gömer, diagram'ı doğrular |
| `gorsel/index.html` | Görsel özet galerisi |
| `gorsel/varliklar/` | Galerinin kullandığı yerel kopyalar |
| `gorsel/hazirla.py` | Kaynakları galeri klasörüne kopyalar |
| `KONU_NOTU.md` | Hata/düzeltme özeti |

## Simülasyonu çalıştırma

1. **Tarayıcı (internetsiz):** `sim\simulasyon.html` dosyasını aç. `sketch.ino`
   tam olarak içine gömülüdür. Buton veya boşluk tuşu START/STOP, hız etiketi
   1/2/4/8x.
2. **Wokwi (web):** `https://wokwi.com` → *New ESP32 Project* → `sketch.ino` ve
   `diagram.json` içeriklerini yapıştır → *Start simulation*.
3. **Wokwi VS Code / CLI:** `sim/wokwi.toml` firmware/elf yollarını `sim/build/`
   içindeki derleme çıktılarına gösterir.
4. **Görsel özet:** `gorsel\index.html` dosyasını aç.

## Doğrulama sonuçları

| Kontrol | Sonuç | Kayıt |
|---|---|---|
| ERC | **0 ihlal** | `kicad/erc_final.json` |
| PCB yönlendirici | **61/61 bağlantı, 0 başarısız** | `kicad/gen_pcb.py` çıktısı |
| Termal via delikleri | **0.3 mm** (kart kuralı minimumu) | PCB üzerinde doğrulandı |
| ESP32 derlemesi | **Başarılı** — 312457 B flash (%9), 31328 B RAM (%9) | `arduino:esp32:nano_nora`, `sim/build/` |
| Tarayıcı simülasyonu | **Doğrulandı** — START/STOP toggle, LED yanıp sönüyor, röle açılıp kapanıyor, servo 0°'ye dönüyor, LCD açıyı gösteriyor; konsol hatası yok | `sim/simulasyon.html`, `sim/kontrol.py` |
| DRC (KiCad CLI, tüm seviyeler) | **0 ihlal** | `kicad/drc.json` |
| DRC (kural denetimi) | **0 delik, 0 keepout, 0 sarkık iz** | `kicad/kontrol.py` |
| Fabrikasyon çıktısı | **Gerber + Excellon drill + ZIP hazır** | `kicad/cikti/gerber/` |

> **Yönlendirici notu:** Çok uçlu netlerde (GND) izler yanlış kaynaktan
> çiziliyordu; `gen_pcb.py` artık A*'ın bulduğu gerçek kaynak noktasından iz
> çekiyor. Bu düzeltme 38 kısa devre ve 26 iz geçişini ortadan kaldırdı.

## Baskıya hazır paket

`kicad/cikti/gerber/esp32_role_servo_lcd_GERBER.zip` içinde üst/alt bakır,
solder mask, ipek, kesim, Excellon `.drl`, drill haritası, Gerber job ve
`FAB.txt` fabrikasyon notları bulunur. Kart 220 × 150 mm, 2 katman; min iz
0,25 mm, min aralık 0,20 mm, min delik 0,30 mm. ESP32 USB'den, röle/servo/LCD
harici 5 V'dan beslenir; tüm GND'ler ortaktır. Şebeke/230 V kapsam dışıdır;
gerçek yük bağlamadan önce fiziksel kablolama ve yalıtım gözden geçirilmelidir.

## Yeniden üretim

```powershell
cd C:\SalonAsistan\yatirim_takip\devre_esp32_role_servo_lcd
python kicad\gen_sch.py
& 'C:\Program Files\KiCad\10.0\bin\python.exe' kicad\gen_pcb.py
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch erc --severity-all -o kicad\erc.json --format json kicad\esp32_role_servo_lcd.kicad_sch
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb drc --severity-all -o kicad\drc.json --format json kicad\esp32_role_servo_lcd.kicad_pcb
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch export svg -o kicad\cikti\sema_svg kicad\esp32_role_servo_lcd.kicad_sch
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch export pdf -o kicad\cikti\sema.pdf kicad\esp32_role_servo_lcd.kicad_sch
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb export svg --mode-single -o kicad\cikti\pcb.svg --layers F.Cu,B.Cu,F.SilkS,Edge.Cuts kicad\esp32_role_servo_lcd.kicad_pcb
python kicad\cikti\svg2png.py
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb render -o kicad\cikti\3d_ust.png --width 1600 --height 1000 --side top kicad\esp32_role_servo_lcd.kicad_pcb
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb render -o kicad\cikti\3d_izometrik.png --width 1600 --height 1000 --side top --rotate -30,0,30 kicad\esp32_role_servo_lcd.kicad_pcb
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch export bom -o kicad\cikti\bom.csv kicad\esp32_role_servo_lcd.kicad_sch
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb export gerbers kicad\esp32_role_servo_lcd.kicad_pcb -o kicad\cikti\gerber --layers F.Cu,B.Cu,F.Paste,B.Paste,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts,F.Fab,B.Fab --check-zones
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb export drill kicad\esp32_role_servo_lcd.kicad_pcb -o kicad\cikti\gerber --format excellon --excellon-units mm --generate-map --generate-report --report-path kicad\cikti\gerber\drill_report.txt
python kicad\cikti\uretim.py
python sim\build_sim.py
python gorsel\hazirla.py
```

> `gorsel\index.html` görselleri kendi `varliklar\` klasöründen okur; dosyalar
> değiştiğinde `python gorsel\hazirla.py` komutunu yeniden çalıştır.
