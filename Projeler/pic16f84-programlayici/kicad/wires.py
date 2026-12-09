"""Net başına pinleri ortogonal (L şeklinde) tellerle bağlayan basit yönlendirici.

Kurallar:
 - Bir tel, başka bir netin pininin veya telinin üzerinden geçmez (KiCad'de
   bu bağlantı oluşturur ve ERC'de kısa devre olur).
 - Tel uçları ve köşeler 1,27 mm ızgarasında tutulur.
 - Aynı netin 3 veya daha fazla tel ucunun birleştiği ya da bir telin
   ortasına T ile bağlanan noktalara junction (düğüm noktası) konur.
"""

GRID = 1.27


def key(x, y):
    return (round(x / GRID), round(y / GRID))


def cells_on(p, q):
    """p-q arasındaki ızgara hücreleri (uçlar dahil); yalnız yatay/dikey."""
    (x1, y1), (x2, y2) = key(*p), key(*q)
    if x1 == x2:
        step = 1 if y2 >= y1 else -1
        return [(x1, y) for y in range(y1, y2 + step, step)]
    if y1 == y2:
        step = 1 if x2 >= x1 else -1
        return [(x, y1) for x in range(x1, x2 + step, step)]
    raise ValueError("yalnız ortogonal")


def options(a, b, xs, ys):
    """a-b için aday tel yolları: L (2 parça) ve Z (3 parça) şekilleri."""
    out = []
    for corner in ((b[0], a[1]), (a[0], b[1])):
        out.append([(a, corner), (corner, b)] if corner not in (a, b) else [(a, b)])
    # Z: dikey orta kolon / yatay orta satır (pin koordinatları ve yakın kaydırmalar)
    cols = set()
    for x in xs:
        for d in (0, 1, -1, 2, -2, 3, -3):
            cols.add(round(x + d * GRID, 2))
    rows = set()
    for y in ys:
        for d in (0, 1, -1, 2, -2, 3, -3):
            rows.add(round(y + d * GRID, 2))
    for c in sorted(cols, key=lambda c: abs(c - (a[0] + b[0]) / 2)):
        m1, m2 = (c, a[1]), (c, b[1])
        out.append([(a, m1), (m1, m2), (m2, b)])
    for r in sorted(rows, key=lambda r: abs(r - (a[1] + b[1]) / 2)):
        m1, m2 = (a[0], r), (b[0], r)
        out.append([(a, m1), (m1, m2), (m2, b)])
    return [[leg for leg in o if leg[0] != leg[1]] or [(a, b)] for o in out]


def route(pins_by_net):
    """pins_by_net: {net: [(x, y), ...]} -> (segments, failures, junctions)

    segments: {net: [((x1,y1),(x2,y2)), ...]} (mm koordinatları)
    """
    pin_owner = {}
    for net, pts in pins_by_net.items():
        for p in pts:
            pin_owner[key(*p)] = net

    all_xs = sorted({p[0] for pts in pins_by_net.values() for p in pts})
    all_ys = sorted({p[1] for pts in pins_by_net.values() for p in pts})
    occ = {}          # hücre -> net (tel)
    segments = {}
    failures = []

    for net in sorted(pins_by_net):
        pts = list(dict.fromkeys(pins_by_net[net]))  # tekrarsız, sıralı
        if len(pts) < 2:
            continue
        connected = [pts[0]]
        remaining = pts[1:]
        segments[net] = []
        while remaining:
            cands = sorted(
                ((abs(a[0] - b[0]) + abs(a[1] - b[1]), a, b)
                 for a in connected for b in remaining)
            )
            done = False
            for _, a, b in cands:
                for legs in options(a, b, all_xs, all_ys):
                    cells = []
                    for p, q in legs:
                        cells += cells_on(p, q)
                    ok = True
                    for c in cells:
                        o = pin_owner.get(c)
                        if o is not None and o != net:
                            ok = False
                            break
                        t = occ.get(c)
                        if t is not None and t != net:
                            ok = False
                            break
                    if not ok:
                        continue
                    for c in cells:
                        occ[c] = net
                    for p, q in legs:
                        if p != q:
                            segments[net].append((p, q))
                    connected.append(b)
                    remaining.remove(b)
                    done = True
                    break
                if done:
                    break
            if not done:
                failures.append((net, remaining[0]))
                remaining.pop(0)

    junctions = {}
    for net, segs in segments.items():
        ends = {}
        for p, q in segs:
            for e in (p, q):
                ends[key(*e)] = ends.get(key(*e), 0) + 1
        for (x, y), n in ends.items():
            on_mid = 0
            for p, q in segs:
                cs = cells_on(p, q)
                if (x, y) in cs[1:-1]:
                    on_mid += 1
            if n >= 3 or (n >= 1 and on_mid):
                junctions.setdefault(net, set()).add((x, y))
    return segments, failures, junctions


def wire_lines(segments, junctions, uid):
    lines = []
    for net, segs in segments.items():
        for (x1, y1), (x2, y2) in segs:
            lines.append(
                f'  (wire (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f})) '
                f'(stroke (width 0) (type default)) (uuid "{uid()}"))'
            )
    for net, pts in junctions.items():
        for (kx, ky) in pts:
            lines.append(
                f'  (junction (at {kx * GRID:.2f} {ky * GRID:.2f}) (diameter 0) '
                f'(color 0 0 0 0) (uuid "{uid()}"))'
            )
    return lines
