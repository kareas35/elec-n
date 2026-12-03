# 3S Li-Ion Şarj + 4 Uçlu I2C LCD Monitör — konu notu

## İstek

12 V (3S) Li-Ion pil paketi için ayarlanabilir bir şarj devresi hazırlanması;
şema, malzeme listesi, PCB, 3B görünüm, simülasyon ve Arduino/Wokwi monitörünün
birlikte teslim edilmesi. Monitörde yerleşik **4 uçlu I2C LCD**
(`VCC, GND, SDA, SCL`) kullanılması.

## Kapsam ve sınır

- 3S Li-Ion: **9,0 V boş – 12,6 V dolu**, nominal 11,1 V.
- Şarj: **12,60 V CV / 2,0 A CC**, 0,30 A ön şarj.
- Giriş: **19 V / 4 A** adaptör (17–24 V aralığı).
- Monitör: Arduino Uno + 16×2 I2C LCD + LM2596 5 V modül.
- Bu bir **deneysel eğitim kartıdır**. Üretim, UL/CE, hücre dengeleme veya
  BMS onayı yoktur. Gerçek pilde kullanım öncesi ölçüm ve gözetim şarttır.

## Neden BQ24610?

BQ24610 tek çipte şunları verir:

1. Ön şarj → CC → CV geçişi,
2. giriş akımı sınırı (adaptörü korur),
3. NTC ile sıcaklık penceresi,
4. şarj zamanlayıcısı,
5. STAT1 / STAT2 / PG durum çıkışları,
6. 600 kHz senkron buck sürüşü.

Alternatif olarak ayrı buck + ayrı şarj denetleyicisi kurmak daha çok parça,
daha çok ayar ve daha fazla hata noktası demek olurdu.

## Hesap özeti

### Şarj gerilimi (VFB)

BQ24610 VFB referansı 2,1 V'tur. 500 k / 100 k bölücü:

```text
VOUT = 2,1 V × (1 + 500k/100k) = 2,1 × 6 = 12,60 V
```

C10 (22 pF) VFB–SRN arasında besleme/geri besleme filtresidir.

### Hızlı şarj akımı (ISET1)

```text
VISET1 = 3,3 V × 13,7k / (100k + 13,7k) ≈ 0,398 V
ICHG   = VISET1 / (10 × RSR) = 0,398 / (10 × 0,010) ≈ 1,99 A
```

### Ön şarj akımı (ISET2)

```text
VISET2 = 3,3 V × 10k / 110k ≈ 0,300 V
IPRE   = 0,300 / 0,10 ≈ 0,30 A
```

### Giriş akımı limiti (ACSET)

```text
VACSET = 3,3 V × 32,4k / 132,4k ≈ 0,807 V
IIN    ≈ 0,807 / (10 × 0,010) ≈ 4,0 A
```

### Sıcaklık penceresi (TS)

103AT NTC (10 k @ 25 °C, B ≈ 3435) + 9,31 k üst / 430 k alt direnç:

- Soğuk eşiği: TS ≈ %73,5 VREF → yaklaşık **+1 °C**
- Sıcak eşiği: TS ≈ %37,0 VREF → yaklaşık **+41 °C**

Pencere dışında BQ24610 şarjı durdurur. NTC bağlı değilse TS yükselir ve çip
"soğuk" görüp şarjı başlatmaz; bu bilinçli güvenli davranıştır. NTC olmadan
test edilecekse R14 (10 k, DNP) takılabilir; bu korumayı devre dışı bırakır.

### Zamanlayıcı (TTC)

```text
t = 5,6 dk/nF × 56 nF ≈ 314 dk ≈ 5,2 saat
```

### Buck (600 kHz)

```text
D ≈ VOUT / VIN = 12,6 / 19 ≈ 0,66
ΔIL ≈ VOUT × (1 − D) / (L × fSW)
    ≈ 12,6 × 0,34 / (6,8 µH × 600 kHz) ≈ 1,05 A
ΔVo ≈ ΔIL × ESR ≈ 1,1 A × 5 mΩ ≈ 5,5 mV  (ESR)
     + kapasitif katkı → toplam ~26 mV
```

## Güç yolu ve koruma

```text
J1 → F1 3A → R1 10mΩ → Q1 ACFET → DIODE_OR → Q2 RBFET → +VIN_SYS
                     ↘ ACP/ACN (BQ24610 giriş algılama)
D1 SMBJ24CA: giriş TVS
F2 0,5A: monitör kolu sigortası
```

- Q1/Q2 kapıları ACDRV'den 1 kΩ ile sürülür; adaptör ile sistem arasında geri
  akım bloklanır.
- VCC, `DIODE_OR` noktasından 10 Ω + 1 µF ile beslenir (datasheet önerisi).
- `BATDRV` (pin 23) kullanılmıyor: ayrı BATFET/power-path yok. Bu nedenle
  adaptör çıkarılınca yük pilden beslenir. Tasarımın bilinen sadeleştirmesidir.

## PCB kararları

- **4 katman**: F.Cu / In1 GND düzlemi / In2 sinyal / B.Cu. 0,5 mm pitch
  QFN-24'ün kaçışlarını 2 katmanda temiz çıkarmak zor olduğu için 4 katman
  seçildi.
- Kart **130 × 100 mm**; M3 montaj delikleri (6,4), (124,5), (6,95), (124,95).
- İz 0,15 mm, boşluk 0,10 mm, via 0,40/0,20 mm. JLCPCB'in standart
  sınırlarının içinde.
- U1'in her fonksiyonel pini için kademeli kaçış izi + via; komşu vias
  0,86 mm aralıkla yerleşir.
- SMD GND pad'lerinin tamamına arka katman GND düzlemine inen via eklendi;
  böylece F.Cu'daki ada oluşumları DRC'de "unconnected" bırakmıyor.
- DRC: **0 clearance, 0 unconnected, 0 kısa**. Kalan 24 kayıt yalnızca
  silk/via kozmetik uyarısıdır.

## Monitör

### Gerilim bölücüler

```text
A0: 100 k / 20 k → oran 6,00   (12,6 V → 2,10 V)
A1: 100 k / 22 k → oran 5,545  (19,0 V → 3,43 V)
```

Her iki hatta 100 nF filtre (C22, C23) vardır. Arduino 10-bit ADC, 5,00 V
referans varsayımıyla çalışır; gerçek ölçümde `VREF` kalibre edilmelidir.

### STAT pinleri

BQ24610 STAT1/STAT2 açık kollektör benzeri çıkışlardır. Kartta 100 k pull-up
(R27/R28) vardır. Arduino `INPUT_PULLUP` ile okur:

- STAT1 LOW → şarj sürüyor
- STAT2 LOW → şarj tamamlandı
- İkisi de HIGH → bekleme / giriş yok

### LCD bağlantısı

| LCD | Bağlantı |
|---|---|
| VCC | J4 pin 1 (`+5V`, LM2596 çıkışı) |
| GND | J4 pin 2 (ortak GND) |
| SDA | J4 pin 3 → Arduino A4 |
| SCL | J4 pin 4 → Arduino A5 |

I2C adresi çoğu backpack'te `0x27`; bazılarında `0x3F`. Kodda `0x27` tanımlı.

### Jumper kullanımı

- **J6 (UNO 5V JUMPER):** Arduino 5V ile kartın `+5V` rayını birleştirir.
  Arduino USB'den beslenirken takılabilir; iki farklı 5 V kaynağını paralel
  bağlamamak için LM2596 çıkışı varken dikkat edilmelidir.
- **J7 (MONITOR JUMPER):** Monitör kolunu pil geriliminden ayırır. İlk
  testlerde takılı olmaması, kartın ana şarj bölümünü monitörden bağımsız
  doğrulamayı kolaylaştırır.

## Simülasyon

`sim/sim_tasarim.py` ngspice gerektirmeyen sayısal bir modeldir:

- şarj profili: ön şarj → CC → CV → sonlanma, ~1,21 saat
- buck: ΔIL ≈ 1,12 A, ΔVo ≈ 26 mV
- NTC: 1,0–41,1 °C penceresi
- verim: ~%96,6

`li_ion_3s_buck.cir` ve `li_ion_3s_ts.cir` ngspice netlist'leri ayrıca hazırdır;
ngspice kurulu makinede `ngspice -b <dosya>` ile koşturulabilir. Bu makinede
`ngspice.exe` bulunmadığı için grafikler sayısal modelden üretilmiştir.

## Wokwi

- Yayınlanan proje: <https://wokwi.com/projects/482287358725502977>
- Arduino Uno + I2C LCD + 2 potansiyometre + 2 slide switch.
- `potBat` 12,0 V pili, `potVin` 19,0 V girişi temsil eder.
- `sw1` STAT1, `sw2` STAT2 durumunu değiştirir.
- Kütüphane: **LiquidCrystal I2C**.
- Wokwi'de LCD Arduino `5V`'undan beslenir; gerçek kartta LM2596 çıkışından
  beslenir. Simülasyon, LM2596'ın yerini tutmaz.

## İlk çalıştırma kontrol listesi

1. Palet/PCB'de kısa devre kontrolü (özellikle `+VIN_SYS`, `SW`, `SRN`, GND).
2. 19 V adaptörü akım sınırlı kaynaktan ver; D1 ve Q1/Q2 ısınmasını izle.
3. VREF ≈ 3,3 V, REGN ≈ 5 V, VCC ≈ 19 V (R4 sonrası) ölç.
4. TS ≈ 1,6 V (25 °C, NTC bağlı) ölç. NTC yoksa şarj başlamamalı.
5. J2'ye 3S pil bağla; ilk anda ön şarj/CC akımını ve polariteyi doğrula.
6. Hücre gerilimleri arasındaki fark 50 mV'u aşıyorsa **şarj etme**; önce
   dengeleme/BMS uygula.
7. Sıcaklık 45 °C'yi geçerse veya hücrelerden biri 4,25 V'u aşarsa kes.
8. Monitörü en son devreye al; A0/A1 kalibrasyonunu multimetre ile yap.

## Güvenlik

- Li-Ion hücreler yanlış gerilim/akımda **yangın ve patlama** riski taşır.
- Bu kart BMS değildir; hücre dengeleme, aşırı deşarj ve kısa devre koruması
  yoktur.
- Ters polarite, yanlış NTC, yanlış VFB direnci veya yetersiz soğutma kalıcı
  hasara yol açar.
- Kart yalnızca gözetim altında, uygun yangın önlemiyle test edilmelidir.
- Ticari/medikal/otomotiv kullanım için uygun değildir.

## Kararların özeti

| Karar | Gerekçe |
|---|---|
| BQ24610 | Tek çipte CC/CV, NTC, zamanlayıcı, STAT |
| 4 katman PCB | QFN-24 kaçışları ve GND düzlemi |
| 130×100 mm | El lehimleme + terminal bloklar + M3 delikler |
| 600 kHz | Küçük L1, kabul edilebilir kayıp |
| 10 mΩ sensör | 2 A'da 20 mV, kayıp ≈ 40 mW |
| I2C LCD | 4 pin, kolay montaj, Wokwi desteği |
| LM2596 modül | Hazır 5 V, araştırma/deneme için pratik |
| Wokwi | Kod + bağlantı doğrulaması, gerçek güç katı simüle edilmez |
