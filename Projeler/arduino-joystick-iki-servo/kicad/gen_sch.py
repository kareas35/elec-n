"""design.py'den KiCad 10 şematiği (.kicad_sch) üretir.

Bağlantılar net etiketleriyle yapılır; kullanılmayan joystick SW pini
no_connect olarak işaretlenir ve besleme uyarıları şemaya basılır.
"""
import os
import re
import uuid

from design import build_components, NC_NETS, SCH_NOTES, PROJECT
from inspect_pins import pins, block, K

OUT_DIR = os.path.dirname(os.path.abspath(__file__))


def uid():
    return str(uuid.uuid4())


def lib_symbol_text(lib_id):
    lib, name = lib_id.split(":")
    text = open(f"{K}/symbols/{lib}.kicad_sym", encoding="utf-8").read()
    m = re.search(r'\(symbol "%s"' % re.escape(name), text)
    if not m:
        raise SystemExit(f"Sembol bulunamadı: {lib_id}")
    body = block(text, m.start())
    body = re.sub(r'\(symbol "%s"' % re.escape(name), f'(symbol "{lib}:{name}"', body, count=1)
    return body


def snap(v):
    return round(round(v / 1.27) * 1.27, 2)


def placements():
    return {
        "J1": (snap(45), snap(75)),
        "J2": (snap(120), snap(75)),
        "J3": (snap(215), snap(55)),
        "J4": (snap(215), snap(105)),
        "J5": (snap(215), snap(155)),
        "C1": (snap(140), snap(155)),
        "C2": (snap(165), snap(155)),
        "C3": (snap(75), snap(150)),
        "PF1": (snap(30), snap(60)),
        "PF2": (snap(30), snap(130)),
        "PF3": (snap(140), snap(70)),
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
    out.append('  (paper "A4")')
    out.append('  (title_block (title "Arduino Uno - Joystick ve Iki Servo") (rev "V1") '
               '(company "Elektronik Akademi") '
               '(comment 1 "X=A0 Y=A1 SERVO1=D3 SERVO2=D5") '
               '(comment 2 "Ortak GND - servo gucu harici 5V"))')
    out.append("  (lib_symbols")
    out.append(lib_syms)
    out.append("  )")

    for x, y, text in SCH_NOTES:
        out.append(f'  (text "{text}" (at {x} {y} 0) (effects (font (size 1.4 1.4) (thickness 0.3)) '
                   f'(justify left bottom)) (uuid "{uid()}"))')

    labels = []
    nocon = []
    for ref, lib_id, value, footprint, pinmap in comps:
        sx, sy = pos[ref]
        pp = pin_points(lib_id, sx, sy)
        out.append(f'  (symbol (lib_id "{lib_id}") (at {sx} {sy} 0) (unit 1)')
        out.append('    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)')
        out.append(f'    (uuid "{uid()}")')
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
            if net is None or net in NC_NETS:
                nocon.append(pp[num])
            else:
                labels.append((net, *pp[num]))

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
