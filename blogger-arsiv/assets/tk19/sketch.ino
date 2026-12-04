/*
  TK19 IR alıcı ile uzaktan kumanda ve 4 LED kontrolü
  ---------------------------------------------------
  Arduino Uno · IRremote 4.x · Wokwi uyumlu

  Bağlantılar:
    TK19 OUT  -> D2
    TK19 VCC  -> 5V
    TK19 GND  -> GND
    LED1 anot -> D7  (kırmızı)
    LED2 anot -> D6  (mavi)
    LED3 anot -> D5  (yeşil)
    LED4 anot -> D4  (beyaz)
    Her LED katodu -> 220 ohm -> GND

  Not: LED'lerin anotları (uzun bacak) doğrudan Arduino pinlerine,
  katotları (kısa bacak) 220 ohm üzerinden GND'ye bağlanır.

  Kumanda kodları:
    BUTON1 = 0xFF906F
    BUTON2 = 0xFFB847
    BUTON3 = 0xFFF807
    BUTON4 = 0xFFB04F

  Wokwi'nin 20 tuşlu IR kumandasında 1, 2, 3 ve 4 tuşları da aynı
  LED'leri kontrol eder. Böylece hem gerçek TK19 kumandası hem de
  Wokwi kumandası aynı sketch ile çalışır.
*/

#include <IRremote.hpp>

#define TK19_PIN 2

// Gerçek TK19 kumandasının kodları
#define BUTON1 0xFF906F
#define BUTON2 0xFFB847
#define BUTON3 0xFFF807
#define BUTON4 0xFFB04F

// Wokwi IR kumandasındaki 1, 2, 3, 4 tuşları
#define WOKWI_BUTON1 0xFF30CF
#define WOKWI_BUTON2 0xFF18E7
#define WOKWI_BUTON3 0xFF7A85
#define WOKWI_BUTON4 0xFF10EF

const uint8_t LED_PINS[4] = {7, 6, 5, 4};
const char* LED_ADLARI[4] = {"kirmizi", "mavi", "yesil", "beyaz"};

void setup() {
  for (uint8_t i = 0; i < 4; i++) {
    pinMode(LED_PINS[i], OUTPUT);
    digitalWrite(LED_PINS[i], LOW);
  }

  Serial.begin(9600);
  IrReceiver.begin(TK19_PIN, ENABLE_LED_FEEDBACK);
  Serial.println(F("TK19 hazir. Kumandadan 1-4 tuslarina basin."));
}

void toggleLed(uint8_t i) {
  uint8_t yeni = digitalRead(LED_PINS[i]) == HIGH ? LOW : HIGH;
  digitalWrite(LED_PINS[i], yeni);

  Serial.print(F("LED "));
  Serial.print(i + 1);
  Serial.print(F(" ("));
  Serial.print(LED_ADLARI[i]);
  Serial.print(F(") "));
  Serial.println(yeni == HIGH ? F("yandi") : F("sondu"));
}

void loop() {
  if (IrReceiver.decode()) {
    uint32_t kod = IrReceiver.decodedIRData.decodedRawData;

    if (kod != 0 && kod != 0xFFFFFFFF) {
      Serial.print(F("HEX> 0x"));
      Serial.println(kod, HEX);
    }

    if (kod == BUTON1 || kod == WOKWI_BUTON1) {
      toggleLed(0);
    } else if (kod == BUTON2 || kod == WOKWI_BUTON2) {
      toggleLed(1);
    } else if (kod == BUTON3 || kod == WOKWI_BUTON3) {
      toggleLed(2);
    } else if (kod == BUTON4 || kod == WOKWI_BUTON4) {
      toggleLed(3);
    }

    IrReceiver.resume();
  }

  delay(50);
}
