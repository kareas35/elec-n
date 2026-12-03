"""design.py'den KiCad 10 şematiği (.kicad_sch) üretir.

Bağlantılar net etiketleriyle kurulur; güvenlik/bacak notları şemaya basılır.
"""
import os
import uuid

from design import build_components, PROJECT, SCH_NOTES
from pin_helpers import extends_chain, lib_symbol_text, pins
from wires import route, wire_lines

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, f"{PROJECT}.kicad_sch")


def uid():
    return str(uuid.uuid4())


def snap(v):
    return round(round(v / 1.27) * 1.27, 2)


def placements():
    return {
        "J1": (snap(20), snap(60)),
        "PF1": (snap(20), snap(35)),
        "PF2": (snap(20), snap(80)),
        "C3": (snap(40), snap(80)),
        "TP6": (snap(20), snap(100)),
        "TP5": (snap(40), snap(100)),
        "R1": (snap(60), snap(30)),
        "LED1": (snap(75), snap(30)),
        "TP3": (snap(55), snap(45)),
        "Q1": (snap(85), snap(60)),
        "R3": (snap(75), snap(75)),
        "D1": (snap(60), snap(100)),
        "TP1": (snap(45), snap(120)),
        "C2": (snap(110), snap(50)),
        "C1": (snap(110), snap(105)),
        "R4": (snap(180), snap(30)),
        "LED2": (snap(195), snap(30)),
        "TP4": (snap(200), snap(45)),
        "Q2": (snap(190), snap(60)),
        "R2": (snap(205), snap(75)),
        "D2": (snap(220), snap(100)),
        "TP2": (snap(235), snap(120)),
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
    out.append('  (title_block (title "9V Astable Multivibrator - LED Flip-Flop") '
               '(rev "URETIM V1") (company "Elektronik Akademi") '
               '(comment 1 "BC547B TO-92 (1=C 2=B 3=E) | 1N4148 B-E clamp | 100uF bipolar") '
               '(comment 2 "9V DC ONLY - no mains - physical prototype measurement required"))')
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

    for net, x, y in labels:
        out.append(f'  (label "{net}" (at {x} {y} 0) (fields_autoplaced yes)')
        out.append('    (effects (font (size 1.27 1.27)) (justify left bottom))')
        out.append(f'    (uuid "{uid()}"))')

    # Bağlantı telleri: her net için pinler L şeklinde tellerle birleştirilir.
    pins_by_net = {}
    for ref, lib_id, value, footprint, pinmap in comps:
        sx, sy = pos[ref]
        pp = pin_points(lib_id, sx, sy)
        for num, net in pinmap.items():
            pins_by_net.setdefault(net, []).append(pp[num])
    segs, fails, juncs = route(pins_by_net)
    if fails:
        print("UYARI: tel çizilemeyen bağlantılar:", fails)
    out.extend(wire_lines(segs, juncs, uid))

    out.append('  (sheet_instances (path "/" (page "1")))')
    out.append(")")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(build())
    print("yazildi:", OUT)
