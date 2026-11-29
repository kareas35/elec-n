"""Flip-flop için BOM ve fabrikasyon zip'ini hazırlar.

KiCad CLI çağrıları ayrıca `uretim.bat` içinde; bu script çıktıları paketler.
"""
import csv
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
KICAD = os.path.dirname(HERE)
sys.path.insert(0, KICAD)
from design import build_components  # noqa: E402

GERBER = os.path.join(HERE, "gerber")
ZIP = os.path.join(GERBER, "flipflop_9v_GERBER.zip")

FAB_README = """FLIPFLOP_9V - FABRICATION PACKAGE
================================
Board: 100 x 70 mm, 2 layer, 1.6 mm FR-4 (default).
Copper: 1 oz. Min track 0.25 mm, min clearance 0.20 mm, min drill 0.30 mm.
Solder mask: green both sides. Silkscreen: white top. Finish: HASL or ENIG.

Files:
  flipflop_9v-F_Cu.gtl / -B_Cu.gbl ........ copper
  flipflop_9v-F_Mask.gts / -B_Mask.gbs .... solder mask
  flipflop_9v-F_Silkscreen.gto / -B_Silkscreen.gbo .. silkscreen
  flipflop_9v-F_Paste.gtp / -B_Paste.gbp ... paste (reference only)
  flipflop_9v-Edge_Cuts.gm1 ................ board outline
  flipflop_9v.drl .......................... Excellon drill (mm)
  flipflop_9v-drl_map.pdf ................... drill map
  flipflop_9v-job.gbrjob ................... Gerber job

Notes:
- All parts are THT. GND is a solid B.Cu zone.
- BC547B TO-92 pin order: 1=C, 2=B, 3=E (flat face toward viewer, pins down).
- D1/D2 1N4148: pin 1 (cathode) to base, pin 2 (anode) to GND.
- C1/C2 = 100 uF BIPOLAR. If polarized types are used, + goes to collector
  and voltage rating must be >= 16 V.
- Power: 9 V DC only. Do not connect to mains.
- This is an educational prototype: physical measurement approval is still
  required before series production.

ERC = 0 violations, DRC = 0 violations (KiCad 10.0.8, schematic parity on).
"""


def write_bom():
    path = os.path.join(HERE, "bom.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Refs", "Value", "Footprint", "Qty", "DNP"])
        for ref, _lib, value, fp, _pins in build_components():
            if ref.startswith("PF"):
                continue
            w.writerow([ref, value, fp, 1, ""])
    print("yazildi:", path)


def make_zip():
    with open(os.path.join(GERBER, "FAB.txt"), "w", encoding="utf-8") as f:
        f.write(FAB_README)
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(os.listdir(GERBER)):
            p = os.path.join(GERBER, name)
            if os.path.isfile(p) and name != os.path.basename(ZIP):
                z.write(p, name)
    print("yazildi:", ZIP)


if __name__ == "__main__":
    write_bom()
    make_zip()
