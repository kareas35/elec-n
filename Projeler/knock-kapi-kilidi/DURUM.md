# DURUM / DEVAM NOTU - Gizli Ritim Kapı Kilidi

> Son güncelleme: 2026-12-03
> Durum: **teslim edildi** (firmware, Wokwi simülasyonu, KiCad şema + PCB,
> BOM, Gerber/drill, galeri).
> Bu dosya projeye kaldığı yerden devam etmek için tutulur.

---

## 1) Proje özeti

- **Amaç:** Kapıya belirli bir ritimde vurarak servo ile açılan eğitim devresi.
- **Kontrolcü:** Arduino Nano (ATmega328P, USB besleme).
- **Giriş:** 27 mm piezo disk → A0.
- **Çıkış:** Servo (MG995/MG996R) → A1; yeşil LED D6, kırmızı LED D4.
- **Ayar:** PROGRAM butonu D2 (0.8 s basılı tut → yeni ritim öğren).
- **Güç:** Arduino USB; servo ayrı 5 V / 2 A + 1000 µF, ortak GND.
- **Wokwi (public):** <https://wokwi.com/projects/482405696113001473>

Proje klasörü:
`C:\SalonAsistan\yatirim_takip\elec-n\Projeler\knock-kapi-kilidi\`

---

## 2) Tamamlananlar

### 2.1 Firmware

- Dosya: `yazilim/knock_kilit/knock_kilit.ino`
- Arduino Nano için derlendi:
  - **6036 bayt (%19) flash**
  - **328 bayt (%16) RAM**
- Özellikler:
  - 5 vuruşlu desen, 0-100 normalizasyon
  - ortalama sapma ≤ 25, tek aralık sapması ≤ 45
  - 60/1023 eşik, 80 ms çınlama bastırma, 400 ms desen bitişi
  - EEPROM'da kalıcı desen (magic + sürüm + 4 bayt)
  - PROGRAM butonuyla 10 s'lik öğrenme penceresi
  - servo 15° kilitli / 105° açık, 4 s sonra otomatik kilit
  - tek vuruşu yok sayma, yanlış desende kırmızı LED + servo red hareketi

### 2.2 Wokwi simülasyonu

- Yerel: `diagram.json`, `wokwi.toml`, `libraries.txt`
- `wokwi-cli lint .` → **No issues found**
- Parçalar: `wokwi-arduino-nano`, 2 × `wokwi-pushbutton` (VURUS / PROGRAM),
  `wokwi-servo`, 2 × LED, 4 × direnç.
- Simülasyon uyarlaması: piezo yerine 5 V → buton → 4.7 kΩ → A0 ve
  1 MΩ GND. Gerçek devrede bu buton/5 V yoktur.
- Wokwi public: <https://wokwi.com/projects/482405696113001473>

**Doğrulanan senaryolar (Wokwi CLI v0.29.1):**

| Senaryo | Beklenen | Sonuç | Log |
|---|---|---|---|
| `scenario_dogru.yaml` | `KAPI ACILDI` | **başarılı**, ortalama sapma 0 | `seri_dogru.log` |
| `scenario_yanlis.yaml` | `REDDEDILDI` | **başarılı**, ortalama sapma 36 | `seri_yanlis.log` |
| `scenario_ogrenme.yaml` | yeni desen + `KAPI ACILDI` | **başarılı**, sapma ≤ 1 | `seri_ogrenme.log` |

Öğrenme senaryosunda yeni desen `100 34 68 100` olarak kaydedildi; aynı
ritim tekrar çalındığında `KAPI ACILDI` alındı.

> Wokwi senaryosunda `wait-serial` sırasında simülasyon saati hızla ilerler.
> Bu nedenle öğrenme moduna girdikten sonra ara `wait-serial` kullanılmaz;
> vuruşlar doğrudan `delay` adımlarıyla verilir. Ayrıca tüm aralıklar
> 400 ms'den kısa olmalıdır, yoksa ilk vuruş tek başına değerlendirilir.

### 2.3 KiCad şema

- Dosya: `kicad/knock_kapi_kilidi.kicad_sch`
- ERC: **0 ihlal** (`kicad/erc.json`)
- Netler doğrulandı:
  - `/+5V_SERVO` → C1.1, J1.1, J2.2
  - `/GND` → C1.2, D1.2, D2.1, D3.1, J1.2, J2.1, PZ1.2, R1.2, SW1.2,
    U1.4, U1.29
  - `/KNOCK_RAW` → D1.1, PZ1.1, R1.1, R2.1
  - `/KNOCK_ADC` → R2.2, U1.19 (A0)
  - `/SERVO_SIG` → J2.3, U1.20 (A1)
  - `/BTN_PROG` → SW1.1, U1.5 (D2)
  - `/LED_G_CTRL` → R3.1, U1.9 (D6); `/LED_G_A` → D2.2, R3.2
  - `/LED_R_CTRL` → R4.1, U1.7 (D4); `/LED_R_A` → D3.2, R4.2
- Çıktılar: `cikti/sema.pdf`, `cikti/sema.png`, `cikti/sema_svg/`

### 2.4 KiCad PCB

- Dosya: `kicad/knock_kapi_kilidi.kicad_pcb`
- **100 × 70 mm, 2 katman** (F.Cu / B.Cu)
- İz 0.20 mm, via 0.60/0.30 mm, ızgara 0.125 mm; DRC 0 ihlal (0.20 mm netclass)
- GND her iki katmanda dolgu; 9 GND via
- Yönlendirme: **13/13 bağlantı, 0 başarısız**
- DRC (`--severity-all`): **0 ihlal, 0 kopuk bağlantı** (`kicad/drc.json`)
- Çıktılar: `cikti/pcb.png`, `pcb.svg`, `pcb_3d.png`, `3d_izometrik.png`,
  `gerber/` (+`FAB.txt`), `drill/`

> Not: Referans karttaki QFN kaçış (fanout) viası bu kartta 2.54 mm THT
> pad'lere çok yakın düştüğü için devre dışı bırakıldı; A* yönlendirici
> pad merkezinden doğrudan başlıyor. Bu sayede kısa devre/clearance
> hataları sıfırlandı.

### 2.5 BOM

- `cikti/bom.csv`, `cikti/malzeme_listesi.csv` (12 satır)
- Öne çıkanlar: Nano, piezo, 1 MΩ, 1N4733A, 4.7 kΩ, 2 × 220 Ω,
  2 × LED, 6 mm buton, 1000 µF/25 V, 2 ve 3 pinli header.

### 2.6 Dokümantasyon / galeri

- `README.md`, `KONU_NOTU.md`, `DURUM.md`
- `gorsel/index.html` — şema/PCB/3B, Wokwi linki, test tablosu, indirmeler
- `gorsel/hazirla.py` — çıktıları kopyalar, Gerber ZIP üretir,
  `simulasyon_kalip.html` içine `knock_kilit.ino` gömüp
  `varliklar/simulasyon.html` yazar
- `gorsel/varliklar/`: şema, PCB, 3B (üst + izometrik), BOM, Gerber ZIP,
  `FAB.txt`, sketch, diagram, seri loglar, çevrimdışı simülasyon.

Çevrimdışı simülasyon headless Chrome + CDP ile otomatik test edildi:
doğru ritim → `açıldı`, yanlış ritim → `reddedildi`, öğrenme →
`kaydedildi` ve öğrenilen ritim tekrar `açıldı`; JS hatası yok.

---

## 3) Doğrulama komutları

```powershell
# Firmware
cd 'C:\SalonAsistan\yatirim_takip\elec-n\Projeler\knock-kapi-kilidi\yazilim\knock_kilit'
arduino-cli compile --fqbn arduino:avr:nano --output-dir build knock_kilit.ino

# Wokwi senaryoları (token gerekir)
$env:WOKWI_CLI_TOKEN = 'wok_...'
wokwi-cli . --scenario scenario_dogru.yaml   --timeout 45000
wokwi-cli . --scenario scenario_yanlis.yaml  --timeout 45000
wokwi-cli . --scenario scenario_ogrenme.yaml --timeout 45000

# Şema + ERC
cd ..\..\kicad
python gen_sch.py
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch erc --severity-all -o erc.json --format json knock_kapi_kilidi.kicad_sch

# PCB + DRC
& 'C:\Program Files\KiCad\10.0\bin\python.exe' gen_pcb.py
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb drc --severity-all -o drc.json --format json knock_kapi_kilidi.kicad_pcb
```

---

## 4) Kalan işler / sınırlar

- **Gerçek donanım testi yapılmadı.** Wokwi simülasyonu piezo darbesini
  birebir modellemez; gerçek kapıda eşik (60) ve `MIN_KNOCK_MS` (80 ms)
  yeniden ayarlanmalıdır.
- Servo mekanik montajı, kapı kilidi dili ve yayı gerçek kapıda test
  edilmelidir; servo gücü yetmezse daha güçlü servo veya farklı mekanizma
  gerekir.
- Piezo kablosu kapı içinden geçirilirken ekranlı kablo ve kısa yol
  önerilir; gürültülü ortamda yanlış tetiklenme artabilir.
- 3B render "basic/high" kalitede alındı; üretim öncesi KiCad 3B görünüm ve
  Gerber kontrolü gözle yapılmalıdır.
- Bu tasarım üretim/UL/CE onayına sahip değildir.

## 5) Devam ederken ilk bakılacak dosyalar

1. `yazilim/knock_kilit/knock_kilit.ino` - eşik/tolerans/öğrenme
2. `yazilim/knock_kilit/scenario_ogrenme.yaml` - Wokwi öğrenme testi
3. `kicad/design.py` - bileşen/net/yerleşim tek kaynağı
4. `kicad/gen_pcb.py` - 2 katman router
5. `README.md` - kullanım ve güvenlik
