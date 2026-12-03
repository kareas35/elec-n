"""design.py'den KiCad 10 sematigi (.kicad_sch) uretir.

Baglantilar net etiketleriyle yapilir. Buyuk semboller icin ref/value
konumu pin sinirlarina gore hesaplanir; kullanilmayan pinler no_connect
olarak isaretlenir.
"""
import os
import re
import uuid

from design import build_components, NC_NETS, SCH_NOTES, PROJECT, BOARD
from inspect_pins import pins, block, K

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

PAPER = "A1"
COLS = 11
CW, CH = 68.0, 60.0
X0, Y0 = 24.0, 64.0


def uid():
    return str(uuid.uuid4())


def lib_symbol_text(lib_id):
    lib, name = lib_id.split(":")
    text = open(f"{K}/symbols/{lib}.kicad_sym", encoding="utf-8").read()
    m = re.search(r'\(symbol "%s"' % re.escape(name), text)
    if not m:
        raise SystemExit(f"Sembol bulunamadi: {lib_id}")
    body = block(text, m.start())
    body = re.sub(r'\(symbol "%s"' % re.escape(name), f'(symbol "{lib}:{name}"', body, count=1)
    return body


def snap(v):
    return round(round(v / 1.27) * 1.27, 2)


def placements(comps):
    """Bilesenleri okuma sirasina gore izgaraya yerlestirir."""
    pos = {}
    for i, (ref, *_rest) in enumerate(comps):
        r, c = divmod(i, COLS)
        pos[ref] = (snap(X0 + c * CW), snap(Y0 + r * CH))
    return pos


def pin_points(lib_id, sx, sy):
    """num -> (x, y, angle)"""
    res = {}
    for num, _pname, px, py, ang in pins(*lib_id.split(":")):
        res[num] = (round(sx + float(px), 3), round(sy - float(py), 3), ang)
    return res


def esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"')


def build():
    comps = build_components()
    pos = placements(comps)
    root = uid()

    lib_ids = sorted({c[1] for c in comps})
    lib_syms = "\n".join("    " + lib_symbol_text(l).replace("\n", "\n    ") for l in lib_ids)

    out = []
    out.append('(kicad_sch (version 20250114) (generator "eeschema") (generator_version "10.0")')
    out.append(f'  (uuid "{root}")')
    out.append(f'  (paper "{PAPER}")')
    out.append('  (title_block (title "%s") (rev "V1") ' % esc(BOARD))
    out.append('    (company "Elektronik Akademi") ')
    out.append('    (comment 1 "BQ24610 | 19V -> 12.6V 2A | 3S Li-Ion") ')
    out.append('    (comment 2 "Arduino Uno + 16x2 I2C LCD (4 pin) monitor") ')
    out.append('    (comment 3 "Deneysel egitim karti - uretim onayi yoktur"))')
    out.append("  (lib_symbols")
    out.append(lib_syms)
    out.append("  )")

    for x, y, text in SCH_NOTES:
        out.append(f'  (text "{esc(text)}" (at {x} {y} 0) (effects (font (size 1.1 1.1)) '
                   f'(justify left bottom)) (uuid "{uid()}"))')

    labels = {}
    nocon = set()

    for ref, lib_id, value, footprint, pinmap, dnp in comps:
        sx, sy = pos[ref]
        pp = pin_points(lib_id, sx, sy)
        if pp:
            xs = [p[0] for p in pp.values()]
            ys = [p[1] for p in pp.values()]
            minx, maxx = min(xs), max(xs)
            miny, maxy = min(ys), max(ys)
        else:
            minx = maxx = sx
            miny = maxy = sy
        cx = (minx + maxx) / 2

        is_flag = ref.startswith("PF")
        is_hole = ref.startswith("H")
        in_bom = "no" if (is_flag or is_hole) else "yes"
        out.append(f'  (symbol (lib_id "{lib_id}") (at {sx} {sy} 0) (unit 1)')
        out.append(f'    (exclude_from_sim {"yes" if (is_flag or is_hole) else "no"}) '
                   f'(in_bom {in_bom}) '
                   f'(on_board {"no" if is_flag else "yes"}) '
                   f'(dnp {"yes" if dnp else "no"})')
        out.append(f'    (uuid "{uid()}")')
        out.append(f'    (property "Reference" "{ref}" (at {snap(cx)} {snap(miny - 2.0)} 0) '
                   f'(effects (font (size 1.27 1.27)) (justify bottom)))')
        out.append(f'    (property "Value" "{esc(value)}" (at {snap(cx)} {snap(maxy + 2.0)} 0) '
                   f'(effects (font (size 1.15 1.15)) (justify top)))')
        out.append(f'    (property "Footprint" "{footprint}" (at {sx} {sy} 0) '
                   f'(effects (font (size 1.27 1.27)) (hide yes)))')
        out.append(f'    (property "Datasheet" "~" (at {sx} {sy} 0) '
                   f'(effects (font (size 1.27 1.27)) (hide yes)))')
        if dnp:
            out.append(f'    (property "DNP" "DNP" (at {sx} {sy} 0) '
                       f'(effects (font (size 1.27 1.27)) (hide yes)))')
        for num in pp:
            out.append(f'    (pin "{num}" (uuid "{uid()}"))')
        out.append(f'    (instances (project "{PROJECT}" (path "/{root}" (reference "{ref}") (unit 1))))')
        out.append("  )")

        for num, (x, y, ang) in pp.items():
            net = pinmap.get(num)
            if net is None or net in NC_NETS:
                nocon.add((x, y))
            else:
                labels[(net, x, y)] = ang

    for x, y in sorted(nocon):
        out.append(f'  (no_connect (at {x} {y}) (uuid "{uid()}"))')

    for (net, x, y), ang in sorted(labels.items()):
        just = "right" if ang == "0" else "left"
        out.append(f'  (label "{net}" (at {x} {y} 0) (fields_autoplaced yes)')
        out.append(f'    (effects (font (size 1.1 1.1)) (justify {just} bottom))')
        out.append(f'    (uuid "{uid()}"))')

    out.append('  (sheet_instances (path "/" (page "1")))')
    out.append(")")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    path = os.path.join(OUT_DIR, f"{PROJECT}.kicad_sch")
    with open(path, "w", encoding="utf-8") as f:
        f.write(build())
    print("yazildi:", path)
