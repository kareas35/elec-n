#include <Arduino.h>
#line 1 "C:\\SalonAsistan\\yatirim_takip\\elec-n\\Projeler\\li-ion-3s-sarj-lcd\\yazilim\\monitor_lcd\\monitor_lcd.ino"
/*
  3S Li-Ion Sarj + 4 Uclu I2C LCD Monitor
  ----------------------------------------
  Bu kod, sarj kartinin MONITOR kismini calistirir:
    A0 : pil gerilimi   (100k / 20k bolucu -> 6.00x)
    A1 : giris gerilimi (100k / 22k bolucu -> 5.545x)
    D2 : STAT1 (aktif LOW, sarj devam ediyor)
    D3 : STAT2 (aktif LOW, sarj tamamlandi)
    A4 : SDA  (I2C LCD)
    A5 : SCL  (I2C LCD)

  LCD 16x2, 4 uclu I2C modul (VCC, GND, SDA, SCL).
  Kutuphane: LiquidCrystal I2C (Frank de Brabander)

  NOT: Bu bir egitim/deneysel projedir. Gercek pil sarjinda
  gerilim ve akim sinirlari multimetre ile dogrulanmalidir.
*/

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);   // adres 0x27 (bazi modullerde 0x3F)

const uint8_t PIN_STAT1 = 2;
const uint8_t PIN_STAT2 = 3;

const float VREF        = 5.00;   // Arduino 5 V rayi (kalibre edin)
const float DIV_BAT     = 6.00;   // (100k + 20k) / 20k
const float DIV_VIN     = 5.545;  // (100k + 22k) / 22k
const float VBAT_EMPTY  = 9.00;   // 3S bos
const float VBAT_FULL   = 12.60;  // 3S dolu
const float VIN_MIN     = 17.0;   // sarj icin en az giris

#line 34 "C:\\SalonAsistan\\yatirim_takip\\elec-n\\Projeler\\li-ion-3s-sarj-lcd\\yazilim\\monitor_lcd\\monitor_lcd.ino"
float oku(uint8_t pin, float bolucu);
#line 45 "C:\\SalonAsistan\\yatirim_takip\\elec-n\\Projeler\\li-ion-3s-sarj-lcd\\yazilim\\monitor_lcd\\monitor_lcd.ino"
int socYuzde(float vbat);
#line 52 "C:\\SalonAsistan\\yatirim_takip\\elec-n\\Projeler\\li-ion-3s-sarj-lcd\\yazilim\\monitor_lcd\\monitor_lcd.ino"
void setup();
#line 67 "C:\\SalonAsistan\\yatirim_takip\\elec-n\\Projeler\\li-ion-3s-sarj-lcd\\yazilim\\monitor_lcd\\monitor_lcd.ino"
void loop();
#line 34 "C:\\SalonAsistan\\yatirim_takip\\elec-n\\Projeler\\li-ion-3s-sarj-lcd\\yazilim\\monitor_lcd\\monitor_lcd.ino"
float oku(uint8_t pin, float bolucu) {
  // 16 ornek ortalamasi
  uint32_t toplam = 0;
  for (uint8_t i = 0; i < 16; i++) {
    toplam += analogRead(pin);
    delayMicroseconds(200);
  }
  float ham = toplam / 16.0;
  return ham * (VREF / 1023.0) * bolucu;
}

int socYuzde(float vbat) {
  float p = (vbat - VBAT_EMPTY) / (VBAT_FULL - VBAT_EMPTY) * 100.0;
  if (p < 0)   p = 0;
  if (p > 100) p = 100;
  return (int)(p + 0.5);
}

void setup() {
  pinMode(PIN_STAT1, INPUT_PULLUP);
  pinMode(PIN_STAT2, INPUT_PULLUP);
  Serial.begin(9600);

  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("3S SARJ MONITOR");
  lcd.setCursor(0, 1);
  lcd.print("baslatiliyor...");
  delay(1200);
  lcd.clear();
}

void loop() {
  float vbat = oku(A0, DIV_BAT);
  float vin  = oku(A1, DIV_VIN);
  bool  sarjda = (digitalRead(PIN_STAT1) == LOW);
  bool  dolu   = (digitalRead(PIN_STAT2) == LOW);

  char l1[17];
  snprintf(l1, sizeof(l1), "PIL %5.2fV %3d%%", vbat, socYuzde(vbat));
  lcd.setCursor(0, 0);
  lcd.print(l1);

  lcd.setCursor(0, 1);
  if (vin < VIN_MIN) {
    lcd.print("GIRIS YOK ");
    lcd.print(vin, 1);
    lcd.print("V   ");
  } else if (dolu) {
    lcd.print("SARJ TAMAM      ");
  } else if (sarjda) {
    lcd.print("SARJ OLUYOR     ");
  } else {
    lcd.print("BEKLIYOR        ");
  }

  Serial.print("Vbat="); Serial.print(vbat, 2);
  Serial.print(" Vin="); Serial.print(vin, 2);
  Serial.print(" STAT1="); Serial.print(sarjda);
  Serial.print(" STAT2="); Serial.println(dolu);

  delay(500);
}

