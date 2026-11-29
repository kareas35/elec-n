"""ESP32 + röle + LED + servo + I2C LCD + start/stop buton - tek kaynak tanım.

Şema (gen_sch.py) ve PCB (gen_pcb.py) bu dosyadan üretilir.

PIN HARİTASI (kullanıcının önceki sketch.ino'su temel alındı):
  GPIO19 -> BUTON  (INPUT_PULLUP, diğer ucu GND)
  GPIO23 -> RÖLE IN (modül çoğu LOW aktif; RELAY_ACTIVE_LOW=true)
  GPIO18 -> SERVO sinyali (harici 5V)
  GPIO2  -> LED (330R ile, ayrıca DevKit üzerindeki onboard LED)
  GPIO21 -> LCD SDA
  GPIO22 -> LCD SCL

ÖNCEKİ SKETCH'TE DÜZELTİLENLER:
  1) Wire.begin(21,22) lcd.init()'den SONRAYDı -> önceye alındı, <Wire.h> eklendi.
  2) LED kontrolü hiç yoktu -> LED_PIN=2 eklendi, start/stop ile yakılıp söndürülüyor.
  3) Adım listesinde 60° yoktu -> {0,15,30,60,90,180} kullanıldı.
  4) Buton debounce'u iki ayrı state değişkeniyle karışıktı -> tek kararlı state.
  5) I2C adres taraması lcd.init() sonrasında çalışıyordu -> isteğe bağlı hale getirildi.

BESLEME:
  J1 = USB +5V (ESP32 DevKit onboard 3V3 regülatörü) / GND
  U1 = AMS1117-3.3 (bare modül kullananlar için; DevKit kullanılırsa atlanabilir)
  J2 = Röle modülü IN / +5V_EXT / GND
  J3 = Servo SIG / +5V_EXT / GND
  J4 = LCD I2C +5V_EXT / GND / SDA / SCL
  Tüm GND'ler ortaktır. Röle bobini ve servo motor USB 5V'undan beslenmez.
"""

PROJECT = "esp32_role_servo_lcd"
BOARD = "ESP32 DevKit V1 (ESP32-WROOM-32)"

ZONE_NETS = set()  # GND de yönlendirilir; ekstra bakır dolgu aşağıda eklenir

TERMINAL = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"
HEADER3 = "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical"
HEADER4 = "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical"
HEADER2 = "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"
R0805 = "Resistor_SMD:R_0805_2012Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"

NC = "NC"


def build_components():
    comps = []

    # --- Besleme ---
    comps.append(("J1", "Connector_Generic:Conn_01x02", "USB +5V / GND", HEADER2,
                  {"1": "+5V_USB", "2": "GND"}))
    comps.append(("U1", "Regulator_Linear:AP1117-15", "AMS1117-3.3",
                  "Package_TO_SOT_SMD:SOT-223-3_TabPin2",
                  {"1": "GND", "2": "+3V3", "3": "+5V_USB"}))
    comps.append(("C1", "Device:C", "10u", C0805, {"1": "+5V_USB", "2": "GND"}))
    comps.append(("C2", "Device:C", "10u", C0805, {"1": "+3V3", "2": "GND"}))
    comps.append(("C3", "Device:C", "100n", C0805, {"1": "+3V3", "2": "GND"}))
    comps.append(("C4", "Device:C", "100u", C0805, {"1": "+5V_EXT", "2": "GND"}))
    comps.append(("C5", "Device:C", "100n", C0805, {"1": "+5V_EXT", "2": "GND"}))
    comps.append(("R_EN", "Device:R", "10k", R0805, {"1": "+3V3", "2": "EN"}))

    # --- ESP32-WROOM-32 / DevKit ---
    esp32 = {
        "1": "GND", "2": "+3V3", "3": "EN",
        "15": "GND", "38": "GND", "39": "GND",
        "24": "LED_SIG",       # IO2
        "30": "SERVO_SIG",     # IO18
        "31": "BUTTON",        # IO19
        "33": "SDA",           # IO21
        "36": "SCL",           # IO22
        "37": "RELAY_IN",      # IO23
    }
    comps.append(("U2", "RF_Module:ESP32-WROOM-32", "ESP32 DevKit V1",
                  "RF_Module:ESP32-WROOM-32", esp32))

    # --- LED (GPIO2) ---
    comps.append(("R_LED", "Device:R", "330R", R0805, {"1": "LED_SIG", "2": "LED_A"}))
    comps.append(("D1", "Device:LED", "LED", "LED_THT:LED_D5.0mm",
                  {"1": "GND", "2": "LED_A"}))  # pin1=K, pin2=A

    # --- Buton (GPIO19, INPUT_PULLUP) ---
    comps.append(("SW1", "Switch:SW_Push", "START/STOP",
                  "Button_Switch_THT:SW_PUSH_6mm", {"1": "BUTTON", "2": "GND"}))

    # --- I2C pull-up (LCD 5V ise seviye uyumu için 3V3'e) ---
    comps.append(("R_SDA", "Device:R", "4k7", R0805, {"1": "+3V3", "2": "SDA"}))
    comps.append(("R_SCL", "Device:R", "4k7", R0805, {"1": "+3V3", "2": "SCL"}))

    # --- Çevre birim bağlantıları ---
    comps.append(("J2", "Connector_Generic:Conn_01x03", "ROLE MODULU IN/5V/GND", HEADER3,
                  {"1": "RELAY_IN", "2": "+5V_EXT", "3": "GND"}))
    comps.append(("J3", "Connector_Generic:Conn_01x03", "SERVO SIG/5V/GND", HEADER3,
                  {"1": "SERVO_SIG", "2": "+5V_EXT", "3": "GND"}))
    comps.append(("J4", "Connector_Generic:Conn_01x04", "LCD I2C 16x2", HEADER4,
                  {"1": "+5V_EXT", "2": "GND", "3": "SDA", "4": "SCL"}))
    comps.append(("J5", "Connector_Generic:Conn_01x02", "YUK COM/NO", TERMINAL,
                  {"1": "LOAD_COM", "2": "LOAD_NO"}))

    # Harici röle modülünün kontakları (PCB'de karşılığı yoktur)
    comps.append(("K1", "Relay:SANYOU_SRD_Form_C", "ROLE MODULU (HARICI)",
                  "Relay_THT:Relay_SPDT_SANYOU_SRD_Series_Form_C",
                  {"1": NC, "2": NC, "3": "LOAD_NO", "4": "LOAD_COM", "5": NC}))

    # ERC: güç girişlerini besleyen PWR_FLAG'ler (PCB'ye alınmaz)
    flag_fp = "Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical"
    comps.append(("PF1", "power:PWR_FLAG", "+5V_USB", flag_fp, {"1": "+5V_USB"}))
    comps.append(("PF2", "power:PWR_FLAG", "GND", flag_fp, {"1": "GND"}))
    # +3V3 için PWR_FLAG eklenmez: U1 pin2 (VO) zaten power output, ikisi çakışırdı.
    return comps


NC_NETS = {NC}
ALL_UNUSED_ESP32 = {
    "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "16", "17",
    "18", "19", "20", "21", "22", "23", "25", "26", "27", "28", "29", "32",
    "34", "35",
}

SCH_NOTES = [
    (20, 18, "ESP32 PINLERI: GPIO19=BUTON | GPIO23=ROLE IN | GPIO18=SERVO | GPIO2=LED | GPIO21=SDA | GPIO22=SCL"),
    (20, 25, "BUTON START/STOP: basinca baslat / tekrar basinca durdur; durunca LED SONER, SERVO 0'a DONER."),
    (20, 32, "ACI DONGUSU: 0 - 15 - 30 - 60 - 90 - 180 derece (LCD'de anlik aci gosterilir)."),
    (20, 39, "ONCEKI SKETCH DUTELTILDI: Wire.begin() LCD'den ONCE | LED_PIN eklendi | 60 derece eklendi."),
    (20, 46, "GORSELDEKI EKSIKLER: ortak GND, role+servo icin HARICI 5V, LCD SDA/SCL=21/22, buton GND'ye."),
    (20, 53, "LCD 5V ise SDA/SCL icin 3V3 uyumlu modul veya seviye kaydirici kullanin."),
    (20, 265, "J1: USB 5V (DevKit)  |  J2: ROLE  |  J3: SERVO  |  J4: LCD I2C  |  J5: YUK COM/NO"),
]
