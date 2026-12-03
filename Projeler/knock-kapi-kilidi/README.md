# Gizli Ritim Kapı Kilidi (Secret Knock Door Lock)

Elektronik Akademi yolu: `Projeler/knock-kapi-kilidi/`

Kaynak klasör: `C:\SalonAsistan\yatirim_takip\elec-n\Projeler\knock-kapi-kilidi`

> **DENEYSEL EĞİTİM DEVRESİ.** Bu bir güvenlik kilidi değildir; ritmi duyan
> herkes taklit edebilir. Gerçek kapıda mutlaka yedek anahtar bulundurun.
> Kapı montajı, servo gücü ve kablolama yetişkin gözetiminde yapılmalıdır.
> Wokwi simülasyonu gerçek piezo/darbe davranışını birebir modellemez.

## Kısa özet

- **Kontrolcü:** Arduino Nano (ATmega328P, USB'den beslenir)
- **Giriş:** 27 mm piezo disk → A0 (darbe algılama)
- **Çıkış:** MG995/MG996R servo → A1 (sinüs, 15° kilitli / 105° açık)
- **Gösterge:** yeşil LED D6 (doğru), kırmızı LED D4 (yanlış)
- **Ayar:** PROGRAM butonu D2 (basılı tut → yeni ritim öğren)
- **Ritim:** 5 vuruş, aralıklar 0-100 ölçeğine normalize edilir
- **Varsayılan desen:** `100 40 60 100` ≈ 300 / 120 / 180 / 300 ms
- **Kart:** 100 × 70 mm, **2 katman**, ERC **0**, DRC **0**
- **Wokwi (yayında):** <https://wokwi.com/projects/482405696113001473>

## Nasıl çalışır?

1. Piezo disk kapıya vurulduğunda kısa bir gerilim darbesi üretir.
2. A0 bu darbeyi okur; eşik **60/1023**'tür. Aynı vuruşun çınlaması
   **80 ms** içinde yutulur.
3. Vuruşlar arasındaki süreler ölçülür. Son vuruştan sonra **400 ms**
   sessizlik olursa desen tamamlanmış sayılır.
4. Desen, en uzun aralık **100** olacak şekilde normalize edilir.
5. Kayıtlı desenle karşılaştırılır:
   - ortalama sapma ≤ **25** ve
   - hiçbir aralığın sapması > **45** değilse kapı açılır.
6. Servo **105°**'ye döner, yeşil LED yanar, **4 s** sonra tekrar kilitlenir.
7. Yanlış desende kırmızı LED yanar ve servo 3 kez kısa "red" hareketi yapar.

Tek vuruş (yanlışlıkla kapıya çarpma) yok sayılır. 5'ten az/çok vuruş da
reddedilir.

## Pin haritası (Arduino Nano)

| Nano pini | Bağlantı | Not |
|---|---|---|
| **A0** | Piezo sinyal düğümü | 1 MΩ GND, 5.1 V zener, 4.7 kΩ seri |
| **A1** | Servo sinyal (turuncu) | PWM |
| **D2** | PROGRAM butonu | Diğer bacak GND, dahili pull-up |
| **D4** | 220 Ω → kırmızı LED | Yanlış ritim |
| **D6** | 220 Ω → yeşil LED | Doğru ritim |
| **GND** | Ortak GND | Servo GND dahil |
| **5V** | **Kullanılmaz** | USB beslemesi yeterli; harici 5 V bağlamayın |

### Piezo giriş koruması

```text
Piezo (+) ──┬── 4.7 kΩ ── A0
            │
           1 MΩ
            │
           GND

Piezo (+) ──┤>├── GND     5.1 V zener (1N4733A)
            katot sinyalde
```

- **1 MΩ** piezo üzerindeki yükü boşaltır (sinyal sıfıra döner).
- **5.1 V zener** A0'a giden darbeyi klemp eder; katodu (bantlı uç) sinyal
  tarafına bakmalıdır.
- **4.7 kΩ** seri direnç A0'a giren akımı sınırlar.

## Güç

- Arduino **USB**'den beslenir.
- Servo **ayrı 5 V / 2 A** adaptörden beslenir; servo kablosuna yakın
  **1000 µF / 25 V** tampon kondansatör konur.
- **GND'ler ortaktır:** Arduino GND = servo adaptörü GND.
- Arduino'nun **5V pinine harici 5 V vermeyin.** USB ile aynı anda ikinci
  bir 5 V kaynağı bağlamak regülatörü ve USB portunu bozabilir.

## Wokwi simülasyonu

Yayınlanan proje: <https://wokwi.com/projects/482405696113001473>

Yerel dosyalar `yazilim/knock_kilit/` altındadır:

| Dosya | Açıklama |
|---|---|
| `knock_kilit.ino` | Arduino Nano firmware'i |
| `diagram.json` | Wokwi devresi |
| `wokwi.toml` | Derlenmiş hex/elf yolları |
| `libraries.txt` | `Servo` kütüphanesi |
| `scenario_dogru.yaml` | Doğru ritim → `KAPI ACILDI` |
| `scenario_yanlis.yaml` | Yanlış ritim → `REDDEDILDI` |
| `scenario_ogrenme.yaml` | Yeni ritim öğren + tekrar aç |

### Simülasyondaki uyarlama

Wokwi'de piezo yerine **VURUS** adlı bir pushbutton kullanılır:

```text
Nano 5V ── VURUS butonu ── 4.7 kΩ ── A0 ── 1 MΩ ── GND
```

Bu, gerçek piezo darbesini temsil eden **simülasyon uyarlamasıdır**. Gerçek
devrede buton ve 5 V yoktur; piezo kendi gerilimini üretir. Wokwi'de 5.1 V
zener de bulunmaz (simülasyon darbesi zaten 5 V'tur).

### Senaryoları çalıştırma

```powershell
cd 'C:\SalonAsistan\yatirim_takip\elec-n\Projeler\knock-kapi-kilidi\yazilim\knock_kilit'

arduino-cli compile --fqbn arduino:avr:nano --output-dir build knock_kilit.ino

$env:WOKWI_CLI_TOKEN = 'wok_...'   # https://wokwi.com/dashboard/ci
wokwi-cli . --scenario scenario_dogru.yaml   --timeout 45000
wokwi-cli . --scenario scenario_yanlis.yaml  --timeout 45000
wokwi-cli . --scenario scenario_ogrenme.yaml --timeout 45000
```

Doğrulanan seri çıktılar `seri_dogru.log`, `seri_yanlis.log`,
`seri_ogrenme.log` dosyalarındadır. Üç senaryo da **başarılıdır**.

> Not: Wokwi senaryosunda simülasyon saati `wait-serial` sırasında hızla
> ilerler. Öğrenme modu 10 s'lik penceresi bu yüzden senaryoda ara
> `wait-serial` ile beklenmez; vuruşlar doğrudan `delay` adımlarıyla verilir.

### Çevrimdışı simülasyon (tarayıcı)

`gorsel/varliklar/simulasyon.html` internet/CDN gerektirmez ve
`knock_kilit.ino` metnini içine gömer. Eşik, tolerans ve süreler kod
metninden okunur.

- Vuruş: fareyle **KAPIYA VUR** veya **boşluk** tuşu.
- **Demo: doğru / yanlış ritim** düğmeleri otomatik vuruş dizisi çalar.
- PROGRAM butonunu 0.8 s basılı tutunca öğrenme modu başlar; desen
  tarayıcı `localStorage`'ına yazılır.
- `EEPROM'u sil` varsayılan desene döner.

HTML'i yeniden üretmek için: `python gorsel/hazirla.py`.

## Arduino ile derleme / yükleme

```powershell
cd 'C:\SalonAsistan\yatirim_takip\elec-n\Projeler\knock-kapi-kilidi\yazilim\knock_kilit'

arduino-cli compile --fqbn arduino:avr:nano knock_kilit.ino
arduino-cli upload  --fqbn arduino:avr:nano -p COM5 knock_kilit.ino
```

Son derleme: **6036 bayt (%19) flash**, **328 bayt (%16) RAM**.

Gerekli kütüphane: Arduino'nun dahili **Servo** kütüphanesi.

## Kullanım

1. Güç verildiğinde seri portta `Aktif desen: 100 40 60 100` görünür.
2. Kapıya varsayılan ritmi 5 vuruşla çal.
3. Doğruysa servo açar, yeşil LED yanar; 4 s sonra kapanır.
4. Yeni ritim için PROGRAM butonuna **~0.8 s** basılı tut.
   - İki LED hızlı yanıp söner.
   - 10 s içinde 5 vuruş yap.
   - Desen EEPROM'a yazılır ve `YENI DESEN KAYDEDILDI.` yazılır.
5. Öğrenme sırasında aralıklar **400 ms'den kısa** olmalıdır; aksi halde
   ilk vuruş tek başına değerlendirilip yok sayılır.

## KiCad

- Şema: `kicad/knock_kapi_kilidi.kicad_sch`
- ERC: **0 ihlal** (`kicad/erc.json`)
- PCB: `kicad/knock_kapi_kilidi.kicad_pcb`
- **100 × 70 mm, 2 katman** (F.Cu / B.Cu)
- İz **0.20 mm**, via **0.60/0.30 mm**; DRC **0 ihlal** (0.20 mm netclass)
- Yönlendirme: **13/13 bağlantı, 0 başarısız**
- DRC: **0 ihlal, 0 kopuk bağlantı** (`kicad/drc.json`)
- GND her iki katmanda dolgu; 9 adet GND via

### Çıktılar (`kicad/cikti/`)

| Dosya | Açıklama |
|---|---|
| `sema.pdf`, `sema.png`, `sema_svg/` | Şema |
| `pcb.png`, `pcb.svg` | PCB 2B |
| `pcb_3d.png`, `3d_izometrik.png` | PCB 3B üst / izometrik |
| `bom.csv`, `malzeme_listesi.csv` | Malzeme listesi |
| `gerber/` | Üretim Gerber + `.gbrjob` + `FAB.txt` |
| `drill/` | Excellon delik dosyası |

### Yeniden üretim

```powershell
cd 'C:\SalonAsistan\yatirim_takip\elec-n\Projeler\knock-kapi-kilidi\kicad'

python gen_sch.py
python gen_bom.py
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch erc --severity-all -o erc.json --format json knock_kapi_kilidi.kicad_sch
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch export pdf -o cikti\sema.pdf knock_kapi_kilidi.kicad_sch

& 'C:\Program Files\KiCad\10.0\bin\python.exe' gen_pcb.py
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb drc --severity-all -o drc.json --format json knock_kapi_kilidi.kicad_pcb
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb export gerbers -o cikti\gerber knock_kapi_kilidi.kicad_pcb
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb export drill -o cikti\drill\ --format excellon --excellon-units mm knock_kapi_kilidi.kicad_pcb
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb export svg --mode-single -o cikti\pcb.svg -l 'F.Cu,B.Cu,F.Silkscreen,Edge.Cuts' --page-size-mode 2 knock_kapi_kilidi.kicad_pcb
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb render -o cikti\pcb_3d.png --width 1800 --height 1200 --quality high knock_kapi_kilidi.kicad_pcb
python cikti\svg2png.py

cd ..
python gorsel\hazirla.py
```

## Malzeme listesi (öne çıkanlar)

| Referans | Değer | Kılıf / not |
|---|---|---|
| U1 | Arduino Nano | modül, USB besleme |
| PZ1 | 27 mm piezo disk | kapı iç yüzüne yapıştırılır |
| R1 | 1 MΩ | piezo yük direnci |
| D1 | 1N4733A 5.1 V zener | A0 klempi, katot sinyalde |
| R2 | 4.7 kΩ | A0 seri direnç |
| R3, R4 | 220 Ω | LED seri dirençleri |
| D2, D3 | 5 mm LED | yeşil / kırmızı |
| SW1 | 6 mm buton | PROGRAM |
| C1 | 1000 µF / 25 V | servo tamponu |
| J1 | 2 pin | 5 V / 2 A adaptör |
| J2 | 3 pin | servo (GND / +5V / SIG) |
| — | MG995 / MG996R | servo (kart dışı) |

Tam liste: `kicad/cikti/malzeme_listesi.csv`.

## Klasör yapısı

```text
knock-kapi-kilidi/
  README.md
  KONU_NOTU.md
  DURUM.md
  kicad/
    design.py          # tek kaynak: bileşen, net, yerleşim, notlar
    gen_sch.py         # şema üretici
    gen_pcb.py         # 2 katman PCB üretici + A* yönlendirici
    gen_bom.py         # BOM üretici
    knock_kapi_kilidi.kicad_sch / .kicad_pcb / .kicad_pro
    cikti/
      sema.pdf, sema.png, pcb.png, pcb_3d.png, 3d_izometrik.png
      bom.csv, malzeme_listesi.csv
      gerber/ (FAB.txt dahil), drill/
  yazilim/knock_kilit/
    knock_kilit.ino
    diagram.json, wokwi.toml, libraries.txt
    scenario_dogru.yaml, scenario_yanlis.yaml, scenario_ogrenme.yaml
    seri_dogru.log, seri_yanlis.log, seri_ogrenme.log
  gorsel/
    index.html             # görsel özet / galeri
    hazirla.py             # varlıkları ve simülasyonu üretir
    simulasyon_kalip.html  # sketch gömülen şablon
    varliklar/             # kopyalanmış çıktılar + simulasyon.html + GERBER.zip
```

## Sınırlar ve güvenlik

- Ritim gizliliği zayıf bir yöntemdir; ses kaydı veya tekrar ile taklit edilebilir.
- Piezo + tek eşik algılama, gürültülü ortamda yanlış tetiklenebilir.
- Servo, kapı kilidi mekanizmasını zorlayabilir; mekanik montajı ve gücü
  gerçek kapıda test etmeden bırakmayın.
- 5 V / 2 A adaptörün polaritesini ve ortak GND'yi iki kez kontrol edin.
- Bu tasarım üretim, UL/CE veya laboratuvar onayına sahip değildir.
