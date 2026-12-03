"""design.py'den KiCad 10 PCB uretir (pcbnew API).

130 x 100 mm, 4 katman:
  F.Cu  : bilesenler + GND dolgu + guc dolgulari (+VIN_SYS, SRN)
  In1.Cu: tam GND duzlemi
  In2.Cu: sinyal yonlendirme
  B.Cu  : sinyal + GND dolgu

Basit A* yonlendirici: 0,20 mm izgara, 0,30 mm iz, 0,60/0,30 mm via.
GND iz olarak yonlendirilmez; iki katmandaki GND dolgusu ve termal
vialar ile baglanir.  +VIN_SYS / SRN icin F.Cu uzerinde ek dolgu
(priority 1) vardir; bu bolgelerde kalan SMD GND pad'leri via ile
arka katman GND dolgusuna baglanir.
"""
import heapq
import math
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import (build_components, ZONE_NETS, PROJECT, PCB_PLACE,  # noqa: E402
                    BOARD_W, BOARD_H, SILK)

KICAD_SHARE = "C:/Program Files/KiCad/10.0/share/kicad/footprints"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, f"{PROJECT}.kicad_pcb")

TRACK_W = 0.15
CLEAR = 0.10
VIA_D, VIA_DRILL = 0.40, 0.20
PITCH = 0.125

# 4 katman: F.Cu / In1 GND duzlemi / In2 sinyal / B.Cu
ROUTE_LAYERS = [pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
NLAYERS = len(ROUTE_LAYERS)
# Via cevresinde iz merkezi icin gereken bosluk: via yaricapi + clearance + iz yaricapi
VIA_CELL_R = int(math.ceil((VIA_D / 2 + CLEAR + TRACK_W / 2) / PITCH - 1e-9))

# F.Cu guc dolgulari: (net, (x1,y1,x2,y2))
POWER_ZONES = [
    ("+VIN_SYS", (62, 2, 88, 23)),
    ("SRN", (84, 30, 126, 66)),
]


def mm(v):
    return pcbnew.FromMM(v)


def V(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


def add_silk(board):
    for x, y, txt in SILK:
        t = pcbnew.PCB_TEXT(board)
        t.SetText(txt)
        t.SetPosition(V(x, y))
        t.SetLayer(pcbnew.F_SilkS)
        t.SetTextSize(pcbnew.VECTOR2I(mm(1.1), mm(1.1)))
        t.SetTextThickness(mm(0.16))
        try:
            t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
        except Exception:
            pass
        board.Add(t)


def build_board():
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(4)
    comps = build_components()

    net_names = sorted({n for c in comps for n in c[4].values()} | ZONE_NETS)
    nets = {}
    for n in net_names:
        ni = pcbnew.NETINFO_ITEM(board, n)
        board.Add(ni)
        nets[n] = ni

    pts = [(0, 0), (BOARD_W, 0), (BOARD_W, BOARD_H), (0, BOARD_H)]
    for i in range(4):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        s.SetStart(V(*pts[i]))
        s.SetEnd(V(*pts[(i + 1) % 4]))
        board.Add(s)

    for ref, lib_id, value, fp_id, pinmap, dnp in comps:
        if fp_id == "-" or ref.startswith("PF"):
            continue
        lib, name = fp_id.split(":")
        fp = pcbnew.FootprintLoad(f"{KICAD_SHARE}/{lib}.pretty", name)
        if fp is None:
            raise SystemExit(f"Footprint bulunamadi: {fp_id}")
        pl = PCB_PLACE[ref]
        x, y = pl[0], pl[1]
        rot = pl[2] if len(pl) > 2 else 0
        fp.SetReference(ref)
        fp.SetValue(value)
        fp.SetPosition(V(x, y))
        if rot:
            fp.SetOrientationDegrees(rot)
        for pad in fp.Pads():
            num = pad.GetNumber()
            if num in pinmap:
                pad.SetNet(nets[pinmap[num]])
        board.Add(fp)

    add_silk(board)
    return board, nets


def add_zone(board, net, layer, rect, priority=0):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(net)
    z.SetAssignedPriority(priority)
    try:
        z.SetLocalClearance(mm(0.20))
    except Exception:
        pass
    try:
        z.SetMinThickness(mm(0.20))
    except Exception:
        pass
    try:
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    except Exception:
        pass
    try:
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    except Exception:
        pass
    ol = z.Outline()
    ol.NewOutline()
    for x, y in [(rect[0], rect[1]), (rect[2], rect[1]),
                 (rect[2], rect[3]), (rect[0], rect[3])]:
        ol.Append(mm(x), mm(y))
    z.SetIsFilled(True)
    board.Add(z)
    return z


class Router:
    def __init__(self, board):
        self.board = board
        self.W = int(BOARD_W / PITCH) + 1
        self.H = int(BOARD_H / PITCH) + 1
        self.owner = [[[-1] * self.W for _ in range(self.H)] for _ in range(NLAYERS)]
        self.net_ids = {}

    def nid(self, name):
        if name is None:
            return -2
        if name not in self.net_ids:
            self.net_ids[name] = len(self.net_ids)
        return self.net_ids[name]

    def cell(self, x_mm, y_mm):
        return int(round(x_mm / PITCH)), int(round(y_mm / PITCH))

    def paint(self, layer, cx, cy, r, owner):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy > r * r + r:
                    continue
                x, y = cx + dx, cy + dy
                if 0 <= x < self.W and 0 <= y < self.H:
                    cur = self.owner[layer][y][x]
                    if cur == -1 or owner == -2:
                        self.owner[layer][y][x] = owner
                    elif cur != owner and cur != -2:
                        self.owner[layer][y][x] = -2

    def paint_rect(self, layer, cx, cy, rx, ry, owner, skip_owned=False):
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if 0 <= x < self.W and 0 <= y < self.H:
                    cur = self.owner[layer][y][x]
                    if skip_owned and cur >= 0:
                        continue
                    if cur == -1 or owner == -2:
                        self.owner[layer][y][x] = owner
                    elif cur != owner and cur != -2:
                        self.owner[layer][y][x] = -2

    def paint_board(self):
        edge = int(1.0 / PITCH)
        for layer in range(NLAYERS):
            for y in range(self.H):
                for x in range(self.W):
                    if x < edge or y < edge or x > self.W - 1 - edge or y > self.H - 1 - edge:
                        self.owner[layer][y][x] = -2
        centers = []
        for fp in self.board.Footprints():
            for pad in fp.Pads():
                net = pad.GetNet()
                name = net.GetNetname() if net and net.GetNetCode() > 0 else None
                nid = self.nid(name)
                hw = pad.GetSize().x / 2 / 1e6
                hh = pad.GetSize().y / 2 / 1e6
                px, py = pad.GetPosition().x / 1e6, pad.GetPosition().y / 1e6
                rx = max(1, int((hw + CLEAR + TRACK_W / 2) / PITCH))
                ry = max(1, int((hh + CLEAR + TRACK_W / 2) / PITCH))
                cx, cy = self.cell(px, py)
                if not (0 <= cx < self.W and 0 <= cy < self.H):
                    print("GRID DISI:", fp.GetReference(), pad.GetNumber(), px, py, cx, cy)
                    continue
                for layer in range(NLAYERS):
                    self.paint_rect(layer, cx, cy, rx, ry, nid)
                centers.append((cx, cy, nid))

        for cx, cy, nid in centers:
            for layer in range(NLAYERS):
                self.owner[layer][cy][cx] = nid

    def via_ok(self, nid, x, y):
        r = VIA_CELL_R
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy > r * r:
                    continue
                xx, yy = x + dx, y + dy
                if not (0 <= xx < self.W and 0 <= yy < self.H):
                    return False
                for layer in range(NLAYERS):
                    if self.owner[layer][yy][xx] not in (-1, nid):
                        return False
        return True

    def route_path(self, net, sources, targets):
        nid = self.nid(net)
        tset = set(targets)
        if not tset:
            return None

        def h(s):
            _, x, y = s
            return min(abs(x - tx) + abs(y - ty) for (_, tx, ty) in tset)

        openq = []
        best = {}
        came = {}
        for s in sources:
            best[s] = 0
            heapq.heappush(openq, (h(s), 0, s))
        found = None
        while openq:
            f, g, s = heapq.heappop(openq)
            if g != best.get(s):
                continue
            if s in tset:
                found = s
                break
            l, x, y = s
            nbrs = []
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.W and 0 <= ny < self.H:
                    o = self.owner[l][ny][nx]
                    if o == -1 or o == nid:
                        nbrs.append(((l, nx, ny), 1.0))
            ol = 1 - l
            if self.via_ok(nid, x, y):
                nbrs.append(((ol, x, y), 6.0))
            for ns, c in nbrs:
                ng = g + c
                if ng < best.get(ns, 1e18):
                    best[ns] = ng
                    came[ns] = s
                    heapq.heappush(openq, (ng + h(ns), ng, ns))
        if found is None:
            return None
        path = [found]
        while path[-1] in came:
            path.append(came[path[-1]])
        path.reverse()
        return path

    def commit(self, net, path, pad_a_mm, pad_b_mm):
        nid = self.nid(net)
        netinfo = self.board.FindNet(net)
        pts = []
        for (l, x, y) in path:
            pts.append((l, x * PITCH, y * PITCH))
        if pad_a_mm:
            pts[0] = (pts[0][0], pad_a_mm[0], pad_a_mm[1])
        if pad_b_mm:
            pts[-1] = (pts[-1][0], pad_b_mm[0], pad_b_mm[1])

        run = [pts[0]]
        for p in pts[1:]:
            if p[0] != run[-1][0]:
                self._emit_run(netinfo, run)
                self._add_via(netinfo, (run[-1][0], run[-1][1], run[-1][2]))
                run = [p]
            else:
                run.append(p)
        self._emit_run(netinfo, run)

        for (l, x_mm, y_mm) in pts:
            cx, cy = self.cell(x_mm, y_mm)
            self.paint(l, cx, cy, int(math.ceil((TRACK_W / 2 + CLEAR) / PITCH)), nid)
        for i in range(1, len(pts)):
            if pts[i][0] != pts[i - 1][0]:
                cx, cy = self.cell(pts[i - 1][1], pts[i - 1][2])
                for layer in range(NLAYERS):
                    self.paint(layer, cx, cy, VIA_CELL_R, nid)
        return [(l, *self.cell(x, y)) for (l, x, y) in pts]

    def _emit_run(self, netinfo, run):
        if len(run) < 2:
            return
        keep = [run[0]]
        for i in range(1, len(run) - 1):
            a, b, c = keep[-1], run[i], run[i + 1]
            if (abs(b[1] - a[1]) < 1e-9 and abs(c[1] - b[1]) < 1e-9) or \
               (abs(b[2] - a[2]) < 1e-9 and abs(c[2] - b[2]) < 1e-9):
                continue
            keep.append(b)
        keep.append(run[-1])
        for a, b in zip(keep, keep[1:]):
            self._add_track(netinfo, a, b)

    def _add_track(self, netinfo, a, b):
        if abs(a[1] - b[1]) < 1e-9 and abs(a[2] - b[2]) < 1e-9:
            return
        t = pcbnew.PCB_TRACK(self.board)
        t.SetStart(V(a[1], a[2]))
        t.SetEnd(V(b[1], b[2]))
        t.SetWidth(mm(TRACK_W))
        t.SetLayer(ROUTE_LAYERS[a[0]])
        t.SetNet(netinfo)
        self.board.Add(t)

    def _add_via(self, netinfo, p):
        v = pcbnew.PCB_VIA(self.board)
        v.SetPosition(V(p[1], p[2]))
        v.SetWidth(mm(VIA_D))
        v.SetDrill(mm(VIA_DRILL))
        v.SetNet(netinfo)
        self.board.Add(v)


def add_fanout(board, rt):
    """QFN-24 IC'nin her pininden disa dogru 1.3 mm kacis izi cikarir.

    Boylece 0,5 mm arali pinler arasinda A* yonlendiricisi sikismaz.
    Donus: {(ref, pin): (x_mm, y_mm)} - izin bittigi nokta.
    """
    ends = {}
    landings = []
    for fp in board.Footprints():
        if fp.GetReference() != "U1":
            continue
        c = fp.GetPosition()
        cx, cy = c.x / 1e6, c.y / 1e6
        for pad in fp.Pads():
            num = pad.GetNumber()
            if num in ("", "25"):
                continue
            px, py = pad.GetPosition().x / 1e6, pad.GetPosition().y / 1e6
            dx, dy = px - cx, py - cy
            if abs(dx) > abs(dy):
                ux, uy = (1 if dx > 0 else -1), 0
            else:
                ux, uy = 0, (1 if dy > 0 else -1)
            # kademeli uzunluk: komsu vias 0,86 mm aralikla sigar
            ln = 1.30 if (int(num) % 2) else 1.95
            ex, ey = px + ux * ln, py + uy * ln
            # Via merkezini ızgaraya oturt: DRC'de iz-via mesafesi
            # hücre merkezi ile gerçek via arasındaki yuvarlama hatasından
            # dolayı 0,1 mm'nin altına düşmesin.
            def snap_out(v, direction):
                q = v / PITCH
                q = math.floor(q) if direction < 0 else math.ceil(q)
                return q * PITCH
            if ux:
                ex = snap_out(ex, ux)
                ey = round(ey / PITCH) * PITCH
            else:
                ey = snap_out(ey, uy)
                ex = round(ex / PITCH) * PITCH
            net = pad.GetNet()
            if not net or net.GetNetCode() == 0:
                continue
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(V(px, py))
            t.SetEnd(V(ex, ey))
            t.SetWidth(mm(0.15))
            t.SetLayer(pcbnew.F_Cu)
            t.SetNet(net)
            board.Add(t)
            nid = rt.nid(net.GetNetname())
            for i in range(0, int(ln / PITCH) + 1):
                gx, gy = rt.cell(px + ux * PITCH * i, py + uy * PITCH * i)
                for layer in range(NLAYERS):
                    rt.owner[layer][gy][gx] = nid
            # kacis viasi: pini ic katmanlara tasir
            board.Add(_mk_via(board, net, ex, ey))
            gx, gy = rt.cell(ex, ey)
            r = VIA_CELL_R
            landings.append((gx, gy, nid, r))
            ends[(fp.GetReference(), num)] = (ex, ey)

    # Kacis viaslarinin etrafindaki halkayi SON olarak geri boya. Aksi halde
    # komsu pinlerin kacis izleri bu halkayi "-2" yapip via'yi kilitsiz birakiyor.
    # Cakisan farkli netler varsa hucreyi yasak tut (fiziksel kisa riski).
    via_cells = {}
    for gx, gy, nid, r in landings:
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy > r * r:
                    continue
                key = (gx + dx, gy + dy)
                via_cells.setdefault(key, set()).add(nid)
    for (x, y), owners in via_cells.items():
        if not (0 <= x < rt.W and 0 <= y < rt.H):
            continue
        owner = next(iter(owners)) if len(owners) == 1 else -2
        for ly in range(NLAYERS):
            rt.owner[ly][y][x] = owner
    return ends


def _debug_map(rt, net, cell, r=10):
    names = {v: k for k, v in rt.net_ids.items()}
    cx, cy = cell[1], cell[2]
    print(f"--- {net} hedef ({cell[0]},{cx},{cy}) komsu harita ---")
    for y in range(cy - r, cy + r + 1):
        row = ""
        for x in range(cx - r, cx + r + 1):
            o = rt.owner[cell[0]][y][x] if 0 <= y < rt.H and 0 <= x < rt.W else -2
            if o == -1:
                row += "."
            elif o == -2:
                row += "#"
            elif o == rt.nid(net):
                row += "*"
            else:
                row += names.get(o, "?")[0]
        print(f"{y:4d} {row}")


def pad_layers(pad):
    if pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
        return list(range(NLAYERS))
    layers = [i for i, L in enumerate(ROUTE_LAYERS) if pad.IsOnLayer(L)]
    return layers or [0]


def route_all(board):
    rt = Router(board)
    rt.paint_board()
    fan = add_fanout(board, rt)

    by_net = {}
    for fp in board.Footprints():
        for pad in fp.Pads():
            net = pad.GetNet()
            if not net or net.GetNetCode() == 0:
                continue
            name = net.GetNetname()
            if name in ZONE_NETS:
                continue
            by_net.setdefault(name, []).append(pad)

    POWER = {"+VIN", "+VIN_AD", "ACN_SENSE", "DIODE_OR", "+VIN_SYS", "SW",
             "SRP", "SRN", "VBAT_F", "VBAT_MON", "+5V", "VCC_IC", "REGN",
             "VREF33", "BTST"}

    def span(pads):
        xs = [p.GetPosition().x / 1e6 for p in pads]
        ys = [p.GetPosition().y / 1e6 for p in pads]
        return (max(xs) - min(xs)) + (max(ys) - min(ys))

    u1_nets = {p.GetNet().GetNetname() for fp in board.Footprints()
               if fp.GetReference() == "U1"
               for p in fp.Pads() if p.GetNet() and p.GetNet().GetNetCode() > 0}
    HUB = {"SW", "VREF33", "SRN"}
    order = lambda kv: (0 if kv[0] in HUB else (1 if kv[0] in u1_nets else 2),
                        span(kv[1]), kv[0])

    ok, fail = [], []
    for net, pads in sorted(by_net.items(), key=order):
        if len(pads) < 2:
            continue
        def start_of(pad):
            return fan.get((pad.GetParentFootprint().GetReference(), pad.GetNumber()),
                           (pad.GetPosition().x / 1e6, pad.GetPosition().y / 1e6))

        def layers_of(pad):
            key = (pad.GetParentFootprint().GetReference(), pad.GetNumber())
            if key in fan:
                # kacis viasi pinin tum katmanlarina baglar
                return list(range(NLAYERS))
            return pad_layers(pad)

        first = pads[0]
        p0 = start_of(first)
        cx, cy = rt.cell(*p0)
        tree = [(layer, cx, cy) for layer in layers_of(first)]
        exact = {s: p0 for s in tree}
        for pad in pads[1:]:
            px, py = start_of(pad)
            tx, ty = rt.cell(px, py)
            targets = [(layer, tx, ty) for layer in layers_of(pad)]
            for s in targets:
                exact[s] = (px, py)
            path = rt.route_path(net, tree, targets)
            if path is None:
                fail.append((net, pad.GetParentFootprint().GetReference(), pad.GetNumber()))
                if len(fail) <= 6:
                    _debug_map(rt, net, targets[0])
                continue
            src = path[0]
            src_mm = exact.get(src, (src[1] * PITCH, src[2] * PITCH))
            cells = rt.commit(net, path, src_mm, (px, py))
            for c in cells:
                if c not in tree:
                    tree.append(c)
                exact.setdefault(c, (c[1] * PITCH, c[2] * PITCH))
            for s in targets:
                if s not in tree:
                    tree.append(s)
            ok.append((net, pad.GetParentFootprint().GetReference(), pad.GetNumber()))
    return ok, fail


def _mk_via(board, net, x, y, diameter=VIA_D, drill=VIA_DRILL):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(V(x, y))
    v.SetWidth(mm(diameter))
    v.SetDrill(mm(drill))
    v.SetNet(net)
    return v


def add_via_at(board, net, x, y, diameter=VIA_D, drill=VIA_DRILL):
    # Ayni noktada zaten bir via varsa ikinci delik acma (holes_co_located).
    px, py = mm(x), mm(y)
    for t in board.GetTracks():
        if t.Type() != pcbnew.PCB_VIA_T:
            continue
        p = t.GetPosition()
        if abs(p.x - px) < 1000 and abs(p.y - py) < 1000:
            return False
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(V(x, y))
    v.SetWidth(mm(diameter))
    v.SetDrill(mm(drill))
    v.SetNet(net)
    board.Add(v)
    return True


def add_gnd_vias(board, nets):
    """SMD GND pad'lerini arka katman GND duzlemine via ile baglar.

    Sadece guc dolgusu bolgeleriyle sinirli degil: F.Cu GND dolgusu
    baska netlerle cevrilince ada halinde kalabilen her SMD GND pad'i
    icin bir via eklenir. Boylece DRC'de 'unconnected' kalmaz.
    """
    gnd = nets["GND"]
    cache = {}
    for fp in board.Footprints():
        for pad in fp.Pads():
            if pad.GetNet() is None or pad.GetNet().GetNetname() != "GND":
                continue
            if not pad.IsOnLayer(pcbnew.F_Cu) or pad.IsOnLayer(pcbnew.B_Cu):
                continue  # THT zaten iki katmana bagli
            px, py = pad.GetPosition().x / 1e6, pad.GetPosition().y / 1e6
            # Ayni noktaya ikinci via eklemeyi engelle
            key = (round(px, 3), round(py, 3))
            if key in cache:
                continue
            add_via_at(board, gnd, px, py)
            cache[key] = (fp.GetReference(), pad.GetNumber())
    return cache


def add_thermal_vias(board, nets, u1=("U1", 64, 44)):
    gnd = nets["GND"]
    ref, cx, cy = u1
    n = 0
    for dx in (-0.9, 0.0, 0.9):
        for dy in (-0.9, 0.0, 0.9):
            add_via_at(board, gnd, cx + dx, cy + dy)
            n += 1
    return n


def main():
    board, nets = build_board()

    # GND dolgulari (her iki katman) + guc dolgulari
    add_zone(board, nets["GND"], pcbnew.F_Cu,
             (1, 1, BOARD_W - 1, BOARD_H - 1), priority=0)
    add_zone(board, nets["GND"], pcbnew.B_Cu,
             (1, 1, BOARD_W - 1, BOARD_H - 1), priority=0)
    add_zone(board, nets["GND"], pcbnew.In1_Cu,
             (1, 1, BOARD_W - 1, BOARD_H - 1), priority=0)
    for name, rect in POWER_ZONES:
        add_zone(board, nets[name], pcbnew.F_Cu, rect, priority=1)

    ok, fail = route_all(board)
    print("baglanan:", len(ok), "basarisiz:", len(fail))
    for f in fail:
        print("  FAIL", f)

    n = len(add_gnd_vias(board, nets))
    n += add_thermal_vias(board, nets)
    print("ek via:", n)

    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    board.Save(OUT)
    print("yazildi:", OUT)


if __name__ == "__main__":
    main()
