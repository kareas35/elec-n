/*
  Gizli Ritim Kapi Kilidi  (Secret Knock Door Lock)
  -------------------------------------------------
  Kaynak fikir: Wirecora "Secret Knock Door Lock"
  https://wirecora.com/circuits/knock-door-lock

  Kapıya belirli bir ritimde vurulur. Piezo disk vuruşları gerilim
  darbesine çevirir, Arduino Nano aralıkları ölçer ve kayıtlı ritimle
  karşılaştırır. Ritim doğruysa servo ölü kilidi çevirir.

  Donanım (Arduino Nano):
    A0  <- piezo sinyal düğümü (1 MΩ GND'ye, 5.1 V zener, 4.7 kΩ seri)
    A1  -> servo sinyali (kaynak projede A1; D9 gibi boş bir pine de alınabilir)
    D6  -> 220 Ω -> yeşil LED  (doğru ritim)
    D4  -> 220 Ω -> kırmızı LED (yanlış ritim)
    D2  -> PROGRAM butonu, diğer bacak GND (dahili pull-up)
    Servo beslemesi: ayrı 5 V / 2 A adaptör + 1000 µF tampon, GND ortak

  Kullanım:
    - Varsayılan ritim: 100-40-60-100 (göreli aralıklar).
    - Yeni ritim öğretmek için PROGRAM butonuna ~0.8 s basılı tut.
      İki LED hızlı yanıp sönerken 5 vuruş yap; desen EEPROM'a yazılır.
    - Tek vuruş (yanlışlıkla çarpma) yok sayılır.

  Not: Bu bir güvenlik kilidi değil, pratik bir kolaylıktır. Ritmi duyan
  herkes taklit edebilir. Anahtarı yanında taşımaya devam et.
*/

#include <EEPROM.h>
#include <Servo.h>

// ---------------------------------------------------------------- pinler
const uint8_t PIN_KNOCK     = A0;
const uint8_t PIN_SERVO     = A1;
const uint8_t PIN_LED_GREEN = 6;
const uint8_t PIN_LED_RED   = 4;
const uint8_t PIN_BTN       = 2;

// --------------------------------------------------------------- ayarlar
const int      KNOCK_THRESHOLD = 60;    // ADC eşiği (0..1023)
const uint16_t MIN_KNOCK_MS    = 80;    // aynı vuruşun çınlamasını yut
const uint16_t PATTERN_GAP_MS  = 400;   // bu sessizlikten sonra desen biter
const uint8_t  KNOCK_COUNT     = 5;     // desendeki vuruş sayısı
const uint8_t  TOLERANCE       = 25;    // ortalama sapma sınırı (0..100 ölçek)
const uint8_t  MAX_ELEM_DIFF   = 45;    // tek aralık için üst sınır
const uint16_t BTN_HOLD_MS     = 800;   // öğrenme moduna giriş
const uint16_t LEARN_WINDOW_MS = 10000; // öğrenme için tanınan süre
const uint16_t UNLOCK_MS       = 4000;  // kilit açık kalma süresi

const int SERVO_CLOSED = 15;    // kilitli konum (derece)
const int SERVO_OPEN   = 105;   // açık konum  (derece, ~çeyrek tur)

// ------------------------------------------------------------- EEPROM
const uint8_t EEPROM_MAGIC   = 0xA5;
const uint8_t EEPROM_VERSION = 1;
const int     EEPROM_ADDR    = 0;   // 0: magic, 1: sürüm, 2..5: desen

// Varsayılan desen: 300-120-180-300 ms -> 100-40-60-100
uint8_t pattern[KNOCK_COUNT - 1] = {100, 40, 60, 100};

// --------------------------------------------------------------- durum
Servo servo;

uint32_t knockTimes[KNOCK_COUNT];
uint8_t  knockCount   = 0;
uint32_t lastKnockMs  = 0;
bool     knockArmed   = true;

bool     doorOpen     = false;
uint32_t doorOpenAt   = 0;
bool     busy         = false;

uint32_t greenUntil   = 0;
uint32_t redUntil     = 0;

bool     learnMode    = false;
uint32_t learnUntil   = 0;
uint32_t lastBlink    = 0;
bool     blinkState   = false;

bool     btnWasDown      = false;
bool     btnHoldHandled  = false;
uint32_t btnDownAt       = 0;

// ------------------------------------------------------------- yardımcı
void ledsOff() {
  digitalWrite(PIN_LED_GREEN, LOW);
  digitalWrite(PIN_LED_RED, LOW);
}

void printPattern(const char *tag, const uint8_t *p, uint8_t n) {
  Serial.print(tag);
  for (uint8_t i = 0; i < n; i++) {
    Serial.print(' ');
    Serial.print(p[i]);
  }
  Serial.println();
}

void loadPattern() {
  if (EEPROM.read(EEPROM_ADDR) != EEPROM_MAGIC) return;
  if (EEPROM.read(EEPROM_ADDR + 1) != EEPROM_VERSION) return;

  uint8_t tmp[KNOCK_COUNT - 1];
  for (uint8_t i = 0; i < KNOCK_COUNT - 1; i++) {
    tmp[i] = EEPROM.read(EEPROM_ADDR + 2 + i);
    if (tmp[i] < 5 || tmp[i] > 100) return;   // bozuk kayıt: varsayılan kalsın
  }
  for (uint8_t i = 0; i < KNOCK_COUNT - 1; i++) pattern[i] = tmp[i];
  Serial.println(F("EEPROM'dan kayitli desen yuklendi."));
}

void savePattern(const uint8_t *p) {
  EEPROM.update(EEPROM_ADDR, EEPROM_MAGIC);
  EEPROM.update(EEPROM_ADDR + 1, EEPROM_VERSION);
  for (uint8_t i = 0; i < KNOCK_COUNT - 1; i++) {
    EEPROM.update(EEPROM_ADDR + 2 + i, p[i]);
  }
}

void startLearn() {
  learnMode  = true;
  learnUntil = millis() + LEARN_WINDOW_MS;
  lastBlink  = 0;
  blinkState = false;
  knockCount = 0;
  busy       = false;
  doorOpen   = false;
  servo.write(SERVO_CLOSED);
  Serial.println(F("OGRENME MODU: 10 s icinde 5 vurus yapin."));
}

void stopLearn(const __FlashStringHelper *why) {
  learnMode = false;
  ledsOff();
  Serial.println(why);
}

// Vuruşları 0..100 ölçeğine normalize eder (en uzun aralık = 100).
void normalizeIntervals(const uint32_t *times, uint8_t n, uint8_t *out) {
  uint32_t raw[KNOCK_COUNT - 1];
  uint32_t maxRaw = 1;

  for (uint8_t i = 0; i < n; i++) {
    raw[i] = times[i + 1] - times[i];
    if (raw[i] > maxRaw) maxRaw = raw[i];
    Serial.print(F("  aralik "));
    Serial.print(i + 1);
    Serial.print(F(": "));
    Serial.print(raw[i]);
    Serial.println(F(" ms"));
  }

  for (uint8_t i = 0; i < n; i++) {
    uint32_t v = (raw[i] * 100UL + maxRaw / 2) / maxRaw;
    if (v < 5) v = 5;
    if (v > 100) v = 100;
    out[i] = (uint8_t)v;
  }
}

// Kayıtlı desenle karşılaştırır: ortalama sapma <= TOLERANCE ve
// hiçbir aralık MAX_ELEM_DIFF'ten fazla sapmamalı.
bool patternMatches(const uint8_t *p) {
  uint16_t total = 0;
  uint8_t  worst = 0;

  for (uint8_t i = 0; i < KNOCK_COUNT - 1; i++) {
    uint8_t diff = (p[i] > pattern[i]) ? (p[i] - pattern[i]) : (pattern[i] - p[i]);
    total += diff;
    if (diff > worst) worst = diff;
    Serial.print(F("  sapma "));
    Serial.print(i + 1);
    Serial.print(F(": "));
    Serial.println(diff);
  }

  uint8_t mean = (uint8_t)(total / (KNOCK_COUNT - 1));
  Serial.print(F("  ortalama sapma: "));
  Serial.print(mean);
  Serial.print(F("  en buyuk: "));
  Serial.println(worst);

  return (mean <= TOLERANCE) && (worst <= MAX_ELEM_DIFF);
}

void unlockDoor() {
  servo.write(SERVO_OPEN);
  doorOpen   = true;
  doorOpenAt = millis();
  greenUntil = millis() + 2000;
  digitalWrite(PIN_LED_GREEN, HIGH);
  digitalWrite(PIN_LED_RED, LOW);
  Serial.println(F("KAPI ACILDI (servo 105 derece, 4 s)"));
}

void rejectPattern() {
  Serial.println(F("REDDEDILDI (ritim uyusmuyor)"));
  busy = true;
  digitalWrite(PIN_LED_RED, HIGH);
  digitalWrite(PIN_LED_GREEN, LOW);

  for (uint8_t i = 0; i < 3; i++) {
    servo.write(SERVO_CLOSED + 8);
    delay(140);
    servo.write(SERVO_CLOSED);
    delay(140);
  }

  redUntil = millis() + 1200;
  busy = false;
}

void evaluatePattern() {
  uint8_t n = knockCount;

  if (n == 1) {
    Serial.println(F("Tek vurus yoksayildi."));
    knockCount = 0;
    return;
  }

  if (n != KNOCK_COUNT) {
    Serial.print(F("Beklenen 5 vurus, gelen: "));
    Serial.println(n);
    rejectPattern();
    knockCount = 0;
    return;
  }

  uint8_t norm[KNOCK_COUNT - 1];
  normalizeIntervals(knockTimes, KNOCK_COUNT - 1, norm);
  printPattern("  normalize:", norm, KNOCK_COUNT - 1);
  printPattern("  kayitli  :", pattern, KNOCK_COUNT - 1);

  if (learnMode) {
    // Öğrenme modunda yeni desen her zaman kabul edilir; kullanıcı
    // ritmi 5 vuruşla tarif etmiştir.
    for (uint8_t i = 0; i < KNOCK_COUNT - 1; i++) pattern[i] = norm[i];
    savePattern(pattern);
    stopLearn(F("YENI DESEN KAYDEDILDI."));
    digitalWrite(PIN_LED_GREEN, HIGH);
    greenUntil = millis() + 1500;
  } else if (patternMatches(norm)) {
    unlockDoor();
  } else {
    rejectPattern();
  }

  knockCount = 0;
}

void onKnock(uint32_t now) {
  if (knockCount < KNOCK_COUNT) {
    knockTimes[knockCount] = now;
  }
  knockCount++;
  lastKnockMs = now;

  Serial.print(F("Vurus "));
  Serial.print(knockCount);
  Serial.print(F("  (ADC "));
  Serial.print(analogRead(PIN_KNOCK));
  Serial.println(F(")"));
}

// --------------------------------------------------------------- setup
void setup() {
  Serial.begin(115200);

  pinMode(PIN_LED_GREEN, OUTPUT);
  pinMode(PIN_LED_RED, OUTPUT);
  pinMode(PIN_BTN, INPUT_PULLUP);
  ledsOff();

  servo.attach(PIN_SERVO);
  servo.write(SERVO_CLOSED);

  loadPattern();

  Serial.println();
  Serial.println(F("=== Gizli Ritim Kapi Kilidi ==="));
  Serial.println(F("5 vurus yapin. Yeni desen: PROGRAM butonuna 0.8 s basin."));
  printPattern("Aktif desen:", pattern, KNOCK_COUNT - 1);
}

// ---------------------------------------------------------------- loop
void loop() {
  uint32_t now = millis();

  // --- LED zamanlayıcıları ---
  if (!learnMode) {
    if (greenUntil && (int32_t)(now - greenUntil) >= 0) {
      greenUntil = 0;
      digitalWrite(PIN_LED_GREEN, LOW);
    }
    if (redUntil && (int32_t)(now - redUntil) >= 0) {
      redUntil = 0;
      digitalWrite(PIN_LED_RED, LOW);
    }
  }

  // --- öğrenme modu: çift LED yanıp sönsün ---
  if (learnMode) {
    if ((int32_t)(now - learnUntil) >= 0) {
      stopLearn(F("OGRENME ZAMANI DOLDU."));
    } else if (now - lastBlink >= 200) {
      lastBlink  = now;
      blinkState = !blinkState;
      digitalWrite(PIN_LED_GREEN, blinkState);
      digitalWrite(PIN_LED_RED, blinkState);
    }
  }

  // --- PROGRAM butonu (basılı tut -> öğrenme) ---
  bool btnDown = (digitalRead(PIN_BTN) == LOW);
  if (btnDown && !btnWasDown) {
    btnDownAt      = now;
    btnHoldHandled = false;
  }
  if (btnDown && !btnHoldHandled && (now - btnDownAt >= BTN_HOLD_MS)) {
    btnHoldHandled = true;
    startLearn();
  }
  if (!btnDown) {
    btnWasDown     = false;
    btnHoldHandled = false;
  } else {
    btnWasDown = true;
  }

  // --- servo: açık kalan kapıyı geri kilitle ---
  if (doorOpen && (now - doorOpenAt >= UNLOCK_MS)) {
    servo.write(SERVO_CLOSED);
    doorOpen = false;
    Serial.println(F("KAPI TEKRAR KILITLENDI."));
  }

  // --- vuruş algılama (kenar tetiklemeli) ---
  if (!busy && !doorOpen && !btnHoldHandled) {
    int v = analogRead(PIN_KNOCK);

    if (knockArmed && v >= KNOCK_THRESHOLD &&
        (knockCount == 0 || (now - lastKnockMs) >= MIN_KNOCK_MS)) {
      knockArmed = false;
      onKnock(now);
    } else if (!knockArmed && v < (KNOCK_THRESHOLD * 3) / 5) {
      knockArmed = true;   // sinyal söndü, yeni vuruşa hazır
    }

    // Desen tamamlandı mı? (sessizlik süresi doldu)
    if (knockCount > 0 && (now - lastKnockMs) >= PATTERN_GAP_MS) {
      evaluatePattern();
    }
  }
}
