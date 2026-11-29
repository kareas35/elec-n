"""Arduino Uno + analog joystick + iki servo - tek kaynak devre tanımı.

Şema (gen_sch.py) ve PCB (gen_pcb.py) bu dosyadan üretilir.

KULLANICI SKETCH'İNİN PIN HARİTASI:
  Joystick X (VRx / HORZ) -> Arduino A0 (analogRead(0))
  Joystick Y (VRy / VERT) -> Arduino A1 (analogRead(1))
  Servo 1 sinyali         -> Arduino D3  (servo1.attach(3))
  Servo 2 sinyali         -> Arduino D5  (servo2.attach(5))
  Joystick VCC            -> Arduino +5V
  Tüm GND'ler ortaktır.

PCB, Arduino Uno'ya jumper kablo ile bağlanan küçük bir adaptör kartıdır:
  J1 = Arduino bağlantısı (A0, A1, D3, D5, +5V, GND)
  J2 = Joystick modülü (KY-023 / analog joystick)
  J3 = Servo 1 (SG90) sinyal / +5V_EXT / GND
  J4 = Servo 2 (SG90) sinyal / +5V_EXT / GND
  J5 = Harici 5 V girişi (+5V_EXT / GND)

Servolar USB'den beslenmez: iki servonun ortak 5 V kaynağı J5'ten gelir.
Joystick düşük akım çektiği için Arduino'nun 5 V'undan beslenir.
"""

PROJECT = "arduino_joystick_iki_servo"
BOARD = "Arduino Uno (ATmega328P)"

ZONE_NETS = set()  # GND yönlendirilir; ayrıca arka yüzde bakır dolgu var

HEADER6 = "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical"
HEADER5 = "Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical"
HEADER3 = "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical"
TERMINAL = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"
C_ELECTRO = "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm"
C_CERAMIC = "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm"


def build_components():
    comps = []

    # J1: Arduino Uno tarafı (kart, kablo ile Arduino pinlerine gider)
    comps.append((
        "J1", "Connector_Generic:Conn_01x06", "ARDUINO UNO",
        HEADER6,
        {"1": "A0_X", "2": "A1_Y", "3": "D3_S1", "4": "D5_S2", "5": "+5V", "6": "GND"},
    ))

    # J2: analog joystick modülü. Pin 5 (SW/SEL) sketch'te kullanılmıyor.
    comps.append((
        "J2", "Connector_Generic:Conn_01x05", "JOYSTICK (VRx/VRy/SW)",
        HEADER5,
        {"1": "+5V", "2": "GND", "3": "A0_X", "4": "A1_Y"},
    ))

    # J3 / J4: servolar. Sinyal Arduino'dan, güç harici kaynaktan.
    comps.append((
        "J3", "Connector_Generic:Conn_01x03", "SERVO 1 - D3",
        HEADER3, {"1": "D3_S1", "2": "+5V_EXT", "3": "GND"},
    ))
    comps.append((
        "J4", "Connector_Generic:Conn_01x03", "SERVO 2 - D5",
        HEADER3, {"1": "D5_S2", "2": "+5V_EXT", "3": "GND"},
    ))

    # J5: harici 5 V kaynağı (servo gücü)
    comps.append((
        "J5", "Connector_Generic:Conn_01x02", "HARICI 5V (SERVO)",
        TERMINAL, {"1": "+5V_EXT", "2": "GND"},
    ))

    # Filtre kapasitörleri
    comps.append(("C1", "Device:C", "100u", C_ELECTRO,
                  {"1": "+5V_EXT", "2": "GND"}))
    comps.append(("C2", "Device:C", "100n", C_CERAMIC,
                  {"1": "+5V_EXT", "2": "GND"}))
    comps.append(("C3", "Device:C", "100n", C_CERAMIC,
                  {"1": "+5V", "2": "GND"}))

    # ERC: güç ağlarını besleyen PWR_FLAG'ler (PCB'ye alınmaz)
    flag_fp = "Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical"
    comps.append(("PF1", "power:PWR_FLAG", "+5V", flag_fp, {"1": "+5V"}))
    comps.append(("PF2", "power:PWR_FLAG", "GND", flag_fp, {"1": "GND"}))
    comps.append(("PF3", "power:PWR_FLAG", "+5V_EXT", flag_fp, {"1": "+5V_EXT"}))
    return comps


NC_NETS = set()

# Şemaya basılan notlar: (x, y, metin)
SCH_NOTES = [
    (20, 18, "ARDUINO UNO: JOYSTICK X -> A0 (analogRead 0) | Y -> A1 (analogRead 1)"),
    (20, 25, "SERVO 1 SINYAL -> D3 | SERVO 2 SINYAL -> D5 (Servo.h, 0-180 derece)"),
    (20, 32, "JOYSTICK VCC -> ARDUINO +5V | JOYSTICK GND, SERVO GND, KAYNAK GND ORTAK"),
    (20, 39, "SERVO GUCU HARICI 5V: J5'ten gelir, Arduino USB 5V'una BAGLANMAZ"),
    (20, 46, "J2 PIN5 (SW/SEL) KULLANILMIYOR: sketch'te buton okuması yok"),
    (20, 53, "map(analogRead, 0, 1023, 0, 180) -> servo.write(aci); delay(30)"),
    (20, 160, "J1: ARDUINO | J2: JOYSTICK | J3/J4: SERVO 1/2 | J5: HARICI 5V"),
    (20, 167, "DENEYSEL EGITIM DEVRESI - FIZIKSEL GUVENLIK ONAYI YOKTUR"),
]
