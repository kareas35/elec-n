"""12 V Li-Ion (3S) sarj devresi + 4 uclu I2C LCD monitor - tek kaynak tanim.

Sema (gen_sch.py) ve PCB (gen_pcb.py) bu dosyadan uretilir.

ELEKTRIKSEL OZET
  3S Li-Ion paket : 9.0 - 12.6 V, 2.0 A sarj (BQ24610)
  Giris           : 19 V / 4 A adaptor (17-24 V aralik)
  Sarj profili    : on-sarj 0.30 A -> CC 2.0 A -> CV 12.60 V
  Zamanlayici     : ~5.2 saat (CTTC = 56 nF)
  Monitor         : Arduino Uno + 16x2 I2C LCD (4 pin), LM2596 ile 5 V

GIRIS GUC YOLU (BQ24610 datasheet, SLUS892D)
  J1 -> F1 -> R1 (RAC 10 mOhm) -> Q1 ACFET --+
                                             |  (ortak source = DIODE_OR)
  Q2 RBFET ----------------------------------+
        +VIN_SYS  <- Q2 drain
  DIODE_OR -> R4 (10R) -> VCC
  Q1/Q2 gate'leri ACDRV'den 1k ile surulur; boylece adaptor ile sistem
  arasinda geri akim bloklayan (reverse blocking) bir anahtar olusur.

PIN HARITASI (Arduino Uno)
  A0 = pil gerilimi (100k/20k)      A1 = sistem girisi (100k/22k)
  D2 = STAT1 (sarj)                 D3 = STAT2 (tamam)
  A4 = SDA                          A5 = SCL

KORUMA / SINIRLAR
  - Giris sigortasi F1 = 3 A; monitor kolu F2 = 0.5 A.
  - D1 = SMBJ24CA TVS (giris transient).
  - NTC yoksa R14 (10k) takilir; takilmazsa TS "soguk" gorur ve
    sarj baslamaz (bilincli guvenli davranis).
  - Bu deneysel bir egitim kartidir; uretim/UL/test onayi yoktur.
"""

PROJECT = "li_ion_3s_sarj_lcd"
BOARD = "3S Li-Ion Sarj + I2C LCD Monitor"

ZONE_NETS = {"GND"}

BOARD_W, BOARD_H = 130.0, 100.0

# --- footprint kisayollari -------------------------------------------------
R0603 = "Resistor_SMD:R_0603_1608Metric"
R0805 = "Resistor_SMD:R_0805_2012Metric"
R2512 = "Resistor_SMD:R_2512_6332Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
C1210 = "Capacitor_SMD:C_1210_3225Metric"
CP8 = "Capacitor_THT:CP_Radial_D8.0mm_P3.50mm"
LED3 = "LED_THT:LED_D3.0mm"
SOT23 = "Package_TO_SOT_SMD:SOT-23"
QFN24 = "Package_DFN_QFN:QFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm"
SOD123 = "Diode_SMD:D_SOD-123"
SMB = "Diode_SMD:D_SMB"
SFUSE = "Fuse:Fuse_1206_3216Metric"
L12 = "Inductor_SMD:L_12x12mm_H6mm"
TB2 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"
TB3 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal"
HDR2 = "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"
HDR4 = "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical"
HDR8 = "Connector_PinHeader_2.54mm:PinHeader_1x08_P2.54mm_Vertical"

PWRFLAG = "Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical"
MOUNT3 = "MountingHole:MountingHole_3.2mm_M3"


def build_components():
    """(ref, lib_id, value, footprint, pin->net, dnp)"""
    C = []

    def add(ref, lib, value, fp, pins, dnp=False):
        C.append((ref, lib, value, fp, pins, dnp))

    # ================= 1) GIRIS / KORUMA / DIODE-OR =================
    add("J1", "Connector_Generic:Conn_01x02", "19V ADAPTOR", TB2,
        {"1": "+VIN_AD", "2": "GND"})
    add("F1", "Device:Fuse", "3A", SFUSE, {"1": "+VIN_AD", "2": "+VIN"})
    add("D1", "Device:D_TVS", "SMBJ24CA", SMB, {"1": "+VIN", "2": "GND"})

    # Girdi akim sensoru (RAC) ve geri akim bloklayan PMOS cifti
    add("R1", "Device:R", "0R010 1W", R2512, {"1": "+VIN", "2": "ACN_SENSE"})
    add("Q1", "Transistor_FET:Q_PMOS_GSD", "AO3401A", SOT23,
        {"1": "AC_G1", "2": "DIODE_OR", "3": "ACN_SENSE"})
    add("Q2", "Transistor_FET:Q_PMOS_GSD", "AO3401A", SOT23,
        {"1": "AC_G2", "2": "DIODE_OR", "3": "+VIN_SYS"})
    add("R2", "Device:R", "1k", R0603, {"1": "ACDRV_N", "2": "AC_G1"})
    add("R3", "Device:R", "1k", R0603, {"1": "ACDRV_N", "2": "AC_G2"})

    # VCC beslemesi (diode-OR noktasindan) ve giris filtreleri
    add("R4", "Device:R", "10R", R0805, {"1": "DIODE_OR", "2": "VCC_IC"})
    add("C4", "Device:C", "1u", C0805, {"1": "VCC_IC", "2": "GND"})
    add("C5", "Device:C", "100n", C0805, {"1": "+VIN", "2": "ACN_SENSE"})
    add("C6", "Device:C", "100n", C0805, {"1": "ACN_SENSE", "2": "GND"})
    add("C7", "Device:C", "100n", C0603, {"1": "VCC_IC", "2": "GND"})

    add("C1", "Device:C_Polarized", "100u/35V", CP8, {"1": "+VIN_SYS", "2": "GND"})
    add("C2", "Device:C", "10u/35V", C1210, {"1": "+VIN_SYS", "2": "GND"})
    add("C3", "Device:C", "100n", C0805, {"1": "+VIN_SYS", "2": "GND"})

    # ================= 2) SARJ KONTROLCUSU =================
    add("U1", "Battery_Management:BQ24610", "BQ24610", QFN24, {
        "1": "ACN_SENSE",   # ACN
        "2": "+VIN",        # ACP
        "3": "ACDRV_N",
        "4": "CE_NET",
        "5": "STAT1",
        "6": "TS",
        "7": "TTC",
        "8": "PG",
        "9": "STAT2",
        "10": "VREF33",
        "11": "ISET1",
        "12": "VFB",
        "13": "SRN",
        "14": "SRP",
        "15": "ISET2",
        "16": "ACSET",
        "17": "GND",
        "18": "REGN",
        "19": "LO_DRV",
        "20": "SW",
        "21": "HI_DRV",
        "22": "BTST",
        # 23 BATDRV kullanilmiyor (power path / BATFET yok)
        "24": "VCC_IC",
        "25": "GND",        # termal pad
    })

    # --- sarj / akim / gerilim ayarlari ---
    add("R5", "Device:R", "100k", R0603, {"1": "VREF33", "2": "CE_NET"})
    add("R6", "Device:R", "100k", R0603, {"1": "VREF33", "2": "ISET1"})
    add("R7", "Device:R", "13.7k", R0603, {"1": "ISET1", "2": "GND"})     # 1.99 A
    add("R8", "Device:R", "100k", R0603, {"1": "VREF33", "2": "ISET2"})
    add("R9", "Device:R", "10k", R0603, {"1": "ISET2", "2": "GND"})       # 0.30 A
    add("R10", "Device:R", "100k", R0603, {"1": "VREF33", "2": "ACSET"})
    add("R11", "Device:R", "32.4k", R0603, {"1": "ACSET", "2": "GND"})    # 4.0 A
    add("R12", "Device:R", "9.31k", R0603, {"1": "VREF33", "2": "TS"})
    add("R13", "Device:R", "430k", R0603, {"1": "TS", "2": "GND"})
    add("R14", "Device:R", "10k (NTC yoksa)", R0603, {"1": "TS", "2": "GND"}, True)
    add("C8", "Device:C", "100n", C0603, {"1": "TS", "2": "GND"})
    add("C9", "Device:C", "56n", C0603, {"1": "TTC", "2": "GND"})
    add("R15", "Device:R", "500k", R0603, {"1": "SRN", "2": "VFB"})
    add("R16", "Device:R", "100k", R0603, {"1": "VFB", "2": "GND"})       # 12.60 V
    add("C10", "Device:C", "22p", C0603, {"1": "SRN", "2": "VFB"})
    add("C11", "Device:C", "100n", C0603, {"1": "SRP", "2": "SRN"})
    add("C12", "Device:C", "1u", C0805, {"1": "REGN", "2": "GND"})
    add("C13", "Device:C", "1u", C0805, {"1": "VREF33", "2": "GND"})

    # ================= 3) GUC KATI (senkron buck) =================
    add("Q3", "Transistor_FET:Q_NMOS_GSD", "AO3400A", SOT23,
        {"1": "HI_G", "2": "SW", "3": "+VIN_SYS"})
    add("R18", "Device:R", "10R", R0603, {"1": "HI_DRV", "2": "HI_G"})
    add("Q4", "Transistor_FET:Q_NMOS_GSD", "AO3400A", SOT23,
        {"1": "LO_G", "2": "GND", "3": "SW"})
    add("R19", "Device:R", "10R", R0603, {"1": "LO_DRV", "2": "LO_G"})
    add("D2", "Device:D_Schottky", "BAT41", SOD123, {"1": "BTST", "2": "REGN"})
    add("C14", "Device:C", "100n", C0603, {"1": "BTST", "2": "SW"})
    add("L1", "Device:L", "6.8u/5A", L12, {"1": "SW", "2": "SRP"})
    add("R17", "Device:R", "0R010 1W", R2512, {"1": "SRP", "2": "SRN"})
    add("C15", "Device:C", "10u/25V", C1210, {"1": "SRN", "2": "GND"})
    add("C16", "Device:C", "10u/25V", C1210, {"1": "SRN", "2": "GND"})
    add("C17", "Device:C_Polarized", "100u/25V", CP8, {"1": "SRN", "2": "GND"})
    add("J2", "Connector_Generic:Conn_01x03", "3S PIL (+/-/NTC)", TB3,
        {"1": "SRN", "2": "GND", "3": "TS"})

    # ================= 4) DURUM LEDLERI =================
    add("R20", "Device:R", "470R", R0603, {"1": "VREF33", "2": "LED1"})
    add("D3", "Device:LED", "KIRMIZI", LED3, {"1": "STAT1", "2": "LED1"})
    add("R21", "Device:R", "470R", R0603, {"1": "VREF33", "2": "LED2"})
    add("D4", "Device:LED", "YESIL", LED3, {"1": "STAT2", "2": "LED2"})
    add("R22", "Device:R", "150R", R0603, {"1": "VREF33", "2": "LED3"})
    add("D5", "Device:LED", "MAVI", LED3, {"1": "PG", "2": "LED3"})
    add("R27", "Device:R", "100k", R0603, {"1": "VREF33", "2": "STAT1"})
    add("R28", "Device:R", "100k", R0603, {"1": "VREF33", "2": "STAT2"})

    # ================= 5) MONITOR: ARDUINO + 4 PIN I2C LCD =================
    add("J3", "Connector_Generic:Conn_01x08", "ARDUINO UNO 8 PIN", HDR8, {
        "1": "UNO_5V", "2": "GND", "3": "A0_VBAT", "4": "A1_VIN",
        "5": "STAT1", "6": "STAT2", "7": "SDA", "8": "SCL"})
    add("J4", "Connector_Generic:Conn_01x04", "I2C LCD 16x2", HDR4, {
        "1": "+5V", "2": "GND", "3": "SDA", "4": "SCL"})
    add("J5", "Connector_Generic:Conn_01x04", "LM2596 MODUL", HDR4, {
        "1": "VBAT_MON", "2": "GND", "3": "+5V", "4": "GND"})
    add("J6", "Connector_Generic:Conn_01x02", "UNO 5V JUMPER", HDR2,
        {"1": "+5V", "2": "UNO_5V"})
    add("J7", "Connector_Generic:Conn_01x02", "MONITOR JUMPER", HDR2,
        {"1": "SRN", "2": "VBAT_F"})
    add("F2", "Device:Fuse", "0.5A", SFUSE, {"1": "VBAT_F", "2": "VBAT_MON"})
    add("C18", "Device:C_Polarized", "100u/16V", CP8, {"1": "VBAT_MON", "2": "GND"})
    add("C19", "Device:C", "100n", C0805, {"1": "VBAT_MON", "2": "GND"})
    add("C20", "Device:C_Polarized", "100u/10V", CP8, {"1": "+5V", "2": "GND"})
    add("C21", "Device:C", "100n", C0805, {"1": "+5V", "2": "GND"})

    # pil ve giris gerilim boluculeri (ADC)
    add("R23", "Device:R", "100k", R0603, {"1": "SRN", "2": "A0_VBAT"})
    add("R24", "Device:R", "20k", R0603, {"1": "A0_VBAT", "2": "GND"})
    add("C22", "Device:C", "100n", C0603, {"1": "A0_VBAT", "2": "GND"})
    add("R25", "Device:R", "100k", R0603, {"1": "+VIN_SYS", "2": "A1_VIN"})
    add("R26", "Device:R", "22k", R0603, {"1": "A1_VIN", "2": "GND"})
    add("C23", "Device:C", "100n", C0603, {"1": "A1_VIN", "2": "GND"})

    # ================= 6) MONTAJ DELIKLERI =================
    for i, (hx, hy) in enumerate([(6, 4), (124, 5), (6, 95), (124, 95)], start=1):
        add(f"H{i}", "Mechanical:MountingHole", "M3", MOUNT3, {})
        PCB_PLACE[f"H{i}"] = (hx, hy, 0)

    # ================= 7) ERC PWR_FLAG (PCB'ye alinmaz) =================
    add("PF1", "power:PWR_FLAG", "GND", PWRFLAG, {"1": "GND"})
    add("PF2", "power:PWR_FLAG", "+VIN_SYS", PWRFLAG, {"1": "+VIN_SYS"})
    add("PF3", "power:PWR_FLAG", "+5V", PWRFLAG, {"1": "+5V"})
    add("PF4", "power:PWR_FLAG", "VCC_IC", PWRFLAG, {"1": "VCC_IC"})
    add("PF5", "power:PWR_FLAG", "SW", PWRFLAG, {"1": "SW"})
    add("PF6", "power:PWR_FLAG", "BTST", PWRFLAG, {"1": "BTST"})
    return C


NC_NETS = set()

# ---------------------------------------------------------------------------
# PCB yerlesimi: ref -> (x_mm, y_mm, aci)
# ---------------------------------------------------------------------------
PCB_PLACE = {
    # --- giris zinciri (sol ust) ---
    "J1": (10, 14), "F1": (18, 5), "D1": (25, 5), "R1": (33, 5),
    "C5": (40, 5), "C6": (47, 5), "Q1": (56, 7), "Q2": (64, 7),
    "R2": (51, 13), "R3": (58, 13),
    "C1": (68, 14), "C2": (77.5, 14), "C3": (82, 14),
    "R4": (50, 34), "C4": (44, 34), "C7": (56, 34),
    "D2": (62, 38), "C14": (55, 39),
    # --- kontrolcu ---
    "U1": (64, 44),
    # --- sol pinler (1-6): ACN/ACP/ACDRV/CE/STAT1/TS ---
    "R12": (32, 48), "R13": (32, 54), "C8": (26, 54), "R14": (26, 48),
    "R5": (48, 56),
    "R27": (30, 60), "R28": (30, 66),
    "R20": (38, 70), "D3": (46, 70),
    "R21": (38, 76), "D4": (46, 76),
    "R22": (56, 72), "D5": (62, 72),
    # --- alt pinler (7-12): TTC/PG/STAT2/VREF/ISET1/VFB ---
    "C9": (56, 58), "C13": (66, 60),
    "R6": (72, 54), "R7": (78, 54),
    "R15": (86, 44), "R16": (92, 44), "C10": (86, 50),
    # --- sag pinler (13-18): SRN/SRP/ISET2/ACSET/GND/REGN ---
    "C12": (73, 40), "C11": (68, 48),
    "R8": (72, 46), "R9": (78, 46),
    "R10": (72, 62), "R11": (78, 62),
    # --- guc kati ---
    "R18": (66, 30), "R19": (66, 36), "Q3": (74, 24), "Q4": (74, 32),
    "L1": (84, 27), "R17": (96, 28),
    "C15": (84, 36), "C16": (90, 36), "C17": (98, 44), "J2": (112, 54),
    # --- monitor ---
    "J3": (14, 80), "J4": (32, 90), "J5": (46, 90),
    "J6": (58, 90), "J7": (65, 90), "F2": (74, 90),
    "C18": (84, 84), "C19": (92, 84), "C20": (100, 84), "C21": (108, 84),
    "R23": (84, 72), "R24": (90, 72), "C22": (96, 72),
    "R25": (102, 72), "R26": (108, 72), "C23": (114, 72),
}

# Semaya basilan notlar: (x, y, metin)
SCH_NOTES = [
    (760, 30, "12 V LI-ION (3S) SARJ + 4 UCLU I2C LCD MONITOR"),
    (760, 38, "GIRIS 19 V / 4 A (17-24 V) | SARJ 12.60 V, 2.0 A"),
    (760, 46, "ON SARJ 0.30 A | ZAMANLAYICI ~5.2 h | 600 kHz"),

    (760, 66, "1) GIRIS / DIODE-OR"),
    (760, 73, "J1 -> F1 3A -> R1 (RAC 10 mOhm) -> Q1 ACFET -> DIODE_OR"),
    (760, 80, "Q2 RBFET: DIODE_OR -> +VIN_SYS (geri akim bloklar)"),
    (760, 87, "VCC = DIODE_OR uzerinden 10R + 1uF"),
    (760, 94, "D1 = SMBJ24CA TVS, C5/C6 = ACP-ACN filtre"),

    (760, 114, "2) SARJ AYARLARI"),
    (760, 121, "ISET1 100k/13.7k = 0.398 V -> 1.99 A"),
    (760, 128, "ISET2 100k/10k = 0.300 V -> 0.30 A"),
    (760, 135, "VFB 500k/100k -> 2.1 x 6 = 12.60 V"),
    (760, 142, "TS 9.31k / (430k || NTC) -> 0-45 C penceresi"),
    (760, 149, "TTC 56nF -> 5.6 min/nF x 56 = 5.2 saat"),
    (760, 156, "ACSET 100k/32.4k = 0.807 V -> 4.0 A giris limiti"),

    (760, 176, "3) GUC KATI"),
    (760, 183, "Q3/Q4 AO3400A, 600 kHz senkron buck"),
    (760, 190, "L1 6.8uH 5A, R17 10 mOhm akim sensoru"),
    (760, 197, "C15/C16 2x10u + C17 100u cikis"),
    (760, 204, "Cikis 12.60 V / 2.0 A -> J2 3S PIL"),
    (760, 211, "LC rezonans = 13.6 kHz (12-17 kHz hedef)"),

    (760, 231, "4) MONITOR"),
    (760, 238, "J3 Arduino: +5V, GND, A0, A1, D2, D3, A4, A5"),
    (760, 245, "A0 = pil 100k/20k | A1 = giris 100k/22k"),
    (760, 252, "J4 = 4 uclu I2C LCD (VCC, GND, SDA, SCL)"),
    (760, 259, "J5 = LM2596 modul (IN+, IN-, OUT+, OUT-), 5.00 V"),
    (760, 266, "J6 = Arduino 5V jumper | J7 = monitor besleme jumper"),
    (760, 273, "R27/R28 = STAT1/2 pull-up (Arduino icin)"),

    (760, 293, "5) DURUM"),
    (760, 300, "D3 kirmizi = STAT1 (sarj)"),
    (760, 307, "D4 yesil = STAT2 (tamam)"),
    (760, 314, "D5 mavi = PG (giris gecerli)"),

    (760, 334, "GUVENLIK"),
    (760, 341, "12 V PIL = 3S (11.1 V nominal, 12.6 V dolu)."),
    (760, 348, "Giris en az 17 V olmali; 12 V adaptorle SARJ OLMAZ."),
    (760, 355, "NTC yoksa R14 10k takin; takmazsaniz sarj baslamaz."),
    (760, 362, "Pili sardiktan sonra 12.60 V'u multimetreyle dogrulayin."),
    (760, 369, "Deneysel egitim karti - uretim/UL onayi yoktur."),
]

SILK = [
    (5, 2, "3S LI-ION SARJ (BQ24610) + I2C LCD MONITOR"),
    (5, 97, "J1=19V  J2=PIL  J3=UNO  J4=LCD  J5=LM2596"),
    (48, 97, "F1=3A  F2=0.5A  |  NTC yoksa R14=10k"),
    (96, 97, "deneysel egitim karti - 12.6V 2A"),
]
