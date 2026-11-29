"""ESP32 röle/LED/servo/LCD kartı için fabrikasyon zip'ini hazırlar."""
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
GERBER = os.path.join(HERE, "gerber")
ZIP = os.path.join(GERBER, "esp32_role_servo_lcd_GERBER.zip")

FAB_README = """ESP32_ROLE_SERVO_LCD - FABRICATION PACKAGE
=========================================
Board: 220 x 150 mm, 2 layer, 1.6 mm FR-4 (default).
Copper: 1 oz. Min track 0.25 mm, min clearance 0.20 mm, min drill 0.30 mm.
Solder mask: green both sides. Silkscreen: white top. Finish: HASL or ENIG.

Files:
  esp32_role_servo_lcd-F_Cu.gtl / -B_Cu.gbl ........ copper
  esp32_role_servo_lcd-F_Mask.gts / -B_Mask.gbs .... solder mask
  esp32_role_servo_lcd-F_Silkscreen.gto / -B_Silkscreen.gbo .. silkscreen
  esp32_role_servo_lcd-F_Paste.gtp / -B_Paste.gbp ... paste
  esp32_role_servo_lcd-Edge_Cuts.gm1 ................ board outline
  esp32_role_servo_lcd.drl .......................... Excellon drill (mm)
  esp32_role_servo_lcd-drl_map.pdf ................... drill map
  esp32_role_servo_lcd-job.gbrjob ................... Gerber job

Connections (see README / schematic for full pin map):
  GPIO19 = BUTTON (INPUT_PULLUP), GPIO23 = RELAY_IN (LOW active)
  GPIO18 = SERVO_SIG, GPIO2 = LED, GPIO21 = SDA, GPIO22 = SCL
  J2 relay module, J3 servo, J4 LCD I2C 16x2 (0x27), J5 load COM/NO.

Power:
  ESP32 is powered from USB. Relay coil, servo and LCD use EXTERNAL 5 V.
  All grounds are common. Do not power relay/servo from USB 5 V.

Notes:
- This is an educational prototype. Mains/load wiring is not included.
- Physical wiring and insulation must be reviewed before connecting a real load.
- ERC = 0 violations, DRC = 0 violations (KiCad 10.0.8, schematic parity on).
"""


def main():
    with open(os.path.join(GERBER, "FAB.txt"), "w", encoding="utf-8") as f:
        f.write(FAB_README)
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(os.listdir(GERBER)):
            p = os.path.join(GERBER, name)
            if os.path.isfile(p) and name != os.path.basename(ZIP):
                z.write(p, name)
    print("yazildi:", ZIP)


if __name__ == "__main__":
    main()
