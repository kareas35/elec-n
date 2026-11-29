"""KiCad CLI DRC'si bu ortamda takıldığı için kritik kural sınıflarını pcbnew ile denetler.

Kontrol edilenler:
  1) delik çapı >= 0.3 mm (drill_out_of_range)
  2) iz/via antenna keepout alanının içinde değil (items_not_allowed)
  3) her iz ucu bir pede, viaya veya aynı net/katmandaki başka bir iz ucuna değiyor (track_dangling)
  4) net listesi ve iz sayısı
"""
import os
import sys

import pcbnew as pcb

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "esp32_role_servo_lcd.kicad_pcb")
MIN_DRILL = 0.3  # mm
TOL = 0.02       # mm


def xy(v):
    return (v.x / 1e6, v.y / 1e6)


def near(a, b, tol=TOL):
    return abs(a[0] - b[0]) <= tol and abs(a[1] - b[1]) <= tol


def main():
    b = pcb.LoadBoard(PCB)
    tracks = list(b.GetTracks())
    vias = [t for t in tracks if t.Type() == pcb.PCB_VIA_T]
    segs = [t for t in tracks if t.Type() != pcb.PCB_VIA_T]

    # 1) delikler
    bad_drill = []
    for fp in b.Footprints():
        for pad in fp.Pads():
            d = pad.GetDrillSize()
            if d.x and pcb.ToMM(d.x) < MIN_DRILL:
                bad_drill.append((fp.GetReference(), pad.GetNumber(), round(pcb.ToMM(d.x), 3)))
    for v in vias:
        d = pcb.ToMM(v.GetDrill())
        if d < MIN_DRILL:
            bad_drill.append(("VIA", v.GetNetname(), round(d, 3)))

    # 2) footprint rule area (antenna keepout)
    areas = []
    for fp in b.Footprints():
        for z in fp.Zones():
            if z.GetIsRuleArea():
                bb = z.GetBoundingBox()
                areas.append((pcb.ToMM(bb.GetX()), pcb.ToMM(bb.GetY()),
                              pcb.ToMM(bb.GetRight()), pcb.ToMM(bb.GetBottom())))
    keepout_hits = []
    for t in tracks:
        pts = [xy(v.GetPosition())] if t.Type() == pcb.PCB_VIA_T else [xy(t.GetStart()), xy(t.GetEnd())]
        for x0, y0, x1, y1 in areas:
            if any(x0 <= px <= x1 and y0 <= py <= y1 for px, py in pts):
                keepout_hits.append(t.GetNetname())

    # 3) sarkık iz uçları
    pad_ends = []
    for fp in b.Footprints():
        for pad in fp.Pads():
            pos = xy(pad.GetPosition())
            culs = [l for l in (pcb.F_Cu, pcb.B_Cu) if pad.IsOnLayer(l)]
            pad_ends.append((pad.GetNetCode(), culs, pos))
    endpoints = {}
    for t in segs:
        endpoints.setdefault((t.GetNetCode(), t.GetLayer()), []).extend([xy(t.GetStart()), xy(t.GetEnd())])
    for v in vias:
        p = xy(v.GetPosition())
        for l in (pcb.F_Cu, pcb.B_Cu):
            endpoints.setdefault((v.GetNetCode(), l), []).append(p)

    dangling = []
    for t in segs:
        net, layer = t.GetNetCode(), t.GetLayer()
        for p in (xy(t.GetStart()), xy(t.GetEnd())):
            on_pad = any(n == net and layer in culs and near(p, q) for n, culs, q in pad_ends)
            on_track = any(near(p, q) for q in endpoints.get((net, layer), []))
            if not on_pad and not on_track:
                dangling.append((t.GetNetname(), tuple(round(v, 3) for v in p)))

    print("pads:", sum(len(f.Pads()) for f in b.Footprints()),
          "tracks:", len(segs), "vias:", len(vias), "rule areas:", len(areas))
    print("drill_out_of_range:", len(bad_drill), bad_drill[:5])
    print("items_not_allowed:", len(keepout_hits), keepout_hits[:5])
    print("track_dangling:", len(dangling), dangling[:8])
    return 0 if not (bad_drill or keepout_hits or dangling) else 1


if __name__ == "__main__":
    sys.exit(main())
