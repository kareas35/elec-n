# Gizli Ritim Kapı Kilidi - konu notu

## İstek

Instagram'da paylaşılan Wirecora **"Secret Knock Door Lock"** devresinin
Türkçe açıklamasından sonra:

1. Tam Arduino `.ino` kodu,
2. Wokwi simülasyonu,
3. KiCad şeması

hazırlanması istendi. Açıklamalar ve dosya adları Türkçe olacak.

## Kaynak

- Wirecora devre sayfası: <https://wirecora.com/circuits/knock-door-lock>
- Paylaşılan görsel: `Screenshot_2026-12-02-12-59-21-159_com.instagram.android.jpg`
- Görseldeki devre özeti: piezo disk → A0, servo → A1, yeşil LED → D6,
  kırmızı LED → D4, PROGRAM butonu → D2, servo için ayrı 5 V besleme.

## Kararlar

- **Klasör:** `Projeler/knock-kapi-kilidi/`
- **Kontrolcü:** Arduino Nano (USB'den beslenir).
- **Piezo girişi:** A0; 1 MΩ GND, 5.1 V zener klemp, 4.7 kΩ seri direnç.
  - Zener katodu (bantlı uç) sinyal tarafına bakar.
- **Servo:** A1 sinyal; MG995/MG996R sınıfı, ayrı **5 V / 2 A** adaptör,
  **1000 µF** tampon, **ortak GND**.
- **LED'ler:** D6 yeşil, D4 kırmızı, 220 Ω seri.
- **PROGRAM butonu:** D2, `INPUT_PULLUP`, diğer bacak GND.
- **Arduino 5V pinine harici 5 V verilmez.** USB ile paralel ikinci kaynak
  regülatörü/USB portunu bozabilir.
- **Ritim:** 5 vuruş; aralıklar en uzun aralık 100 olacak şekilde normalize
  edilir. Varsayılan desen `100 40 60 100` (≈300/120/180/300 ms).
- **Tolerans:** ortalama sapma ≤ 25 ve tek aralık sapması ≤ 45.
- **Zamanlama:** eşik 60/1023, aynı vuruş çınlaması 80 ms, desen bitişi
  400 ms sessizlik, öğrenme penceresi 10 s.
- **Wokwi uyarlaması:** Gerçek piezo Wokwi'de darbe üretmediği için
  **VURUS** pushbutton + 4.7 kΩ + 1 MΩ ile A0 darbesi taklit edilir.
  Bu yalnızca simülasyon içindir; gerçek devrede buton ve 5 V yoktur.
- **KiCad:** Tek kaynak `kicad/design.py`; şema `gen_sch.py`, PCB `gen_pcb.py`,
  BOM `gen_bom.py` ile üretilir. PCB **100 × 70 mm, 2 katman**.

## Güvenlik çerçevesi

Bu proje deneysel/eğitim amaçlıdır. Güvenlik kilidi değildir; ritim taklit
edilebilir. Gerçek kapıda yedek anahtar bulundurulmalı, servo mekanik montajı
ve güç sistemi yetişkin gözetiminde test edilmelidir.
