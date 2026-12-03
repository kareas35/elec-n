"""design.py'den BOM uretir (bom.csv + malzeme_listesi.csv)."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import build_components  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cikti")

NOTLAR = {
    "J1": "Harici 5 V / 2 A adaptor girisi (sadece servo beslemesi)",
    "J2": "Servo header: 1=GND, 2=+5V, 3=SIG",
    "C1": "Servo besleme tamponu, servo kablosuna yakin",
    "PZ1": "27 mm piezo disk, kapi ic yuzune yapistirilir",
    "R1": "Piezo yuk direnci (sinyali bosaltir)",
    "D1": "A0 klempi; bantli ucu (katot) sinyal tarafina",
    "R2": "A0'a seri akim sinirlama",
    "R3": "Yesil LED seri direnci",
    "D2": "Yesil LED: dogru ritim",
    "R4": "Kirmizi LED seri direnci",
    "D3": "Kirmizi LED: yanlis ritim",
    "SW1": "PROGRAM butonu (6 mm, dahili pull-up)",
    "U1": "Arduino Nano (USB'den beslenir)",
}


def main():
    comps = [c for c in build_components() if not c[5]]  # DNP haric
    groups = {}
    order = []
    for ref, _lib, value, fp, _pins, _dnp in comps:
        key = (value, fp)
        if key not in groups:
            groups[key] = []
            order.append(key)
        groups[key].append(ref)

    os.makedirs(OUT, exist_ok=True)

    with open(os.path.join(OUT, "bom.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Ref", "Value", "Footprint", "Qty"])
        for key in order:
            refs = groups[key]
            w.writerow([",".join(refs), key[0], key[1], len(refs)])

    with open(os.path.join(OUT, "malzeme_listesi.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Referans", "Deger", "Kilic", "Adet", "Not"])
        for key in order:
            refs = groups[key]
            notlar = [NOTLAR[r] for r in refs if r in NOTLAR]
            w.writerow([",".join(refs), key[0], key[1], len(refs),
                        " | ".join(dict.fromkeys(notlar))])

    print("yazildi:", os.path.join(OUT, "bom.csv"))
    print("yazildi:", os.path.join(OUT, "malzeme_listesi.csv"), "| satir:", len(order))


if __name__ == "__main__":
    main()
