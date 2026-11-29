/*
  Analog joystick ile iki servo - Arduino Uno
  -------------------------------------------
  Wokwi analog joystick pinleri: VCC, VERT, HORZ, SEL, GND.
  HORZ (yatay cikis / X) -> A0 = sketch'teki xPin
  VERT (dikey cikis / Y) -> A1 = sketch'teki yPin
  SEL (buton) baglanmaz; sketch bu pini hic okumaz.

  Servo 1 sinyal pini D3, Servo 2 sinyal pini D5.
  Analog deger 0..1023 araliginda okunur ve 0..180 dereceye
  donusturulur. Orta konum (512) yaklasik 90 derecedir.

  Not: Gercek PCB'de servo gucu J5'ten gelen ayri 5V kaynaktir;
  Wokwi simulasyonunda iki servo da Arduino 5V'ten beslenir
  ve tum GND'ler ortaktir.
*/

#include <Servo.h>

Servo servo1;  // D3'e bagli servo (xPin / HORZ ekseni)
Servo servo2;  // D5'e bagli servo (yPin / VERT ekseni)

const int xPin = A0;  // HORZ (X) -> A0 (sketch xPin)
const int yPin = A1;  // VERT (Y) -> A1 (sketch yPin)

void setup() {
  Serial.begin(9600);
  servo1.attach(3);
  servo2.attach(5);
  Serial.println(F("Hazir: HORZ(X)->A0(xPin), VERT(Y)->A1(yPin), S1=D3, S2=D5"));
}

void loop() {
  // Joystick eksenlerini oku (orta konumda yaklasik 512).
  int xValue = analogRead(xPin);
  int yValue = analogRead(yPin);

  // 0..1023 analog degerini 0..180 servo acisina cevir.
  int mappedX = map(xValue, 0, 1023, 0, 180);
  int mappedY = map(yValue, 0, 1023, 0, 180);

  servo1.write(mappedX);
  servo2.write(mappedY);

  // Seri monitor debug ciktilari (Wokwi'de 9600 baud).
  Serial.print(F("X="));
  Serial.print(xValue);
  Serial.print(F(" Y="));
  Serial.print(yValue);
  Serial.print(F(" S1="));
  Serial.print(mappedX);
  Serial.print(F(" S2="));
  Serial.println(mappedY);

  delay(30);
}
