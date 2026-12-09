"""design.py'den KiCad 10 şematiği (.kicad_sch) üretir.

Bağlantılar net etiketleriyle kurulur; kullanılmayan bacaklara no-connect
konur. Tel çizmek yerine etiket tabanlı bağlantı kullanılır: bu, otomatik
üretilen şemada istenmeyen çapraz telleri önler.
"""
import os
import uuid

from design import build_components, PROJECT, SCH_NOTES
from pin_helpers import extends_chain, lib_symbol_text, pins

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, f"{PROJECT}.kicad_sch")


def uid():
    return str(uuid.uuid4())


def snap127(v):
    return round(round(v / 1.27) * 1.27, 2)


def placements():
    raw = {
        "J1": (262.0, 100.0),
        "U1": (205.0, 105.0),
        "Q1": (150.0, 100.0),
        "R1": (128.0, 100.0),
        "R2": (172.0, 82.0),
        "R3": (243.0, 128.0),
        "D1": (250.0, 142.0),
        "C1": (55.0, 150.0),
        "D2": (45.0, 135.0),
        "D3": (75.0, 135.0),
        "C2": (95.0, 145.0),
        "D4": (115.0, 145.0),
        "C3": (190.0, 160.0),
        "PF1": (230.0, 60.0),
        "PF2": (250.0, 60.0),
    }
    return {k: (snap127(x), snap127(y)) for k, (x, y) in raw.items()}


def pin_points(lib_id, sx, sy):
    res = {}
    for num, _pname, px, py, _ang in pins(*lib_id.split(":")):
        res[num] = (round(sx + float(px), 3), round(sy - float(py), 3))
    return res


def build():
    comps = build_components()
    pos = placements()
    root = uid()

    lib_order = []
    used = set()
    for lib_id in sorted({c[1] for c in comps}):
        lib, name = lib_id.split(":")
        for base_name in extends_chain(lib, name):
            full = f"{lib}:{base_name}"
            if full not in used:
                used.add(full)
                lib_order.append(full)
    lib_syms = "\n".join(
        "    " + lib_symbol_text(l).replace("\n", "\n    ") for l in lib_order
    )

    out = []
    out.append('(kicad_sch (version 20250114) (generator "eeschema") '
               '(generator_version "10.0")')
    out.append(f'  (uuid "{root}")')
    out.append('  (paper "A4")')
    out.append('  (title_block (title "PIC16F84A Seri Port Programlayici") '
               '(rev "URETIM V1") (company "Elektronik Akademi") '
               '(comment 1 "BC547B + 8.2V zener + 3 x 1N4148 + DB9 / COM") '
               '(comment 2 "+5V seri konnektorden; harici besleme yok (orijinal not)"))')
    out.append("  (lib_symbols")
    out.append(lib_syms)
    out.append("  )")

    for x, y, text in SCH_NOTES:
        out.append(
            f'  (text "{text}" (at {x} {y} 0) '
            f'(effects (font (size 1.5 1.5) (thickness 0.3)) (justify left bottom)) '
            f'(uuid "{uid()}"))'
        )

    labels = []
    for ref, lib_id, value, footprint, pinmap in comps:
        sx, sy = pos[ref]
        pp = pin_points(lib_id, sx, sy)
        out.append(f'  (symbol (lib_id "{lib_id}") (at {sx} {sy} 0) (unit 1)')
        out.append('    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)')
        out.append(f'    (uuid "{uid()}")')
        out.append(f'    (property "Reference" "{ref}" (at {sx} {sy - 6} 0) '
                   f'(effects (font (size 1.27 1.27))))')
        out.append(f'    (property "Value" "{value}" (at {sx} {sy + 6} 0) '
                   f'(effects (font (size 1.27 1.27))))')
        out.append(f'    (property "Footprint" "{footprint}" (at {sx} {sy} 0) '
                   f'(effects (font (size 1.27 1.27)) (hide yes)))')
        out.append(f'    (property "Datasheet" "~" (at {sx} {sy} 0) '
                   f'(effects (font (size 1.27 1.27)) (hide yes)))')
        for num in pp:
            out.append(f'    (pin "{num}" (uuid "{uid()}"))')
        out.append(f'    (instances (project "{PROJECT}" '
                   f'(path "/{root}" (reference "{ref}") (unit 1))))')
        out.append("  )")
        for num, net in pinmap.items():
            x, y = pp[num]
            labels.append((net, x, y))
        for num in pp:
            if num not in pinmap:
                x, y = pp[num]
                out.append(f'  (no_connect (at {x} {y}) (uuid "{uid()}"))')

    for net, x, y in labels:
        out.append(f'  (label "{net}" (at {x} {y} 0) (fields_autoplaced yes)')
        out.append('    (effects (font (size 1.27 1.27)) (justify left bottom))')
        out.append(f'    (uuid "{uid()}"))')

    out.append('  (sheet_instances (path "/" (page "1")))')
    out.append(")")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(build())
    print("yazildi:", OUT)
