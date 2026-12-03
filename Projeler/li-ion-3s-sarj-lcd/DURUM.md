# DURUM / DEVAM NOTU — 3S Li-Ion Şarj + 4 Uçlu I2C LCD

> Son güncelleme: 2026-12-02
> Durum: **teslim edildi** (şema, BOM, PCB, 3B, simülasyon, Wokwi, galeri).
> Bu dosya, projeye ileride kaldığı yerden devam etmek için tutulur.

---

## 1) Proje özeti

- **Amaç:** 12 V (3S) Li-Ion pil şarj devresi + 4 uçlu I2C LCD monitörü.
- **Kontrolcü:** TI **BQ24610** (24 pin VQFN, 4×4 mm, 0,5 mm pitch).
- **Giriş:** 19 V / 4 A adaptör (17–24 V aralığı).
- **Çıkış:** 12,60 V CV, 2,0 A CC, 0,30 A ön şarj, ~5,2 saat zamanlayıcı.
- **Monitör:** Arduino Uno + 16×2 I2C LCD + LM2596 5 V modül.
- **Güvenlik:** Deneysel/eğitim kartı. Üretim, UL/CE/test onayı yok.
- **Wokwi (public):** <https://wokwi.com/projects/482287358725502977>

Proje klasörü:
`C:\SalonAsistan\yatirim_takip\elec-n\Projeler\li-ion-3s-sarj-lcd\`

---

## 2) Tamamlananlar

### 2.1 Şema
- 81 bileşen (4 montaj deliği + 6 PWR_FLAG dahil), tek A1 sayfa.
- ERC: **0 hata, 0 uyarı** (`kicad/erc.json`).
- Güç yolu: J1 → F1 3 A → R1 (RAC 10 mΩ) → Q1/Q2 back-to-back PMOS →
  `+VIN_SYS`.
- VCC, `DIODE_OR` noktasından R4 10 Ω ile beslenir.
- BATDRV (pin 23) kullanılmıyor → NC. Power path / BATFET yok.

### 2.2 Elektriksel değerler
| Parametre | Değer | Formül / not |
|---|---|---|
| VFB | 500 k / 100 k | 2,1 V × 6 = **12,60 V**, C10 22 pF |
| ISET1 | 100 k / 13,7 k | 0,398 V → 1,99 A |
| ISET2 | 100 k / 10 k | 0,300 V → 0,30 A |
| ACSET | 100 k / 32,4 k | 0,807 V → 4,0 A |
| TS | 9,31 k / 430 k + 103AT | pencere **1,0–41,1 °C** |
| TTC | 56 nF | ~5,2 saat |
| L1 / CO | 6,8 µH / 120 µF | 600 kHz, ΔIL ~1,1 A |
| RSR / RAC | 10 mΩ (2512) | 1 W |

### 2.3 Simülasyon
- `sim/sim_tasarim.py` çalışır; ngspice gerekmez.
- Şarj profili: 1,21 saat, tepe 2,0 A.
- Buck: ΔIL ≈ 1,12 A, ΔVo ≈ 26 mV.
- NTC: 1,0–41,1 °C.
- Verim: ~%96,6.
- `li_ion_3s_buck.cir`, `li_ion_3s_ts.cir` ngspice için hazır; bu makinede
  `ngspice.exe` yok.

### 2.4 PCB
- **130 × 100 mm, 4 katman**: F.Cu / In1 GND / In2 sinyal / B.Cu.
- İz 0,15 mm, boşluk 0,10 mm, via **0,40/0,20 mm**.
- Izgara 0,125 mm; U1 (64, 44), C12 (73, 40).
- **Yönlendirme: 102/102 bağlantı, 0 başarısız.**
- SMD GND pad'lerinin tamamına arka GND düzlemine via eklendi (36 via).
- U1 altında 9 termal via.
- DRC (`--refill-zones --save-board`):
  - **0 clearance**
  - **0 unconnected**
  - **0 kısa / elektriksel hata**
  - 24 kozmetik uyarı: 9 silk_overlap, 6 silk_over_copper,
    8 via_dangling, 1 silk_edge_clearance.
- `via_dangling` uyarıları kullanılmayan kaçış viası kalıntılarıdır; elektriksel
  bağlantıyı etkilemez. İstenirse `gen_pcb.py` içinde kullanılmayan fanout
  viası + izi temizlenebilir.

### 2.5 Çıktılar
- `kicad/cikti/sema.pdf`, `kicad/cikti/sema/*.svg`
- `kicad/cikti/bom.csv`, `kicad/cikti/malzeme_listesi.csv` (45 satır, 71 parça)
- `kicad/cikti/gerber/` (F/B/In1/In2, mask, paste, silk, Edge.Cuts,
  PTH + NPTH drill)
- `kicad/cikti/gorsel/`: `pcb_ust.png`, `pcb_izometrik.png`, `pcb_alt.png`,
  `pcb_f.svg`, `pcb_b.svg`

### 2.6 Yazılım / Wokwi
- `yazilim/monitor_lcd/monitor_lcd.ino` — Arduino Uno, I2C LCD 0x27.
- `diagram.json` — Uno + I2C LCD + 2 pot + 2 slide switch.
- `libraries.txt` — `LiquidCrystal I2C`.
- Arduino derlemesi başarılı: 8584 bayt (%26), 592 bayt RAM (%28).
- Wokwi lint: **temiz**.
- **Wokwi public yayınlandı:** <https://wokwi.com/projects/482287358725502977>
- Simülasyonda doğrulanan seri çıktı: `Vbat=12.02 Vin=18.97
  STAT1=1 STAT2=0` → LCD `PIL 12.02V 84%` / `SARJ OLUYOR`.

### 2.7 Dokümantasyon / site
- `README.md`, `KONU_NOTU.md`, `DURUM.md`
- `gorsel/index.html` (galeri)
- `gorsel/varliklar/` (render, SVG, PDF, CSV, ZIP, Wokwi ekran görüntüsü)
- `elec-n/index.html` → `#projeler` kartı eklendi
- `elec-n/sitemap.xml` → galeri URL'si eklendi

---

## 3) Önemli dosyalar

| Dosya | İçerik |
|---|---|
| `kicad/design.py` | **Tek kaynak**: bileşenler, netler, PCB yerleşimi, notlar |
| `kicad/gen_sch.py` | `design.py` → `.kicad_sch` |
| `kicad/gen_pcb.py` | `design.py` → 4 katman `.kicad_pcb`, A* yönlendirici |
| `kicad/li_ion_3s_sarj_lcd.kicad_sch` | ERC temiz şema |
| `kicad/li_ion_3s_sarj_lcd.kicad_pcb` | 102/102 bağlı, DRC elektriksel temiz |
| `kicad/li_ion_3s_sarj_lcd.kicad_pro` | net sınıfı, DRC kuralları |
| `kicad/drc.json` | güncel DRC kayıtları |
| `sim/sim_tasarim.py` | sayısal simülasyon |
| `yazilim/monitor_lcd/monitor_lcd.ino` | Arduino kodu |
| `yazilim/monitor_lcd/diagram.json` | Wokwi diyagramı |
| `gorsel/index.html` | galeri |

---

## 4) Yeniden üretim komutları

```powershell
cd 'C:\SalonAsistan\yatirim_takip\elec-n\Projeler\li-ion-3s-sarj-lcd\kicad'

# Şema + ERC (sistem Python)
python gen_sch.py
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch erc --output erc.json --severity-error --severity-warning li_ion_3s_sarj_lcd.kicad_sch

# PCB (KiCad Python)
& 'C:\Program Files\KiCad\10.0\bin\python.exe' gen_pcb.py

# DRC
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb drc --output drc.json --format json --severity-all --units mm --refill-zones --save-board li_ion_3s_sarj_lcd.kicad_pcb

# Çıktılar
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch export pdf --output cikti\sema.pdf li_ion_3s_sarj_lcd.kicad_sch
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch export svg --output cikti\sema li_ion_3s_sarj_lcd.kicad_sch
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb export gerbers --output cikti\gerber\ li_ion_3s_sarj_lcd.kicad_pcb
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb export drill --output cikti\gerber\ --format excellon --excellon-units mm --excellon-separate-th li_ion_3s_sarj_lcd.kicad_pcb
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb render --output cikti\gorsel\pcb_ust.png --side top --quality high --background opaque li_ion_3s_sarj_lcd.kicad_pcb
```

Arduino:

```powershell
cd ..\yazilim\monitor_lcd
arduino-cli compile --fqbn arduino:avr:uno .
```

---

## 5) Bilinen sınırlar / notlar

- **Power-path / BATFET yok**; adaptör çıkarılınca yük pilden beslenir.
- **Hücre dengeleme yok**; 3S paket BMS/dengeleyici ile kullanılmalı.
- **NTC yoksa şarj başlamaz** (TS soğuk görür). R14 DNP; takılırsa koruma
  devre dışı kalır.
- **Silk uyarıları** üretim öncesi gözle düzeltilmeli.
- `gen_pcb.py` içindeki `_debug_map()` yalnızca hata ayıklama içindir.
- Wokwi CLI tokeni (`~/.wokwi/user.tok`) API'de `Unauthorized` veriyor; web
  oturumu ile yayınlama yapıldı. CLI ile simülasyon için Wokwi CI tokeni
  gerekir.
- Görsel modeli bu oturumda görüntü gösteremediği için render'lar dosya
  boyutu/DRC ile doğrulandı; galeri tarayıcıda açıldığında gözle kontrol
  edilmelidir.

---

## 6) İleride yapılabilecekler (opsiyonel)

1. Kullanılmayan 8 kaçış viasını ve iz kalıntısını temizle → `via_dangling: 0`.
2. Silk yazılarını yeniden konumlandır → `silk_*: 0`.
3. BATFET / power-path ve hücre dengeleme ekle (yeni revizyon).
4. Termal kamera / yük testi ile gerçek verim ve sıcaklık ölçümü.
5. 3D kutu (enclosure) tasarımı.

---

## 7) Devam cümlesi

> "DURUM.md'yi oku ve kaldığın yerden devam et."

Teslim tamamlandığı için önce yeni bir hedef belirlenmeli; aksi halde proje
olduğu gibi bırakılabilir.
