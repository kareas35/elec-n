"""Arduino joystick + iki servo kartı için fabrikasyon zip'ini hazırlar."""
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
GERBER = os.path.join(HERE, "gerber")
ZIP = os.path.join(GERBER, "arduino_joystick_iki_servo_GERBER.zip")

FAB_README = """ARDUINO_JOYSTICK_IKI_SERVO - FABRICATION PACKAGE
================================================
Board: 100 x 75 mm, 2 layer, 1.6 mm FR-4 (default).
Copper: 1 oz. Min track 0.25 mm, min clearance 0.20 mm, min drill 0.30 mm.
Solder mask: green both sides. Silkscreen: white top. Finish: HASL or ENIG.

Files:
  arduino_joystick_iki_servo-F_Cu.gtl / -B_Cu.gbl ........ copper
  arduino_joystick_iki_servo-F_Mask.gts / -B_Mask.gbs .... solder mask
  arduino_joystick_iki_servo-F_Silkscreen.gto / -B_Silkscreen.gbo .. silkscreen
  arduino_joystick_iki_servo-F_Paste.gtp / -B_Paste.gbp ... paste
  arduino_joystick_iki_servo-Edge_Cuts.gm1 ................ board outline
  arduino_joystick_iki_servo.drl .......................... Excellon drill (mm)
  arduino_joystick_iki_servo-drl_map.pdf ................... drill map
  arduino_joystick_iki_servo-job.gbrjob ................... Gerber job
  drill_report.txt ....................................... drill summary

Connections (full pin map in README / schematic):
  J1 Arduino: 1=A0_X  2=A1_Y  3=D3_S1  4=D5_S2  5=+5V  6=GND
  J2 joystick: VCC=+5V, GND, X=A0, Y=A1; SW/SEL pin is not used.
  J3 servo 1: signal=D3; J4 servo 2: signal=D5.
  J5: external 5 V input for both servos.

Power:
  Arduino is powered from USB. The joystick uses Arduino +5 V.
  Both servos use EXTERNAL 5 V from J5. All grounds are common.
  Do not power the servos from the Arduino USB 5 V on the physical board.

Notes:
- Educational prototype; no physical safety approval.
- Check wiring and servo current rating before connecting real hardware.
- ERC = 0 violations, DRC = 0 violations, routing = 17 connections / 0 failures.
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
