/*
  Standart 4 uclu I2C LCD animasyonu - Arduino Uno
  -------------------------------------------------
  LCD: 16x2, I2C backpack (PCF8574) - 4 pin: VCC, GND, SDA, SCL
  LCD VCC = 5V (gercek devrede LM2596 cikisi 5.00V)
  LCD GND = Arduino GND (ortak)
  LCD SDA = Arduino A4
  LCD SCL = Arduino A5
  I2C adresi: 0x27 (modulde farkliysa koddaki degeri degistir)

  Animasyon 3 bolumden olusur:
  1) Kayan yazi
  2) Yuzde ve dolum cubugu
  3) Zipla-yan yuruyen top
*/

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);

const unsigned long MODE_MS = 7000;
byte mode = 0;
unsigned long modeStart = 0;
const char spinner[4] = {'|', '/', '-', '\\'};

void setup() {
  lcd.init();
  lcd.backlight();
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print(F("LCD ANIMASYON"));
  lcd.setCursor(0, 1);
  lcd.print(F("Hazir..."));
  delay(1200);
  modeStart = millis();
}

void loop() {
  unsigned long now = millis();

  if (now - modeStart >= MODE_MS) {
    mode = (mode + 1) % 3;
    modeStart = now;
    lcd.clear();
  }

  switch (mode) {
    case 0:
      scrollText(now);
      break;
    case 1:
      progressBar(now);
      break;
    case 2:
      bouncingBall(now);
      break;
  }
}

void scrollText(unsigned long now) {
  static const char msg[] =
      "ELEKTRONIK AKADEMI * LCD ANIMASYON * ARDUINO UNO * ";
  const int len = sizeof(msg) - 1;
  int pos = (now / 280) % len;

  lcd.setCursor(0, 0);
  for (int i = 0; i < 16; i++) {
    lcd.write(msg[(pos + i) % len]);
  }

  lcd.setCursor(0, 1);
  lcd.write(spinner[(now / 150) % 4]);
  lcd.print(F(" Arduino + LCD "));
  lcd.write(spinner[(now / 150 + 2) % 4]);
}

void progressBar(unsigned long now) {
  int percent = (now / 80) % 101;

  lcd.setCursor(0, 0);
  lcd.print(F("YUKLENIYOR "));
  if (percent < 10) lcd.print(' ');
  if (percent < 100) lcd.print(' ');
  lcd.print(percent);
  lcd.print('%');
  lcd.print(' ');

  lcd.setCursor(0, 1);
  lcd.print('[');
  const int cells = 14;
  int fill = (percent * cells) / 100;
  for (int i = 0; i < cells; i++) {
    lcd.print(i < fill ? '#' : '-');
  }
  lcd.print(']');
}

void bouncingBall(unsigned long now) {
  const int span = 15;
  int phase = (now / 120) % (span * 2);
  int pos = phase <= span ? phase : (span * 2 - phase);

  lcd.setCursor(0, 0);
  lcd.print(F("LCD ANIMASYON   "));

  lcd.setCursor(0, 1);
  for (int i = 0; i < 16; i++) {
    if (i == pos) {
      lcd.print('O');
    } else if (i == pos - 1 || i == pos + 1) {
      lcd.print('.');
    } else {
      lcd.print(' ');
    }
  }
}
