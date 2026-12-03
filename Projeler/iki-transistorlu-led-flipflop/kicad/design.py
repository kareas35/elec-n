"""9 V iki transistörlü LED flip-flop (astable multivibratör) tek kaynak tanımı.

Şema (gen_sch.py) ve PCB (gen_pcb.py) bu dosyadan üretilir.
Orijinal SimulIDE dosyası değiştirilmez; bu dosya fiziksel doğrulanmış
üretim varyantını tanımlar: BC547B + 1N4148 ters B-E kelepçe + bipolar 100 uF.
"""

PROJECT = "flipflop_9v"

TERMINAL = ("TerminalBlock_Phoenix:"
            "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal")
TO92 = "Package_TO_SOT_THT:TO-92_Inline"
DIODE = "Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal"
RES = ("Resistor_THT:"
       "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal")
CAP_BI = "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm"
CAP_DISC = "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm"
LED_FP = "LED_THT:LED_D5.0mm"
TP_FP = "TestPoint:TestPoint_THTPad_D1.5mm_Drill0.7mm"
PF_FP = "Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical"

# GND bakır dolgu ile bağlanır; yönlendirici diğer netleri çizer.
ZONE_NETS = {"GND"}


def build_components():
    """(ref, lib_id, value, footprint, {pin: net})"""
    c = []
    c.append(("J1", "Connector_Generic:Conn_01x02", "+9V / GND", TERMINAL,
              {"1": "+9V", "2": "GND"}))
    c.append(("C3", "Device:C", "100n", CAP_DISC,
              {"1": "+9V", "2": "GND"}))

    c.append(("R1", "Device:R", "330R", RES,
              {"1": "+9V", "2": "LED1_A"}))
    c.append(("R2", "Device:R", "10k", RES,
              {"1": "+9V", "2": "BASE2"}))
    c.append(("R3", "Device:R", "10k", RES,
              {"1": "+9V", "2": "BASE1"}))
    c.append(("R4", "Device:R", "330R", RES,
              {"1": "+9V", "2": "LED2_A"}))

    c.append(("LED1", "Device:LED", "RED 5mm", LED_FP,
              {"1": "COL1", "2": "LED1_A"}))   # 1=K -> Q1 kollektörü
    c.append(("LED2", "Device:LED", "GREEN 5mm", LED_FP,
              {"1": "COL2", "2": "LED2_A"}))

    # Kalıtsal BC547/1N4148 sembolleri yerine pin geometrisi olan taban
    # semboller kullanılır; değer alanında gerçek parça numarası yazılır.
    c.append(("Q1", "Transistor_BJT:Q_NPN_CBE", "BC547B", TO92,
              {"1": "COL1", "2": "BASE1", "3": "GND"}))  # 1=C 2=B 3=E
    c.append(("Q2", "Transistor_BJT:Q_NPN_CBE", "BC547B", TO92,
              {"1": "COL2", "2": "BASE2", "3": "GND"}))

    c.append(("D1", "Diode:1N4001", "1N4148", DIODE,
              {"1": "BASE1", "2": "GND"}))   # 1=K -> baz, 2=A -> GND
    c.append(("D2", "Diode:1N4001", "1N4148", DIODE,
              {"1": "BASE2", "2": "GND"}))

    c.append(("C1", "Device:C_Polarized", "100u BIPOLAR", CAP_BI,
              {"1": "COL1", "2": "BASE2"}))   # + taraf kollektör
    c.append(("C2", "Device:C_Polarized", "100u BIPOLAR", CAP_BI,
              {"1": "COL2", "2": "BASE1"}))

    c.append(("TP1", "Connector:TestPoint", "BASE1", TP_FP, {"1": "BASE1"}))
    c.append(("TP2", "Connector:TestPoint", "BASE2", TP_FP, {"1": "BASE2"}))
    c.append(("TP3", "Connector:TestPoint", "COL1", TP_FP, {"1": "COL1"}))
    c.append(("TP4", "Connector:TestPoint", "COL2", TP_FP, {"1": "COL2"}))
    c.append(("TP5", "Connector:TestPoint", "GND", TP_FP, {"1": "GND"}))
    c.append(("TP6", "Connector:TestPoint", "+9V", TP_FP, {"1": "+9V"}))

    # ERC işaretleri; PCB'ye alınmaz.
    c.append(("PF1", "power:PWR_FLAG", "+9V", PF_FP, {"1": "+9V"}))
    c.append(("PF2", "power:PWR_FLAG", "GND", PF_FP, {"1": "GND"}))
    return c


SCH_NOTES = [
    (18, 164, "9 V DC ONLY - NO MAINS. Prototype onayi: fiziksel olcum gerekir."),
    (18, 171, "BC547B TO-92: duz yuz one, bacaklar asagi = 1:C  2:B  3:E"),
    (18, 178, "D1/D2 1N4148: katot(1) BAZ'a, anot(2) GND'ye - ters B-E siniri asmaz."),
    (18, 185, "C1/C2 100 uF BIPOLAR secildi; polarize kullanilirsa + kollektorde, - bazda ve >=16 V."),
    (18, 192, "C1: COL1 -> BASE2   |   C2: COL2 -> BASE1   |   C3: 100n besleme bypass"),
    (18, 150, "Hesaplanan: t_durum = 0.156 s, T = 0.312 s, f ~ 3.2 Hz (kelepceli surum)."),
    (18, 157, "SimulIDE orijinalinde kelepce diyot yoktur; animasyonu kavramsal, PCB surumu guvenli."),
]

NO_PCB = {"PF1", "PF2"}
