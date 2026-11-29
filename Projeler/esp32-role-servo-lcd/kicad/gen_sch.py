"""design.py'den KiCad 10 şematiği (.kicad_sch) üretir.
Bağlantılar net etiketleriyle yapılır; ayrıca 5V uyarı notları şemaya basılır.
"""
import os
import re
import uuid

from design import build_components, NC_NETS, ALL_UNUSED_ESP32, SCH_NOTES
from inspect_pins import pins, block, K

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT = "esp32_role_servo_lcd"


def uid():
    return str(uuid.uuid4())


def lib_symbol_text(lib_id):
    lib, name = lib_id.split(":")
    text = open(f"{K}/symbols/{lib}.kicad_sym", encoding="utf-8").read()
    m = re.search(r'\(symbol "%s"' % re.escape(name), text)
    body = block(text, m.start())
    body = re.sub(r'\(symbol "%s"' % re.escape(name), f'(symbol "{lib}:{name}"', body, count=1)
    return body


def snap(v):
    return round(round(v / 1.27) * 1.27, 2)


def placements():
    return {
        "J1": (snap(25), snap(70)),
        "U1": (snap(55), snap(70)),
        "C1": (snap(25), snap(95)),
        "C2": (snap(55), snap(100)),
        "C3": (snap(80), snap(100)),
        "C4": (snap(330), snap(95)),
        "C5": (snap(355), snap(95)),
        "R_EN": (snap(55), snap(40)),
        "PF1": (snap(20), snap(35)),
        "PF2": (snap(20), snap(115)),
        "PF3": (snap(80), snap(35)),
        "U2": (snap(155), snap(140)),
        "R_LED": (snap(240), snap(70)),
        "D1": (snap(270), snap(70)),
        "SW1": (snap(240), snap(100)),
        "R_SDA": (snap(240), snap(135)),
        "R_SCL": (snap(240), snap(155)),
        "J2": (snap(330), snap(55)),
        "J3": (snap(330), snap(125)),
        "J4": (snap(330), snap(170)),
        "J5": (snap(330), snap(215)),
        "K1": (snap(270), snap(215)),
    }


def pin_points(lib_id, sx, sy):
    res = {}
    for num, _pname, px, py, _ang in pins(*lib_id.split(":")):
        res[num] = (round(sx + float(px), 3), round(sy - float(py), 3))
    return res


def build():
    comps = build_components()
    pos = placements()
    root = uid()

    lib_ids = sorted({c[1] for c in comps})
    lib_syms = "\n".join("    " + lib_symbol_text(l).replace("\n", "\n    ") for l in lib_ids)

    out = []
    out.append('(kicad_sch (version 20250114) (generator "eeschema") (generator_version "10.0")')
    out.append(f'  (uuid "{root}")')
    out.append('  (paper "A3")')
    out.append('  (title_block (title "ESP32 - Role / LED / Servo / LCD / Buton") (rev "V1") '
               '(company "") (comment 1 "GPIO19=BUTON GPIO23=ROLE GPIO18=SERVO GPIO2=LED GPIO21=SDA GPIO22=SCL") '
               '(comment 2 "Buton START/STOP | Acilar 0/15/30/60/90/180 | Harici 5V + ortak GND"))')
    out.append("  (lib_symbols")
    out.append(lib_syms)
    out.append("  )")

    for x, y, text in SCH_NOTES:
        out.append(f'  (text "{text}" (at {x} {y} 0) (effects (font (size 1.6 1.6) (thickness 0.3)) '
                   f'(justify left bottom)) (uuid "{uid()}"))')

    labels = []
    nocon = []
    for ref, lib_id, value, footprint, pinmap in comps:
        sx, sy = pos[ref]
        pp = pin_points(lib_id, sx, sy)
        sym_uuid = uid()
        out.append(f'  (symbol (lib_id "{lib_id}") (at {sx} {sy} 0) (unit 1)')
        out.append('    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)')
        out.append(f'    (uuid "{sym_uuid}")')
        out.append(f'    (property "Reference" "{ref}" (at {sx} {sy - 6} 0) (effects (font (size 1.27 1.27))))')
        out.append(f'    (property "Value" "{value}" (at {sx} {sy + 6} 0) (effects (font (size 1.27 1.27))))')
        out.append(f'    (property "Footprint" "{footprint}" (at {sx} {sy} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
        out.append(f'    (property "Datasheet" "~" (at {sx} {sy} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
        for num in pp:
            out.append(f'    (pin "{num}" (uuid "{uid()}"))')
        out.append(f'    (instances (project "{PROJECT}" (path "/{root}" (reference "{ref}") (unit 1))))')
        out.append("  )")
        for num in pp:
            net = pinmap.get(num)
            if net is None:
                if ref == "U2" and num in ALL_UNUSED_ESP32:
                    nocon.append(pp[num])
                continue
            x, y = pp[num]
            if net in NC_NETS:
                nocon.append((x, y))
            else:
                labels.append((net, x, y))

    for x, y in nocon:
        out.append(f'  (no_connect (at {x} {y}) (uuid "{uid()}"))')
    for net, x, y in labels:
        out.append(f'  (label "{net}" (at {x} {y} 0) (fields_autoplaced yes)')
        out.append('    (effects (font (size 1.27 1.27)) (justify left bottom))')
        out.append(f'    (uuid "{uid()}"))')

    out.append('  (sheet_instances (path "/" (page "1")))')
    out.append(")")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    path = os.path.join(OUT_DIR, f"{PROJECT}.kicad_sch")
    with open(path, "w", encoding="utf-8") as f:
        f.write(build())
    print("yazıldı:", path)
