/*
  Arduino Uno ile HC-SR04 ultrasonik sensör ve servo motorlu radar
  -----------------------------------------------------------------
  Bağlantılar:
    HC-SR04 VCC   -> Arduino 5V
    HC-SR04 TRIG  -> Arduino D12
    HC-SR04 ECHO  -> Arduino D11
    HC-SR04 GND   -> Arduino GND
    Servo + (kırmızı)   -> Arduino 5V
    Servo - (kahverengi) -> Arduino GND
    Servo PWM (turuncu)  -> Arduino D5

  Seri çıktı (9600 baud), her satırda:
    <aci>,<mesafe_cm>

  Mesafe 0 ise sensör menzil dışında veya yankı alınamadı demektir.
  Açı 30..150 derece arasında ileri-geri tarama yapar.

  Not: SG90 gibi küçük servolar Arduino 5V hattından beslenebilir.
  Daha büyük servolarda ayrı 5V besleme ve ortak GND kullanılmalıdır.
*/

#include <NewPing.h>
#include <Servo.h>

#define TRIGGER_PIN 12
#define ECHO_PIN 11
#define MAX_DISTANCE 100
#define SERVO_PWM_PIN 5

#define ANGLE_MIN 30
#define ANGLE_MAX 150
#define ANGLE_STEP 1
#define STEP_DELAY_MS 40

Servo myservo;
NewPing sonar(TRIGGER_PIN, ECHO_PIN, MAX_DISTANCE);

int angle = ANGLE_MIN;
int dir = 1;

void setup() {
  Serial.begin(9600);

  myservo.attach(SERVO_PWM_PIN);
  pinMode(TRIGGER_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);

  myservo.write(90);
  delay(500);
  Serial.println(F("# aci,mesafe_cm"));
}

void loop() {
  unsigned int cm = sonar.ping_cm();

  // 0 = yankı yok / menzil dışı; ölçümü geçerli kabul etmiyoruz.
  if (cm == 0 || cm > MAX_DISTANCE) {
    cm = 0;
  }

  Serial.print(angle);
  Serial.print(',');
  Serial.println(cm);

  myservo.write(angle);
  delay(STEP_DELAY_MS);

  angle += dir * ANGLE_STEP;
  if (angle >= ANGLE_MAX) {
    angle = ANGLE_MAX;
    dir = -1;
  } else if (angle <= ANGLE_MIN) {
    angle = ANGLE_MIN;
    dir = 1;
  }
}
