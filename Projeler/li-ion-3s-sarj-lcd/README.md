# 3S Li-Ion Şarj Kartı + 4 Uçlu I2C LCD Monitör

Elektronik Akademi yolu: `Projeler/li-ion-3s-sarj-lcd/`

Kaynak klasör: `C:\SalonAsistan\yatirim_takip\elec-n\Projeler\li-ion-3s-sarj-lcd`

> **DENEYSEL EĞİTİM KARTI.** Bu tasarım üretim, UL/CE veya laboratuvar test
> onayına sahip değildir. Gerçek Li-Ion pil bağlamadan önce gerilim, akım,
> polarite ve sıcaklık koruması multimetre + yük ile doğrulanmalıdır. Yüksek
> enerjili pil paketleri yangın riski taşır; bu proje yalnızca öğrenme amaçlıdır.

## Kısa özet

- **Kontrolcü:** TI **BQ24610** (24 pin VQFN, 4×4 mm, 0,5 mm pitch)
- **Giriş:** 19 V / 4 A adaptör (17–24 V aralığı)
- **Çıkış:** **12,60 V CV**, **2,0 A CC**, 0,30 A ön şarj
- **Zamanlayıcı:** ~5,2 saat (TTC = 56 nF)
- **Anahtarlama:** 600 kHz senkron buck, L1 = 6,8 µH, RSR = 10 mΩ
- **Kart:** 130 × 100 mm, **4 katman** (F.Cu / In1 GND / In2 sinyal / B.Cu)
- **Monitör:** Arduino Uno + 16×2 **4 uçlu I2C LCD** + LM2596 5 V modül
- **Wokwi (yayında):** <https://wokwi.com/projects/482287358725502977>

## Neden BQ24610?

BQ24610, 3S Li-Ion paket için gerekli olan:

- ön şarj (0,30 A) → CC (2,0 A) → CV (12,60 V) profilini,
- giriş akımı sınırlamasını (ACSET),
- NTC ile sıcaklık penceresi korumasını,
- şarj zamanlayıcısını (TTC),
- STAT1 / STAT2 / PG durum çıkışlarını

tek entegrede sunar. Harici buck kontrolcüsü + şarj denetleyicisi kurmaya göre
daha az parça ve daha öngörülebilir bir akış sağlar.

## Blok yapı

```text
19 V ---- F1 3A ---- R1 10mΩ ---- Q1/Q2 (ACFET+RBFET) ---- +VIN_SYS
           |             |                  |                    |
           D1 TVS       ACP/ACN            ACDRV          Q3/Q4 + L1
           |             |                  |                    |
           +-------------+------ BQ24610 ---+---- SW ---- L1 ----+---- SRN
                                      |                          |
                                      | ISET1/ISET2/VFB/TS/TTC   +---- J2 3S PIL
                                      |                          |
                                      +---- STAT1/STAT2/PG       +---- 100k/20k -> A0
                                                                 +---- 100k/22k -> A1

J3 Arduino Uno: +5V, GND, A0, A1, D2, D3, A4, A5
J4 I2C LCD    : VCC, GND, SDA, SCL
J5 LM2596     : IN+, IN-, OUT+, OUT-
J6 / J7       : 5 V ve monitör besleme jumperları (devre dışı bırakılabilir)
```

## Elektriksel değerler

| Parametre | Değer | Formül / not |
|---|---|---|
| Şarj gerilimi | **12,60 V** | VFB 500 k / 100 k → 2,1 V × 6 |
| Hızlı şarj akımı | **1,99 A** | ISET1 100 k / 13,7 k, RSR 10 mΩ |
| Ön şarj akımı | **0,30 A** | ISET2 100 k / 10 k |
| Giriş akım limiti | **~4,0 A** | ACSET 100 k / 32,4 k |
| Sıcaklık penceresi | **~1–41 °C** | 103AT NTC + 9,31 k / 430 k |
| Zamanlayıcı | **~5,2 saat** | TTC 56 nF (5,6 dk/nF) |
| Anahtarlama | **600 kHz** | L1 6,8 µH, ΔIL ≈ 1,1 A |
| Çıkış kapasitesi | **120 µF** | 2 × 10 µF + 100 µF, ESR 5 mΩ |

> Not: ISET1 hesabı 0,398 V / 10 mΩ ≈ 1,99 A verir; kart etiketinde 2,0 A
> yazılabilir. Gerçek akım, direnç toleransı ve ölçüm noktasına göre değişir.

## Şema

- `kicad/li_ion_3s_sarj_lcd.kicad_sch`
- ERC: **0 hata, 0 uyarı**
- PDF: `kicad/cikti/sema.pdf`
- SVG: `kicad/cikti/sema/li_ion_3s_sarj_lcd.svg`

Güç yolu:

1. J1 → F1 (3 A) → R1 (10 mΩ giriş akım sensörü)
2. Q1 ACFET + Q2 RBFET → `+VIN_SYS` (geri akım bloklama)
3. VCC, `DIODE_OR` noktasından R4 (10 Ω) + C4/C7 ile beslenir
4. Q3/Q4 + L1 + R17 senkron buck, `SRN` çıkışına 12,60 V üretir
5. J2 ile 3S pil ve NTC bağlanır

`BATDRV` (pin 23) bu tasarımda kullanılmaz; ayrı bir BATFET / power-path
anahtarı yoktur. Bu nedenle pil takılıyken adaptör çıkarılırsa sistem yükü
doğrudan pilden beslenir. Bu bilinçli bir sadeleştirmedir.

## PCB

- `kicad/li_ion_3s_sarj_lcd.kicad_pcb`
- 130 × 100 mm, 4 katman
- İz 0,15 mm, boşluk 0,10 mm, via 0,40/0,20 mm
- In1.Cu tam GND düzlemi; F.Cu ve B.Cu GND dolguları
- U1 altında 9 termal via
- Yönlendirme: **102/102 bağlantı, 0 başarısız**

DRC son durumu (`kicad-cli pcb drc`, `--refill-zones`):

| Kategori | Adet | Durum |
|---|---:|---|
| Clearance | 0 | temiz |
| Unconnected | 0 | temiz |
| Kısa devre / elektriksel hata | 0 | temiz |
| Silk üst üste binme | 9 | kozmetik uyarı |
| Silk–bakır çakışması | 6 | kozmetik uyarı |
| Via tek katmanda | 8 | kullanılmayan kaçış viası uyarısı |
| Silk–kenar mesafesi | 1 | kozmetik uyarı |

Kalan 24 kayıt **hata değil, uyarı** seviyesindedir; elektriksel bağlantı ve
clearance kontrolleri temizdir. Üretim öncesi silk yerleşimi gözle kontrol
edilmelidir.

## Malzeme listesi

Tam liste: `kicad/cikti/malzeme_listesi.csv` (noktalı virgülle ayrılmış,
UTF-8 BOM). Öne çıkanlar:

| Parça | Değer | Kılıf | Not |
|---|---|---|---|
| U1 | BQ24610 | QFN-24 4×4 mm | ana şarj kontrolcüsü |
| Q1, Q2 | AO3401A | SOT-23 | ACFET / RBFET PMOS |
| Q3, Q4 | AO3400A | SOT-23 | senkron buck NMOS |
| L1 | 6,8 µH / 5 A | 12×12 mm | güç indüktörü |
| R1, R17 | 10 mΩ / 1 W | 2512 | akım sensörleri |
| D1 | SMBJ24CA | SMB | giriş TVS |
| D2 | BAT41 | SOD-123 | BTST diyodu |
| C17 | 100 µF / 25 V | radyal | çıkış elektrolitiği |
| J2 | 3 pin | 5,08 mm | pil + / − / NTC |
| R14 | 10 k | 0603 | **DNP** – NTC yoksa bilinçli bypass |

Toplam **71 parça** (R14 DNP dahil). Montaj delikleri ve PWR_FLAG BOM'a girmez.

## Simülasyon

`sim/sim_tasarim.py` numpy/scipy/matplotlib ile çalışır; ngspice gerekmez.

| Çıktı | Sonuç |
|---|---|
| Şarj profili | 0,30 A ön şarj → 2,0 A CC → 12,60 V CV; tam şarj ~**1,21 saat** |
| Buck dalgası | ΔIL ≈ **1,12 A**, ΔVo ≈ **26 mV** |
| NTC penceresi | **1,0–41,1 °C** (25 °C'de ~%51 VREF) |
| Tahmini verim | **~%96,6** |

Grafikler `sim/cikti/` altındadır. `.cir` dosyaları ngspice kurulu bir makinede
`ngspice -b li_ion_3s_buck.cir` ile ayrıca koşturulabilir; bu makinede
`ngspice.exe` bulunmadığı için sayısal model kullanılmıştır.

## Arduino + I2C LCD monitör

Pin haritası:

| Fonksiyon | Arduino | Kart tarafı |
|---|---|---|
| Pil gerilimi | A0 | R23/R24 100 k / 20 k (×6,00) |
| Giriş gerilimi | A1 | R25/R26 100 k / 22 k (×5,545) |
| STAT1 (şarj) | D2 | U1 pin 5, 100 k pull-up |
| STAT2 (tamam) | D3 | U1 pin 9, 100 k pull-up |
| LCD SDA | A4 | J4 pin 3 |
| LCD SCL | A5 | J4 pin 4 |
| LCD VCC | — | J4 pin 1 (`+5V`) |
| LCD GND | — | J4 pin 2 |

Kod: `yazilim/monitor_lcd/monitor_lcd.ino`
Kütüphane: **LiquidCrystal I2C** (Frank de Brabander), I2C adresi `0x27`.

LCD'de iki satır:

```text
PIL 12.02V  84%
SARJ OLUYOR
```

Durum metinleri: `SARJ OLUYOR`, `SARJ TAMAM`, `BEKLIYOR`, `GIRIS YOK`.

### Wokwi

- Yayınlanan proje: <https://wokwi.com/projects/482287358725502977>
- Yerel dosyalar: `yazilim/monitor_lcd/diagram.json`, `monitor_lcd.ino`,
  `libraries.txt`
- Simülasyonda LCD, Arduino `5V` çıkışından beslenir. Gerçek kartta LCD VCC
  **LM2596 OUT+ (5,00 V)** üzerinden beslenir; Arduino 5V ile aynı anda
  bağlanmaz.
- Potansiyometreler: `potBat` → 12,0 V pil, `potVin` → 19,0 V giriş temsili.
- Anahtarlar: `sw1` STAT1 (şarj), `sw2` STAT2 (tamam) durumunu değiştirir.

## Gerçek devrede ilk çalıştırma sırası

1. **Pil ve LCD bağlı değilken** 19 V adaptörü J1'e ver.
2. J5 girişine 19 V geldiğini, D1/TVS bölgesinin ısınmadığını kontrol et.
3. LM2596 çıkışını **yüksüz 5,00 V**'a ayarla (J5 OUT+ / OUT−).
4. J6 ve J7 jumperları **takılı değilken** kartı bir kez daha kontrol et.
5. `+VIN_SYS`, VREF (3,3 V), REGN (5 V) ve TS gerilimlerini ölç.
6. NTC'yi J2 pin 3'e bağla; oda sıcaklığında TS ≈ 1,6 V olmalı.
7. J2'ye **3S pil** bağla (polariteyi iki kez kontrol et). İlk denemede
   akımı sınırlı bir güç kaynağı veya uygun sigorta kullan.
8. Şarj akımını ve gerilimini multimetre ile izle; hücre sıcaklığını elle
   kontrol et. Anormal ısınma varsa hemen kes.
9. Arduino'yu USB'den besle, J3'ü tak, LCD'de pil/giriş değerlerini doğrula.

## Üretim / yeniden üretim

```powershell
cd 'C:\SalonAsistan\yatirim_takip\elec-n\Projeler\li-ion-3s-sarj-lcd\kicad'

# Şema (sistem Python'u)
python gen_sch.py
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch erc --output erc.json --severity-error --severity-warning li_ion_3s_sarj_lcd.kicad_sch

# PCB (KiCad Python)
& 'C:\Program Files\KiCad\10.0\bin\python.exe' gen_pcb.py

# DRC
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb drc --output drc.json --format json --severity-all --units mm --refill-zones --save-board li_ion_3s_sarj_lcd.kicad_pcb

# Çıktılar
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch export pdf --output cikti\sema.pdf li_ion_3s_sarj_lcd.kicad_sch
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb export gerbers --output cikti\gerber\ li_ion_3s_sarj_lcd.kicad_pcb
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb export drill --output cikti\gerber\ --format excellon --excellon-units mm --excellon-separate-th li_ion_3s_sarj_lcd.kicad_pcb
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb render --output cikti\gorsel\pcb_ust.png --side top --quality high --background opaque li_ion_3s_sarj_lcd.kicad_pcb
```

Arduino derleme:

```powershell
cd ..\yazilim\monitor_lcd
arduino-cli compile --fqbn arduino:avr:uno .
```

## Klasör yapısı

```text
li-ion-3s-sarj-lcd/
  README.md
  KONU_NOTU.md
  DURUM.md
  kicad/
    design.py                 # tek kaynak: bileşen, net, yerleşim
    gen_sch.py                # şema üretici
    gen_pcb.py                # 4 katman PCB üretici + yönlendirici
    li_ion_3s_sarj_lcd.kicad_sch / .kicad_pcb / .kicad_pro
    cikti/
      sema.pdf, sema/…svg
      malzeme_listesi.csv, bom.csv
      gerber/…                # Gerber + Excellon
      gorsel/…                # 3B render ve katman SVG'leri
  sim/
    sim_tasarim.py
    li_ion_3s_buck.cir, li_ion_3s_ts.cir
    cikti/…png
  yazilim/monitor_lcd/
    monitor_lcd.ino, diagram.json, libraries.txt
  gorsel/
    index.html
    varliklar/…               # site için kopyalar + Gerber ZIP
```

## Sınırlar ve güvenlik

- **Power-path / BATFET yok.** Adaptör çıkarılınca yük pilden beslenir.
- **Hücre dengeleme yok.** 3S paket, dengeli BMS veya dengeleyici ile birlikte
  kullanılmalıdır. Bu kart tek başına BMS değildir.
- **Ters polarite koruması** yalnızca Q1/Q2 ve sigorta ile sınırlıdır; yanlış
  bağlantı öncesi mutlaka kontrol edilmelidir.
- **NTC sıcaklık koruması** yalnızca J2 pin 3'e doğru NTC bağlanırsa çalışır.
  NTC yokken R14 takmak korumayı devre dışı bırakır; bilinçli bir test
  bypass'ıdır.
- **Silk uyarıları** üretim öncesi gözle düzeltilmelidir.
- Bu kart bir **eğitim prototipidir**; ticari ürün, tıbbi cihaz veya güvenlik
  kritik uygulama için uygun değildir.

## Lisans / kaynak

Eğitim amaçlı, Elektronik Akademi projesi. Wokwi projesi herkese açıktır.
Üçüncü taraf kütüphane: LiquidCrystal I2C (Frank de Brabander).
