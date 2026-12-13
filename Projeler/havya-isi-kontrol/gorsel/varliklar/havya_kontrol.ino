/* ------------------------------------------------------------------
 *  havya_kontrol.ino — 220 V / 30 W havya için Arduino UNO ısı kontrolü
 * ------------------------------------------------------------------
 *  Donanım (Uno R3):
 *    D2  enkoder CLK      D3  enkoder DT       D4  enkoder SW
 *    D5  MOC3063 (TRIAC)  D6  buzzer           D7  durum LED
 *    D10 MAX6675 CS       D12 MAX6675 SO       D13 MAX6675 SCK
 *    A4  OLED SDA         A5  OLED SCL         5V  HLK-PM01 (+)
 *    GND ortak             D0/D1 boş (seri port)
 *
 *  Çalışma biçimi:
 *    - Açık çevrim (GÜÇ %): termokupl yoksa güvenli varsayılan.
 *      1 s burst penceresi, %1 çözünürlük, sıfır geçişte anahtarlama.
 *    - Kapalı çevrim (PID): MAX6675 + K tipi termokupl varsa.
 *
 *  KÜTÜPHANE: Adafruit SSD1306 + Adafruit GFX (Library Manager).
 *
 *  ⚠ 220 V ölümcüldür. Bu kod yalnızca izole/topraklı uçlu havyada
 *    ve kapalı, topraklı metal kutuda kullanılmalıdır.
 * ------------------------------------------------------------------ */
#include <Arduino.h>
#include <Wire.h>
#include <SPI.h>
#include <EEPROM.h>
#include <avr/wdt.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// ------------------------------------------------------------- pinler
const uint8_t PIN_ENC_CLK = 2;
const uint8_t PIN_ENC_DT  = 3;
const uint8_t PIN_ENC_SW  = 4;
const uint8_t PIN_TRIAC   = 5;
const uint8_t PIN_BUZZER  = 6;
const uint8_t PIN_LED     = 7;
const uint8_t PIN_TC_CS   = 10;
const uint8_t PIN_TC_SO   = 12;
const uint8_t PIN_TC_SCK  = 13;

// ------------------------------------------------------------- ayarlar
#define OLED_ADDR        0x3C
#define HAVE_THERMOCOUPLE 1      // 0 yaparsan termokupl kodu hiç çalışmaz
#define BURST_MS         1000UL  // burst penceresi (1 s = 100 yarım dalga)
#define CTRL_MS          250UL   // PID / ölçüm periyodu
#define TEMP_MIN         100     // °C
#define TEMP_MAX         420     // °C (yazılım sınırı)
#define TEMP_DEFAULT     320
#define POWER_DEFAULT    50      // %
#define UYKU_MS          (30UL * 60UL * 1000UL)
#define EEPROM_SIHIR     0xA7

// PID (sim/sim_havya.py ile bulundu; gerçek havyada ince ayar gerekir)
// Seçilmiş PI: Kd = 0. Daha sert yanıt için KD'yi 0,5'e kadar artırabilirsiniz.
const float KP = 0.30f;   // çıkış 0..1 / °C
const float KI = 0.003f;  // 1/(°C·s)
const float KD = 0.0f;    // s
const float TAU_D = 2.0f; // türev filtresi (s)

// ------------------------------------------------------------- durum
enum Mod : uint8_t { MOD_POWER = 0, MOD_TEMP = 1 };

struct Ayarlar {
  uint8_t  sihir;
  uint8_t  mod;
  uint16_t hedef;
};

Adafruit_SSD1306 ekran(128, 64, &Wire, -1);

Ayarlar ayar;
Mod mod = MOD_POWER;
uint16_t hedef = POWER_DEFAULT;    // % veya °C (moda göre)
bool termokuplVar = false;
bool standby = false;
bool kayitGerek = false;

float olcumC = NAN;
bool  tcHata = false;
uint8_t cikisPct = 0;

// PID durumu
float pidI = 0.0f, pidD = 0.0f, pidOncekiOlcum = 0.0f;
bool  pidIlk = true;
float pidCikis = 0.0f;

// burst zamanlayıcı
uint32_t pencereBas = 0;

// kullanıcı etkileşimi
uint32_t sonEtkilesim = 0;
uint32_t kayitZamani = 0;
uint32_t sonKontrol = 0;
uint32_t sonEkran = 0;

// enkoder
uint8_t encSon = 0;
uint32_t encSonZaman = 0;
uint32_t butonBas = 0;
bool butonBasili = false;
bool butonIslendi = false;
uint32_t butonBirak = 0;

// hata
enum Hata : uint8_t { HATA_YOK = 0, HATA_TC_ACIK, HATA_ASIRI_SICAKLIK };
Hata hata = HATA_YOK;
uint32_t isitmaBas = 0;
float isitmaBasC = NAN;

// ------------------------------------------------------------- yardımcı
void bipl(uint16_t ms) {
  digitalWrite(PIN_BUZZER, HIGH);
  delay(ms);
  digitalWrite(PIN_BUZZER, LOW);
}

void hataVer(Hata h) {
  if (hata == HATA_YOK) {
    hata = h;
    cikisPct = 0;
    if (h == HATA_TC_ACIK) bipl(600);
    else { bipl(150); delay(120); bipl(150); }
  }
}

// ------------------------------------------------------------- EEPROM
void ayarYukle() {
  EEPROM.get(0, ayar);
  if (ayar.sihir != EEPROM_SIHIR) {
    ayar.sihir = EEPROM_SIHIR;
    ayar.mod = MOD_POWER;
    ayar.hedef = POWER_DEFAULT;
  }
  mod = (ayar.mod == MOD_TEMP) ? MOD_TEMP : MOD_POWER;
  hedef = ayar.hedef;
  if (mod == MOD_POWER && (hedef > 100)) hedef = POWER_DEFAULT;
  if (mod == MOD_TEMP && (hedef < TEMP_MIN || hedef > TEMP_MAX)) hedef = TEMP_DEFAULT;
}

void ayarKaydet() {
  ayar.sihir = EEPROM_SIHIR;
  ayar.mod = (uint8_t)mod;
  ayar.hedef = hedef;
  EEPROM.put(0, ayar);
  kayitGerek = false;
}

// ------------------------------------------------------------- termokupl
float termokuplOku() {
#if HAVE_THERMOCOUPLE
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE1));
  digitalWrite(PIN_TC_CS, LOW);
  delayMicroseconds(5);
  uint16_t ham = SPI.transfer16(0x0000);
  digitalWrite(PIN_TC_CS, HIGH);
  SPI.endTransaction();

  tcHata = (ham & 0x0004) != 0;          // açık termokupl biti
  if (tcHata) return NAN;
  float c = (ham >> 3) * 0.25f;
  if (c < -20.0f || c > 600.0f) { tcHata = true; return NAN; }
  return c;
#else
  return NAN;
#endif
}

// ------------------------------------------------------------- PID
void pidSifirla() {
  pidI = 0.0f;
  pidD = 0.0f;
  pidIlk = true;
  pidCikis = 0.0f;
}

float pidAdim(float sp, float olcum, float dt) {
  float hata = sp - olcum;

  // oransal
  float p = KP * hata;

  // integral (koşullu)
  pidI += KI * hata * dt;
  pidI = constrain(pidI, 0.0f, 1.0f);

  // türev: ölçüm üzerinden (setpoint sıçraması vuruş yapmaz)
  float dHam = 0.0f;
  if (!pidIlk) dHam = -(olcum - pidOncekiOlcum) / dt;
  pidOncekiOlcum = olcum;
  pidIlk = false;
  float a = dt / (TAU_D + dt);
  pidD += a * (dHam - pidD);

  float u = p + pidI + KD * pidD;
  u = constrain(u, 0.0f, 1.0f);

  // doyma varsa integrali geri al (anti-windup)
  if ((u >= 1.0f && hata > 0) || (u <= 0.0f && hata < 0))
    pidI -= KI * hata * dt;

  return u;
}

// ------------------------------------------------------------- kontrol
void kontrol() {
  uint32_t simdi = millis();
  if (simdi - sonKontrol < CTRL_MS) return;
  sonKontrol = simdi;

  if (termokuplVar) {
    float c = termokuplOku();
    if (isnan(c)) {
      if (mod == MOD_TEMP) hataVer(HATA_TC_ACIK);
      olcumC = NAN;
    } else {
      olcumC = c;
      if (hata == HATA_TC_ACIK) hata = HATA_YOK;
    }
  }

  // aşırı sıcaklık koruması
  if (!isnan(olcumC) && olcumC > TEMP_MAX) hataVer(HATA_ASIRI_SICAKLIK);
  if (hata == HATA_ASIRI_SICAKLIK && !isnan(olcumC) && olcumC < 350) hata = HATA_YOK;

  // termokupl koptu / uçtan ayrıldı tespiti
  if (mod == MOD_TEMP && hata == HATA_YOK && !isnan(olcumC)) {
    if (isitmaBas == 0) { isitmaBas = simdi; isitmaBasC = olcumC; }
    if (simdi - isitmaBas > 60000UL) {
      if (cikisPct > 50 && (olcumC - isitmaBasC) < 10.0f) hataVer(HATA_TC_ACIK);
      isitmaBas = simdi;
      isitmaBasC = olcumC;
    }
  } else {
    isitmaBas = 0;
  }

  // uyku
  if (!standby && (simdi - sonEtkilesim > UYKU_MS)) {
    standby = true;
    cikisPct = 0;
    pidSifirla();
    bipl(80);
  }

  // çıkış
  if (standby || hata != HATA_YOK) {
    cikisPct = 0;
  } else if (mod == MOD_POWER) {
    cikisPct = (uint8_t)(hedef > 100 ? 100 : hedef);
  } else if (termokuplVar && !isnan(olcumC)) {
    float dt = CTRL_MS / 1000.0f;
    pidCikis = pidAdim((float)hedef, olcumC, dt);
    cikisPct = (uint8_t)lroundf(pidCikis * 100.0f);
  } else {
    cikisPct = 0;
  }

  // gecikmeli EEPROM yazımı (aşınmayı azaltır)
  if (kayitGerek && (simdi - kayitZamani > 2500UL)) ayarKaydet();
}

// ------------------------------------------------------------- burst
void gucUygula() {
  uint32_t simdi = millis();
  uint32_t gecen = simdi - pencereBas;
  if (gecen >= BURST_MS) {
    pencereBas = simdi;
    gecen = 0;
  }
  uint32_t acikMs = (uint32_t)cikisPct * BURST_MS / 100UL;
  bool acik = (gecen < acikMs) && !standby && (hata == HATA_YOK);
  digitalWrite(PIN_TRIAC, acik ? HIGH : LOW);
}

// ------------------------------------------------------------- enkoder
const int8_t QDEC[16] = {0, -1, 1, 0, 1, 0, 0, -1, -1, 0, 0, 1, 0, 1, -1, 0};
int8_t encBirikim = 0;   // KY-040 bir tık = 4 geçiş

void enkoderOku() {
  uint8_t a = digitalRead(PIN_ENC_CLK);
  uint8_t b = digitalRead(PIN_ENC_DT);
  uint8_t simdi = (uint8_t)((a << 1) | b);
  uint8_t idx = (uint8_t)((encSon << 2) | simdi);
  encSon = simdi;

  int8_t d = QDEC[idx];
  if (d == 0) return;

  encBirikim += d;
  if (encBirikim >= 4) encBirikim -= 4;
  else if (encBirikim <= -4) encBirikim += 4;
  else return;                       // tık tamamlanmadı

  uint32_t t = millis();
  bool hizli = (t - encSonZaman) < 35;   // hızlı çevirme = büyük adım
  encSonZaman = t;
  sonEtkilesim = t;
  standby = false;

  if (mod == MOD_POWER) {
    int adim = hizli ? 5 : 1;
    int yeni = (int)hedef + d * adim;
    hedef = (uint16_t)constrain(yeni, 0, 100);
  } else {
    int adim = hizli ? 25 : 5;
    int yeni = (int)hedef + d * adim;
    hedef = (uint16_t)constrain(yeni, TEMP_MIN, TEMP_MAX);
  }
  kayitGerek = true;
  kayitZamani = t;
}

void butonOku() {
  bool basili = (digitalRead(PIN_ENC_SW) == LOW);
  uint32_t t = millis();

  if (basili && !butonBasili) {
    butonBasili = true;
    butonIslendi = false;
    butonBas = t;
    sonEtkilesim = t;
    standby = false;
  } else if (basili && !butonIslendi && (t - butonBas > 900)) {
    butonIslendi = true;             // uzun basış: kaydet
    ayarKaydet();
    bipl(60); delay(80); bipl(60);
  } else if (!basili && butonBasili) {
    butonBasili = false;
    if (!butonIslendi && (t - butonBas) > 30) {
      // kısa basış: mod değiştir
      if (termokuplVar || mod == MOD_TEMP) {
        if (mod == MOD_POWER) {
          mod = MOD_TEMP;
          if (hedef > TEMP_MAX || hedef < TEMP_MIN) hedef = TEMP_DEFAULT;
          pidSifirla();
        } else {
          mod = MOD_POWER;
          if (hedef > 100) hedef = POWER_DEFAULT;
        }
        kayitGerek = true;
        kayitZamani = t;
        bipl(40);
      }
    }
  }
}

// ------------------------------------------------------------- ekran
void ekranCiz() {
  const char *durum = "HAZIR";
  if (hata == HATA_TC_ACIK) durum = "HATA TC";
  else if (hata == HATA_ASIRI_SICAKLIK) durum = "ASIRI SICAK";
  else if (standby) durum = "UYKU";
  else if (mod == MOD_TEMP && !isnan(olcumC) &&
           abs((int)lroundf(olcumC) - (int)hedef) <= 5) durum = "HAZIR";
  else if (cikisPct > 0) durum = "ISITIYOR";
  else durum = "BEKLEME";

  ekran.clearDisplay();
  ekran.setTextColor(SSD1306_WHITE);

  // satır 0: başlık + durum
  ekran.setTextSize(1);
  ekran.setCursor(0, 0);
  ekran.print("ISI KONTROL");
  int dw = (int)strlen(durum) * 6;
  ekran.setCursor(128 - dw, 0);
  ekran.print(durum);

  // büyük hedef
  char buf[10];
  snprintf(buf, sizeof(buf), "%u", (unsigned)hedef);
  ekran.setTextSize(3);
  ekran.setCursor(0, 12);
  ekran.print(buf);
  int gw = (int)strlen(buf) * 18;
  ekran.setTextSize(2);
  ekran.setCursor(gw + 4, 18);
  ekran.print(mod == MOD_TEMP ? "C" : "%");

  // ölçüm + mod
  ekran.setTextSize(1);
  ekran.setCursor(0, 40);
  if (termokuplVar && !isnan(olcumC))
    snprintf(buf, sizeof(buf), "OLCUM %3d C", (int)lroundf(olcumC));
  else
    snprintf(buf, sizeof(buf), "OLCUM ---");
  ekran.print(buf);
  ekran.setCursor(100, 40);
  ekran.print(mod == MOD_TEMP ? "PID" : "GUC");

  // güç çubuğu (y 50..60)
  ekran.setCursor(0, 49);
  ekran.print("GUC");
  ekran.drawRect(26, 49, 62, 11, SSD1306_WHITE);
  int w = (int)((uint32_t)cikisPct * 60UL / 100UL);
  if (w > 0) ekran.fillRect(27, 50, w, 9, SSD1306_WHITE);
  snprintf(buf, sizeof(buf), "%3u%%", (unsigned)cikisPct);
  ekran.setCursor(94, 49);
  ekran.print(buf);

  ekran.display();
}

// ------------------------------------------------------------- LED
void ledGuncelle() {
  uint32_t t = millis();
  if (hata != HATA_YOK) {
    digitalWrite(PIN_LED, ((t / 120) % 2) ? HIGH : LOW);       // hızlı yanıp
  } else if (standby) {
    digitalWrite(PIN_LED, LOW);
  } else if (mod == MOD_TEMP && !isnan(olcumC) &&
             abs((int)lroundf(olcumC) - (int)hedef) <= 5) {
    digitalWrite(PIN_LED, ((t / 500) % 2) ? HIGH : LOW);        // hazır: 1 Hz
  } else {
    digitalWrite(PIN_LED, cikisPct > 0 ? HIGH : LOW);
  }
}

// ------------------------------------------------------------- setup
void setup() {
  pinMode(PIN_ENC_CLK, INPUT_PULLUP);
  pinMode(PIN_ENC_DT, INPUT_PULLUP);
  pinMode(PIN_ENC_SW, INPUT_PULLUP);
  pinMode(PIN_TRIAC, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);
  pinMode(PIN_LED, OUTPUT);
  pinMode(PIN_TC_CS, OUTPUT);
  digitalWrite(PIN_TRIAC, LOW);          // ⚠ açılışta triac KAPALI
  digitalWrite(PIN_BUZZER, LOW);
  digitalWrite(PIN_LED, LOW);
  digitalWrite(PIN_TC_CS, HIGH);

  Serial.begin(9600);
  ayarYukle();

  Wire.begin();
  Wire.setClock(400000);
  if (!ekran.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    Serial.println(F("OLED yok"));
  } else {
    ekran.clearDisplay();
    ekran.setTextSize(1);
    ekran.setTextColor(SSD1306_WHITE);
    ekran.setCursor(0, 20);
    ekran.println(F("HAVYA KONTROL"));
    ekran.setCursor(0, 34);
    ekran.println(F("baslatiliyor..."));
    ekran.display();
  }

#if HAVE_THERMOCOUPLE
  SPI.begin();
  pinMode(PIN_TC_SO, INPUT);
  float t = termokuplOku();
  termokuplVar = !isnan(t);
  if (!termokuplVar && mod == MOD_TEMP) {
    mod = MOD_POWER;
    if (hedef > 100) hedef = POWER_DEFAULT;
  }
#endif

  encSon = (uint8_t)((digitalRead(PIN_ENC_CLK) << 1) | digitalRead(PIN_ENC_DT));
  sonEtkilesim = millis();
  pencereBas = millis();
  wdt_enable(WDTO_4S);
  bipl(60);
}

// ------------------------------------------------------------- loop
void loop() {
  wdt_reset();
  enkoderOku();
  butonOku();
  kontrol();
  gucUygula();
  ledGuncelle();

  uint32_t t = millis();
  if (t - sonEkran > 180) {
    sonEkran = t;
    ekranCiz();
  }
}
