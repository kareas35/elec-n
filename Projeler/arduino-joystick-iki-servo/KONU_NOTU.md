# Arduino Joystick ile İki Servo — konu notu

## İstek

Arduino Uno + analog joystick + iki SG90 servo için eğitim amaçlı bir proje
hazırlanması: KiCad şema/PCB, Wokwi diyagramı, internetsiz tarayıcı
simülasyonu, üretim (Gerber/drill/FAB) çıktıları ve görsel özet sayfası.

## Kararlar

- Klasör slug'ı: **`Projeler/arduino-joystick-iki-servo/`** (yeni proje;
  mevcut projelere dokunulmadı).
- Yayın **yalnızca yerel** tutuldu: dosyalar `elec-n` içinde, görseller
  `gorsel/varliklar/` altına kopyalanır; dış bağlantı gerekmez.
- Çalışan simülasyon ayrıca Wokwi'de herkese açık olarak yayınlandı:
  <https://wokwi.com/projects/482054781498424321>.
- Ekran görüntüsü model tarafından okunamadığından pin haritası, kullanıcının
  verdiği sketch davranışı ve bağlantı listesi esas alındı: **HORZ (X) → A0
  (`xPin`)**, **VERT (Y) → A1 (`yPin`)**, **Servo 1 → D3**, **Servo 2 → D5**.
- Joystick Arduino **5V**'undan; iki servo **harici 5V**'dan (J5) beslenir;
  tüm GND'ler ortaktır. Servo akımını USB 5V'undan çekmemek ayrı kaynak
  seçiminin nedenidir. Joystick'in SEL/SW pini kullanılmıyor.
- Bu bir deneysel eğitim tasarımıdır; fiziksel güvenlik onayı yoktur.
