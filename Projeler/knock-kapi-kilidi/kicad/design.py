"""Gizli Ritim Kapi Kilidi - tek kaynak tanim.

Sema (gen_sch.py), BOM (gen_bom.py) bu dosyadan uretilir.

DEVRE OZETI
  Piezo disk -> 1M GND -> 5.1V zener klempi -> 4k7 seri -> Arduino Nano A0
  A1 -> MG995 servo sinyali
  D6 -> 220R -> yesil LED  |  D4 -> 220R -> kirmizi LED
  D2 -> PROGRAM butonu (dahili pull-up, diger bacak GND)
  Servo gucu: ayri 5V/2A adaptor + 1000uF tampon, GND ortak.
  Arduino USB'den beslenir; 5V pinine ikinci bir 5V kaynagi baglanmaz.

PIN HARITASI (Arduino Nano)
  A0 = vurus sensoru   A1 = servo PWM
  D2 = PROGRAM butonu  D4 = kirmizi LED   D6 = yesil LED

Guvenlik: deneysel egitim devresidir; gercek kilitte anahtar yedek kalmalidir.
"""

PROJECT = "knock_kapi_kilidi"
BOARD = "Gizli Ritim Kapi Kilidi"

NC_NETS = {"NC"}

# --- footprint kisayollari -------------------------------------------------
RTH = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal"
CP = "Capacitor_THT:CP_Radial_D10.0mm_P5.00mm"
ZT = "Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal"
LED5 = "LED_THT:LED_D5.0mm"
NANO = "Module:Arduino_Nano"
SW6 = "Button_Switch_THT:SW_PUSH_6mm"
HDR2 = "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"
HDR3 = "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical"
HDR1 = "Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical"
PIEZO_FP = "Buzzer_Beeper:Buzzer_12x9.5RM7.6"


def build_components():
    """(ref, lib_id, value, footprint, pin->net, dnp)"""
    C = []

    def add(ref, lib, value, fp, pins, dnp=False):
        C.append((ref, lib, value, fp, pins, dnp))

    # --- Guc girisi ve servo ---
    add("J1", "Connector_Generic:Conn_01x02", "5V/2A ADAPTOR", HDR2,
        {"1": "+5V_SERVO", "2": "GND"})
    add("J2", "Connector_Generic:Conn_01x03", "SERVO MG995", HDR3,
        {"1": "GND", "2": "+5V_SERVO", "3": "SERVO_SIG"})
    add("C1", "Device:C_Polarized", "1000uF/25V", CP,
        {"1": "+5V_SERVO", "2": "GND"})

    # --- Vurus sensoru ve A0 koruma ---
    add("PZ1", "Device:Buzzer", "27mm PIEZO", PIEZO_FP,
        {"1": "KNOCK_RAW", "2": "GND"})
    add("R1", "Device:R", "1M", RTH,
        {"1": "KNOCK_RAW", "2": "GND"})
    add("D1", "Device:D_Zener", "1N4733A 5V1", ZT,
        {"1": "KNOCK_RAW", "2": "GND"})
    add("R2", "Device:R", "4k7", RTH,
        {"1": "KNOCK_RAW", "2": "KNOCK_ADC"})

    # --- Gostergeler ---
    add("R3", "Device:R", "220", RTH,
        {"1": "LED_G_CTRL", "2": "LED_G_A"})
    add("D2", "Device:LED", "YESIL", LED5,
        {"1": "GND", "2": "LED_G_A"})
    add("R4", "Device:R", "220", RTH,
        {"1": "LED_R_CTRL", "2": "LED_R_A"})
    add("D3", "Device:LED", "KIRMIZI", LED5,
        {"1": "GND", "2": "LED_R_A"})

    # --- Program butonu ---
    add("SW1", "Switch:SW_Push", "PROGRAM", SW6,
        {"1": "BTN_PROG", "2": "GND"})

    # --- Arduino Nano (kullanilmayan pinler no_connect) ---
    add("U1", "MCU_Module:Arduino_Nano_v2.x", "Arduino Nano", NANO,
        {"4": "GND", "5": "BTN_PROG", "7": "LED_R_CTRL", "9": "LED_G_CTRL",
         "19": "KNOCK_ADC", "20": "SERVO_SIG", "29": "GND"})

    # --- ERC icin guc bayraklari ---
    add("PF1", "power:PWR_FLAG", "PWR_FLAG", HDR1, {"1": "+5V_SERVO"}, True)
    add("PF2", "power:PWR_FLAG", "PWR_FLAG", HDR1, {"1": "GND"}, True)

    return C


SCH_NOTES = [
    (28, 36, "Gizli Ritim Kapi Kilidi - Arduino Nano (USB besleme)"),
    (28, 30, "A0: 1M GND + 5.1V zener + 4k7 seri. Esek 60/1023, 80ms yeniden tetikleme."),
    (28, 24, "Servo beslemesi AYRI 5V/2A adaptorden; GND ortak. C1 servo yaninda."),
    (28, 18, "Arduino 5V pinine harici 5V VERMEYIN (USB + 5V paralel zarar verir)."),
    (28, 12, "J2: 1=GND(kahve) 2=+5V(kirmizi) 3=SIG(turuncu). Ritim 5 vurus, %25 tolerans."),
    (28, 6, "Deneysel egitim devresi. Guvenlik kilidi degildir; yedek anahtar tasiyin."),
]

# ---------------------------------------------------------------------------
# PCB yerlesimi: ref -> (x_mm, y_mm, aci)
# ---------------------------------------------------------------------------
ZONE_NETS = {"GND"}
BOARD_W, BOARD_H = 100.0, 70.0

PCB_PLACE = {
    # --- sol: guc girisi, buton, gostergeler (Nano sol pinleri) ---
    "J1": (8, 8), "C1": (86, 24),
    "SW1": (9, 28),
    "R3": (9, 42), "D2": (22, 42),
    "R4": (9, 52), "D3": (22, 52),
    # --- orta: Arduino Nano ---
    "U1": (36, 12),
    # --- sag: piezo/A0 koruma ve servo konnektoru (Nano sag pinleri) ---
    "J2": (90, 8),
    "PZ1": (60, 20),
    "R1": (60, 32),
    "D1": (60, 40),
    "R2": (60, 48),
}

SILK = [
    (5, 2, "GIZLI RITIM KAPI KILIDI - ARDUINO NANO"),
    (5, 66.5, "J1=5V/2A  J2=SERVO  GND ORTAK  U1=NANO  PZ1=PIEZO  SW1=PROG  D2=YESIL D3=KIRMIZI"),
]
