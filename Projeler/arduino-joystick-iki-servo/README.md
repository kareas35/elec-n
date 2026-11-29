# Arduino Uno — Joystick ile İki Servo

Elektronik Akademi yolu: `Projeler/arduino-joystick-iki-servo/`

Kaynak klasör: `C:\SalonAsistan\yatirim_takip\elec-n\Projeler\arduino-joystick-iki-servo`

## Amaç

Analog joystick'in iki eksenini Arduino Uno'nun ADC girişlerinden okuyup iki
SG90 servo açısını canlı olarak ayarlayan **eğitim amaçlı, deneysel** bir
uygulamadır. Joystick eksenleri `map(analogRead(...), 0, 1023, 0, 180)` ile
açıya dönüştürülür ve `servo.write()` ile sürülür; ham okuma ve açı değerleri
Serial Monitor'da izlenir.

Çalışma yalnızca **düşük gerilim** kapsamındadır; fiziksel güvenlik onayı
yoktur. Gerçek donanım kurulumundan önce kablolama ve besleme gözden
geçirilmelidir.

## Pin haritası

| Arduino pini | Bağlanan | Sketch'teki ad | Not |
|---|---|---|---|
| **A0** | Joystick **HORZ (X)** | `xPin` | `analogRead(xPin)` |
| **A1** | Joystick **VERT (Y)** | `yPin` | `analogRead(yPin)` |
| **D3** | Servo 1 sinyal | `servo1` | `servo1.attach(3)` |
| **D5** | Servo 2 sinyal | `servo2` | `servo2.attach(5)` |
| **5V** | Joystick VCC | — | Yalnızca joystick beslemesi |
| **GND** | Joystick + servo + harici kaynak GND | — | Tümü ortak |

> Wokwi joystick pin adları `HORZ` (yatay / X) ve `VERT` (dikey / Y)'tir.
> Kullanıcı pin haritası korunmuştur: `xPin` **HORZ**'u (A0), `yPin`
> **VERT**'ı (A1) okur. Wokwi dokümanındaki örnekte VERT→A0 / HORZ→A1
> gösterilir; bu projede X→A0 / Y→A1 tercih edilmiştir. Şemadaki `A0_X` /
> `A1_Y` net adları aynı haritayı belirtir.

## Konnektörler

| Konnektör | İşlev |
|---|---|
| J1 | Arduino Uno bağlantısı (A0, A1, D3, D5, +5V, GND) |
| J2 | Analog joystick modülü (KY-023 / VRx, VRy, SW) |
| J3 | Servo 1 — sinyal / +5V_EXT / GND |
| J4 | Servo 2 — sinyal / +5V_EXT / GND |
| J5 | Harici 5 V girişi (+5V_EXT / GND), servo gücü |

## Donanım notları

- Joystick düşük akım çektiği için Arduino'nun **5V** çıkışından beslenir.
- İki SG90 servo, Arduino USB 5V'undan **beslenmez**: güç J5'ten gelen harici
  5 V kaynağıdır. Arduino ile harici kaynak arasında yalnızca sinyal ve ortak
  GND bağlantısı vardır.
- Arduino GND, joystick GND, servo GND ve harici kaynak GND **ortaktır**;
  aksi hâlde analog okumalar kayar ve servolar titreyebilir.
- J2 pin 5 (SEL / SW / buton) kullanılmıyor: sketch'te buton okuması yok.
- C1 (100 µF) ve C2 (100 nF) harici 5 V hattını, C3 (100 nF) Arduino 5 V
  hattını filtreler.
- PCB, Arduino Uno'ya jumper kablo ile bağlanan **100 × 75 mm, 2 katmanlı**
  bir adaptör kartıdır; arka yüzde GND dolgu bulunur.

## Teslim edilenler

- **Wokwi + çevrimdışı simülasyon:** `sim/diagram.json`, `sim/sketch.ino`,
  `sim/simulasyon.html` (sketch gömülü, internet gerektirmez).
  Wokwi'de yayınlanan proje: <https://wokwi.com/projects/482054781498424321>
  (herkese açık; giriş yapmadan açılır).
- **KiCad 10 projesi:** `kicad/arduino_joystick_iki_servo.kicad_sch/.pcb/.pro`;
  tek kaynak tanım `kicad/design.py`, üreteçler `gen_sch.py` / `gen_pcb.py`.
- **Üretim çıktıları:** `kicad/cikti/gerber/` içinde Gerber + Excellon drill +
  `arduino_joystick_iki_servo_GERBER.zip` + `FAB.txt`; ayrıca `bom.csv`.
- **Görseller:** `kicad/cikti/sema.png/.pdf`, `pcb.png`, `3d_ust.png`,
  `3d_izometrik.png`.
- **Görsel özet sayfası:** `gorsel/index.html` + `gorsel/varliklar/`.

## Klasör yapısı

| Yol | İçerik |
|---|---|
| `kicad/design.py`, `gen_sch.py`, `gen_pcb.py` | Tek kaynaklı şema/PCB üretimi |
| `kicad/arduino_joystick_iki_servo.kicad_pro/.sch/.pcb` | KiCad 10 projesi |
| `kicad/erc.json`, `kicad/drc.json` | ERC / DRC raporları |
| `kicad/cikti/sema.png/.svg/.pdf` | Şema çıktıları |
| `kicad/cikti/pcb.png/.svg` | PCB görünümü |
| `kicad/cikti/3d_ust.png`, `3d_izometrik.png` | 3B render'lar |
| `kicad/cikti/bom.csv` | Malzeme listesi |
| `kicad/cikti/gerber/` | Gerber + Excellon drill + GERBER ZIP + `FAB.txt` |
| `kicad/cikti/svg2png.py`, `uretim.py` | SVG→PNG ve üretim paketi betikleri |
| `sim/sketch.ino` | Arduino kodu |
| `sim/diagram.json`, `sim/wokwi.toml`, `sim/build/` | Wokwi projesi / derleme |
| `sim/simulasyon.html`, `sim/build_sim.py` | Çevrimdışı simülasyon ve üreteci |
| `gorsel/index.html` | Görsel özet galerisi |
| `gorsel/varliklar/` | Galerinin kullandığı yerel kopyalar |
| `gorsel/hazirla.py` | Kaynakları galeri klasörüne kopyalar |
| `KONU_NOTU.md` | Kısa konu / karar notu |

## Wokwi kullanımı

1. `https://wokwi.com` adresini aç ve **yeni Arduino Uno projesi** oluştur.
2. `sim/sketch.ino` ve `sim/diagram.json` içeriklerini yapıştır.
3. Simülasyonu başlat; joystick üzerindeki **VERT / HORZ** oklarını tıkla.
4. Servo 1 (D3) ve Servo 2 (D5) açılarını ve Serial Monitor çıktısını izle.

Tarayıcıda internetsiz alternatif için `sim\simulasyon.html` dosyasını aç;
sketch doğrudan içine gömülüdür. Görsel özet için `gorsel\index.html`
dosyasını aç.

## Doğrulama sonuçları

| Kontrol | Sonuç | Kayıt |
|---|---|---|
| KiCad ERC | **0 ihlal** | `kicad/erc.json` |
| KiCad PCB DRC | **0 ihlal / 0 kopuk bağlantı** | `kicad/drc.json` |
| PCB yönlendirici | **17 pad bağlandı, 0 başarısız** | `kicad/gen_pcb.py` çıktısı |
| Kart boyutu | **100 × 75 mm, 2 katman** | `kicad/arduino_joystick_iki_servo.kicad_pcb` |
| Arduino derlemesi | **Başarılı** — 3826 B flash (%11), 232 B RAM (%11) | `arduino:avr:uno`, `sim/build/sketch.ino.hex/.elf` |
| Çevrimdışı simülasyon | **Doğrulandı** — merkez 90°, sol X=1023→S1=180°, sağ X=0→S1=0°, yukarı Y=1023→S2=180°; konsol hatası yok | `sim/simulasyon.html` |
| Fabrikasyon | Gerber + Excellon drill + ZIP + FAB notları hazır | `kicad/cikti/gerber/` |

> Bu sonuçlar deneysel eğitim tasarımı içindir; fiziksel güvenlik onayı veya
> yük akımı / gerilim sınırı sertifikası anlamına gelmez.

## Yeniden üretim

```powershell
cd C:\SalonAsistan\yatirim_takip\elec-n\Projeler\arduino-joystick-iki-servo
python kicad/gen_sch.py
& 'C:\Program Files\KiCad\10.0\bin\python.exe' kicad/gen_pcb.py
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch erc --severity-all -o kicad/erc.json --format json kicad/arduino_joystick_iki_servo.kicad_sch
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb drc --severity-all -o kicad/drc.json --format json kicad/arduino_joystick_iki_servo.kicad_pcb
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch export svg -o kicad/cikti/sema_svg kicad/arduino_joystick_iki_servo.kicad_sch
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch export pdf -o kicad/cikti/sema.pdf kicad/arduino_joystick_iki_servo.kicad_sch
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb export svg --mode-single -o kicad/cikti/pcb.svg --layers F.Cu,B.Cu,F.SilkS,Edge.Cuts kicad/arduino_joystick_iki_servo.kicad_pcb
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb render -o kicad/cikti/3d_ust.png --width 1600 --height 1000 --side top kicad/arduino_joystick_iki_servo.kicad_pcb
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb render -o kicad/cikti/3d_izometrik.png --width 1600 --height 1000 --side top --rotate -30,0,30 kicad/arduino_joystick_iki_servo.kicad_pcb
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch export bom -o kicad/cikti/bom.csv kicad/arduino_joystick_iki_servo.kicad_sch
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb export gerbers kicad/arduino_joystick_iki_servo.kicad_pcb -o kicad/cikti/gerber --layers F.Cu,B.Cu,F.Paste,B.Paste,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts,F.Fab,B.Fab --check-zones
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb export drill kicad/arduino_joystick_iki_servo.kicad_pcb -o kicad/cikti/gerber --format excellon --excellon-units mm --generate-map --generate-report --report-path kicad/cikti/gerber/drill_report.txt
python kicad/cikti/svg2png.py
python kicad/cikti/uretim.py
python sim/build_sim.py
$tmp = Join-Path $env:TEMP 'joystick-sketch\sketch'
New-Item -ItemType Directory -Force $tmp | Out-Null
Copy-Item sim/sketch.ino (Join-Path $tmp 'sketch.ino') -Force
& 'C:\Program Files\Arduino CLI\arduino-cli.exe' compile --fqbn arduino:avr:uno --output-dir sim/build $tmp
python gorsel/hazirla.py
```

> `gorsel\index.html` görselleri kendi `varliklar\` klasöründen okur; dosyalar
> değiştiğinde `python gorsel\hazirla.py` komutunu yeniden çalıştır. Betik,
> eksik kaynak dosya varsa hangi dosyaların üretilmediğini açıkça bildirir.
