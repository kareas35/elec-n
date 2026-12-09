"""PIC16F84A seri port programlayıcı - tek kaynak tanımı.

Orijinal yayın (2010) devresinin izlerinden yeniden çizilmiş, KiCad 10
üretim varyantıdır. Bileşen listesi orijinal şemadan alınmıştır:
BC547B, 8.2 V zener, 3 x 1N4148, 2 x 10K, 100n, 10uF, DB9, PIC16F84A.

VPP, DTR ucunun RS-232 salınımından 100n + 2 x 1N4148 ile üretilir ve
8.2 V zener ile VDD'ye göre kelepçelenir (VPP ~= 5 + 8.2 = 13.2 V).
BC547B, TXD'yi TTL seviyesine çevirir (PGD). PGC, RTS'ten 10K ile
sürülür. +5 V, DB9 9. ucundan alınır (özel kablo / +5 V veren port).

Şema (gen_sch.py) ve PCB (gen_pcb.py) bu dosyadan üretilir.
"""

PROJECT = "pic16f84_programlayici"

DB9 = "Connector_Dsub:DSUB-9_Socket_Vertical_P2.77x2.84mm"
DIP18 = "Package_DIP:DIP-18_W7.62mm_Socket"
TO92 = "Package_TO_SOT_THT:TO-92_Inline"
DIODE = "Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal"
RES = ("Resistor_THT:"
       "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal")
CAP_DISC = "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm"
CAP_EL = "Capacitor_THT:CP_Radial_D8.0mm_P3.50mm"
PF_FP = "Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical"

# GND arka bakır dolgu ile bağlanır; yönlendirici diğer netleri çizer.
ZONE_NETS = {"GND"}


def build_components():
    """(ref, lib_id, value, footprint, {pin: net})"""
    c = []

    # --- Seri port (DB9 dişi) -------------------------------------------------
    c.append(("J1", "Connector:DE9_Socket", "DB9 FEMALE", DB9,
              {"2": "PGD", "3": "TXD_IN", "4": "DTR_PUMP",
               "5": "GND", "7": "RTS_IN", "9": "+5V"}))
    # Kullanılmayan uçlar: 1 DCD, 6 DSR, 8 CTS -> no-connect

    # --- Hedef mikrodenetleyici ----------------------------------------------
    c.append(("U1", "MCU_Microchip_PIC16:PIC16F84A-XXP", "PIC16F84A", DIP18,
              {"4": "VPP", "5": "GND", "12": "PGC", "13": "PGD",
               "14": "+5V"}))

    # --- RS-232 -> TTL veri çevirici -----------------------------------------
    c.append(("Q1", "Transistor_BJT:Q_NPN_CBE", "BC547B", TO92,
              {"1": "PGD", "2": "Q1_B", "3": "GND"}))
    c.append(("R1", "Device:R", "10K", RES,
              {"1": "TXD_IN", "2": "Q1_B"}))
    c.append(("R2", "Device:R", "10K", RES,
              {"1": "+5V", "2": "PGD"}))
    c.append(("R3", "Device:R", "10K", RES,
              {"1": "RTS_IN", "2": "PGC"}))
    c.append(("D1", "Diode:1N4001", "1N4148", DIODE,
              {"1": "+5V", "2": "PGC"}))   # 1=K -> +5V, 2=A -> PGC kelepçe

    # --- VPP gerilim çoğaltıcı (DTR ile pompalanır) --------------------------
    c.append(("C1", "Device:C", "100n", CAP_DISC,
              {"1": "DTR_PUMP", "2": "PUMP"}))
    c.append(("D2", "Diode:1N4001", "1N4148", DIODE,
              {"1": "PUMP", "2": "GND"}))   # 1=K -> PUMP, 2=A -> GND
    c.append(("D3", "Diode:1N4001", "1N4148", DIODE,
              {"1": "VPP", "2": "PUMP"}))   # 1=K -> VPP, 2=A -> PUMP
    c.append(("D4", "Device:D_Zener", "8.2V", DIODE,
              {"1": "VPP", "2": "+5V"}))    # 1=K -> VPP, 2=A -> +5V
    c.append(("C2", "Device:C_Polarized", "10uF", CAP_EL,
              {"1": "VPP", "2": "GND"}))    # + -> VPP
    c.append(("C3", "Device:C", "100n", CAP_DISC,
              {"1": "+5V", "2": "GND"}))    # VDD dekuplaj (ek)

    # ERC işaretleri; PCB'ye alınmaz.
    c.append(("PF1", "power:PWR_FLAG", "+5V", PF_FP, {"1": "+5V"}))
    c.append(("PF2", "power:PWR_FLAG", "GND", PF_FP, {"1": "GND"}))
    return c


SCH_NOTES = [
    (18, 170, "PIC16F84A SERI PORT PROGRAMLAYICI - orijinal 2010 devresinden yeniden cizim"),
    (18, 176, "VPP = VDD + 8.2V ~ 13.2V. DTR salinimi C1/D2/D3 ile yukseltilir, D4 kelepceler."),
    (18, 182, "Q1 BC547B: 1=C(PGD) 2=B(R1) 3=E(GND). TXD RS-232 seviyesini TTL'e cevirir."),
    (18, 188, "PGC = RTS uzerinden 10K (R3); D1 pozitif tepeyi +5V'a kelepceler."),
    (18, 194, "+5V, DB9 9. ucundan alinir. Standart portta 5V yoksa 9. uca 5V verilmelidir."),
    (18, 200, "UYARI: Eski RS-232 seviyeleri (-12V/+12V) vardir; yalnizca uygun kablo kullanin."),
]
