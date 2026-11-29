/*
  ESP32 - Röle + LED + Servo + I2C LCD + START/STOP buton
  -------------------------------------------------------
  GPIO19 = BUTON  (INPUT_PULLUP, diğer ucu GND)
  GPIO23 = RÖLE IN (çok modül LOW aktif -> RELAY_ACTIVE_LOW=true)
  GPIO18 = SERVO sinyali (harici 5V)
  GPIO2  = LED (330R, ayrıca DevKit onboard LED)
  GPIO21 = LCD SDA
  GPIO22 = LCD SCL

  ÖNCEKİ SKETCH'TE DÜZELTİLENLER:
    - <Wire.h> eklendi ve Wire.begin(21,22) lcd.init()'den ÖNCE çağrıldı.
    - LED_PIN eklendi; start/stop ile yakılıp söndürülüyor.
    - Açı listesi 0,15,30,60,90,180 olarak düzeltildi (60° eksikti).
    - Buton debounce tek kararlı durumla sadeleştirildi.
    - I2C adres taraması isteğe bağlı hale getirildi (varsayılan kapalı).

  Buton: basınca BAŞLAT, tekrar basınca DURDUR.
  Durdurunca: LED söner, röle kapanır, servo 0°'a döner, LCD "DURDU" yazar.
*/

#include <Wire.h>
#include <ESP32Servo.h>
#include <LiquidCrystal_I2C.h>

const int BUTTON_PIN = 19;
const int RELAY_PIN  = 23;
const int SERVO_PIN  = 18;
const int LED_PIN    = 2;
const int SDA_PIN    = 21;
const int SCL_PIN    = 22;

// Çoğu röle modülü LOW ile çekilir. Röle LED'i ters çalışıyorsa false yapın.
const bool RELAY_ACTIVE_LOW = true;

const byte LCD_ADDR = 0x27;
const bool I2C_SCAN = false;   // true yaparsan seri monitörde adresleri listeler

const int STEPS[] = {0, 15, 30, 60, 90, 180};
const int STEP_COUNT = 6;
const unsigned long STEP_MS = 900;
const unsigned long DEBOUNCE_MS = 50;

Servo servo;
LiquidCrystal_I2C lcd(LCD_ADDR, 16, 2);

bool running = false;
int stepIndex = 0;
unsigned long lastStepTime = 0;

int stableButton = HIGH;
int lastReading = HIGH;
unsigned long lastDebounceTime = 0;

void setRelay(bool on) {
  bool level = RELAY_ACTIVE_LOW ? !on : on;
  digitalWrite(RELAY_PIN, level ? HIGH : LOW);
}

void setLed(bool on) {
  digitalWrite(LED_PIN, on ? HIGH : LOW);
}

void showAngle(int angle, const char* state) {
  lcd.setCursor(0, 0);
  lcd.print("Aci: ");
  lcd.print(angle);
  lcd.print(" derece   ");
  lcd.setCursor(0, 1);
  lcd.print("Durum: ");
  lcd.print(state);
  lcd.print("   ");
}

void moveTo(int angle) {
  servo.write(angle);
  showAngle(angle, running ? "CALISIYOR" : "DURDU");
  Serial.print("Servo: ");
  Serial.print(angle);
  Serial.println(" derece");
}

void startSweep() {
  running = true;
  setRelay(true);
  setLed(true);
  stepIndex = 0;
  lastStepTime = millis();
  moveTo(STEPS[stepIndex]);
  Serial.println("START - role ACIK, LED YANIK");
}

void stopSweep() {
  running = false;
  stepIndex = 0;
  setRelay(false);
  setLed(false);
  moveTo(0);               // servo 0 konumuna döner
  Serial.println("STOP - role KAPALI, LED SONUK, servo 0");
}

void scanI2C() {
  Serial.println("I2C taramasi:");
  for (byte a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.print("  bulundu: 0x");
      Serial.println(a, HEX);
    }
  }
}

void setup() {
  Serial.begin(115200);

  // ONCE I2C, SONRA LCD (onceki sketch'te bu siraliydi)
  Wire.begin(SDA_PIN, SCL_PIN);
  if (I2C_SCAN) scanI2C();

  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  setRelay(false);
  setLed(false);

  servo.attach(SERVO_PIN, 500, 2400);
  servo.write(0);

  lcd.init();
  lcd.backlight();
  showAngle(0, "DURDU");

  Serial.println("Hazir. Buton: bas = START, tekrar bas = STOP.");
}

void loop() {
  int reading = digitalRead(BUTTON_PIN);
  if (reading != lastReading) {
    lastDebounceTime = millis();
    lastReading = reading;
  }
  if ((millis() - lastDebounceTime) > DEBOUNCE_MS && reading != stableButton) {
    stableButton = reading;
    if (stableButton == LOW) {
      if (running) stopSweep();
      else startSweep();
    }
  }

  if (running && millis() - lastStepTime >= STEP_MS) {
    lastStepTime = millis();
    stepIndex = (stepIndex + 1) % STEP_COUNT;
    moveTo(STEPS[stepIndex]);
  }
}
