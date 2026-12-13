# KONU NOTU — 220 V / 30 W Havya Isı Kontrolü

**Tarih:** 12 Aralık 2026
**Durum:** Şema, PCB yerleşimi, firmware, Python modeli ve interaktif simülasyon hazır.
Gerber/DRC ve fiziksel prototip yok.

## Problem

30 W / 220 V basit havyanın sabit gücü, uç sıcaklığının ayarlanmasına izin vermiyor. Amaç, mevcut
havyayı değiştirmeden Arduino Uno ile %1 çözünürlüklü güç ayarı ve (uç izole/topraklıysa) termokupl
ile kapalı çevrim sıcaklık kontrolü eklemek.

## Donanım kararları

| Karar | Gerekçe |
|---|---|
| BTA16-600B + MOC3063 | 30 W için 16 A / 600 V bol marj; sıfır geçişte tetikleme, düşük EMI |
| 1 s burst-fire | 50 Hz'de 100 yarım dalga → %1 çözünürlük; faz kontrolünden basit ve temiz |
| HLK-PM01 → Uno **5V** | VIN regülatörünü atlar; 5 V / 0,6 A yeterli; D0/D1 seri için boş kalır |
| Uno kart üzerinde değil | 150 × 100 mm kartta yer ve yalıtım mesafesi; J6 2×7 şerit kablo |
| Varsayılan açık çevrim | Topraksız/izole olmayan uçta termokupl tehlikeli; güç yüzdesi güvenli varsayılan |
| MAX6675 + K tipi opsiyonel | Hazır modül, SPI, soğuk uç telafili; PID için yeterli çözünürlük |
| Termokupl uç montajı: kelepçe / delik / seramik | Uç değişmeden geri dönüşü kolay yöntem önce; boncuk uç omzuna, sıcaklık sapması 5–30 °C, kalibrasyonla düzeltilir |
| Yalıtım yuvası + 6 mm creepage | Şebeke ve sinyal bölgesini ayırır; kart üzerinde 220 V canlı |
| Snubber 100 Ω + 100 nF X2 | Endüktif kablo ve dV/dt için; sıfır geçişli optotriakla birlikte |

## Pin özeti

D2/D3/D4 enkoder · D5 MOC3063 · D6 buzzer · D7 LED · D10/D12/D13 MAX6675 ·
A4/A5 OLED I2C · 5V HLK (D1 üzerinden) · GND ortak · D0/D1 boş.

## Doğrulama

| Test | Sonuç |
|---|---|
| Şema metinleri | 221 metin, 0 çakışma, 0 taşma (1920 × 1200) |
| PCB üst görünüm | 115 metin, 0 çakışma (150 × 100 mm) |
| Bağlantı görseli | 56 metin, 0 çakışma |
| Montaj render'ı | 2584 × 1425, 90 etiket, 0 çakışma; BOM parçaları yerleşimde |
| Termokupl görseli | 2584 × 1710, 87 etiket, 0 çakışma; 3 montaj yöntemi + MAX6675 bağlantısı |
| Termokupl kılavuzu | `TERMOKUPL.md`: izolasyon ölçümü, 3 yöntem, kablolama, kalibrasyon, sorun giderme |
| Firmware derleme | `arduino:avr:uno`, 21.584 B (%66) flash, 717 B (%35) RAM |
| Termal model | τ ≈ 119 s; 150→%32, 250→%57,7, 320→%75,6, 400→%96,1 |
| PID 320 °C | PI (0,30 / 0,003 / 0); aşım ≈ 0 °C, ±%2 bant yerleşme 187 s |
| İnteraktif sim | Konsol hatası yok; güç/PID, burst ve göstergeler çalışıyor |
| Maliyet | 880 TL (termokuplsuz) / 1030 TL (termokupl dahil) |

## Kalite sınıfı

- **Hobi/atölye: şartlı kabul (6,5/10).** Kapalı çevrimde boşta ±2–5 °C, küçük THT eklemlerde
  10–30 °C düşme; kalibrasyon ve izolasyon ölçümü şartıyla kullanılabilir.
- **Profesyonel/üretim: uygun değil (3/10).** 30 W'ta 320 °C'de %76, 380 °C'de %91 güç gerekir;
  büyük pad/ground plane ve kurşunsuz lehimde toparlanma 20–60 s'ye çıkar.
- Açık çevrim yalnızca güç ayarıdır; şebeke %5 değişince uç ±20–30 °C kayar.
- "Kararlı ama yanlış" olmamak için boncuk konumu kalibrasyonu zorunlu: uç tabanındaki ölçüm,
  lehim yüzeyinden 10–30 °C sapabilir.
- Kabul kriterleri: boşta 10 dk max−min ≤5 °C; 250/320/380 °C'de sapma ≤±10 °C; 10×10 mm
  1,5 mm² plakada düşme ≤40 °C ve 60 s içinde dönüş.
- Ayrıntılı tablo ve iyileştirme sırası: [`README.md`](README.md#kalite-değerlendirmesi--kabul-edilebilir-mi).

## Bilinçli sınırlar

- Termal model temsilî; gerçek havyanın katsayıları ölçülmedi.
- Kapalı çevrim yalnızca ucu izole **ve** topraklı havyada; aksi hâlde şebeke gerilimi ölçüm
  hattına taşınır.
- Faz açısı kontrolü, gerçek RMS ölçümü, akım koruması ve izolasyon transformatörü yok.
- PCB taşıyıcıdır; Gerber, DRC, 3B kutu ve EMI testi kapsam dışı.
- CE/UL yok; deney/öğretim amaçlı.

## Sonraki adımlar (prototip)

1. Kartı bastır, yalnızca USB ile 5 V ve I2C hattını doğrula.
2. Seri lamba/RCD ile ampul yükünde %10–%100 burst davranışını ölç.
3. Gerçek havyada %50 güçte 10 dakikalık ısınma eğrisi al, model katsayılarını güncelle.
4. Uç izolasyonunu megohmmetre ile doğrulamadan termokupl bağlama.
5. Kutu kapalı, PE bağlı ve kablolar rakorlu iken son güvenlik testi.

## Yeniden üretim

```powershell
python sema_uret.py
python svg2png.py
python pcb\pcb_yerlesim.py --check
python sim\sim_havya.py
arduino-cli compile --fqbn arduino:avr:uno yazilim\havya_kontrol.ino
```

Ayrıntılar: [`README.md`](README.md) · Galeri: [`gorsel/index.html`](gorsel/index.html)
