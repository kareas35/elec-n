# -*- coding: utf-8 -*-
"""Havya kontrol kartı: (1) PCB üst görünüşü, (2) sistem bağlantı resmi.

Çıktı:
  pcb/pcb_ust.png      150 × 100 mm kart, yerleşim + net etiketleri
  pcb/baglanti.png     kart ↔ modül kablo bağlantıları (tam resim)

Etiket çakışmalarını denetlemek için:  python pcb_yerlesim.py --check
"""
from __future__ import annotations

import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Polygon

HERE = os.path.dirname(os.path.abspath(__file__))

BOARD = "#0d4a33"
BOARD_EDGE = "#062b1d"
SILK = "#f1f5f9"
PAD = "#e7c65a"
COPPER = "#2f8f5b"
BG = "#f8fafc"
INK = "#0f172a"
MUT = "#64748b"
C_MAINS = "#b91c1c"
C_TRIAC = "#c2410c"
C_PE = "#15803d"
C_5V = "#1d4ed8"
C_GND = "#0f766e"
C_SIG = "#7c3aed"

NET_COLOR = {
    "L": C_MAINS, "N": C_MAINS, "L_F": C_MAINS, "PE": C_PE,
    "J2_L": C_TRIAC, "GATE": C_TRIAC, "SN": C_TRIAC,
    "OA": C_SIG, "OB": C_SIG,
    "+5V": C_5V, "GND": C_GND, "+5V_IN": C_5V,
}

TEXTS = []


def net_color(net: str) -> str:
    return NET_COLOR.get(net, MUT)


def txt(ax, x, y, s, size=6, color=SILK, ha="center", va="center",
        weight="normal", rot=0, z=7):
    t = ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va,
                fontweight=weight, rotation=rot, zorder=z, family="DejaVu Sans")
    TEXTS.append(t)
    return t


def rrect(ax, x, y, w, h, fc, ec, lw=1.0, r=1.6, z=2, alpha=1.0, ls="-"):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                       fc=fc, ec=ec, lw=lw, zorder=z, alpha=alpha, linestyle=ls)
    ax.add_patch(p)
    return p


def pad(ax, x, y, r=0.85):
    ax.add_patch(Circle((x, y), r, fc=PAD, ec="#6b5a1e", lw=0.5, zorder=6))
    ax.add_patch(Circle((x, y), r * 0.38, fc=BOARD, ec="none", zorder=6))


def flag(ax, x, y, net, side, fs=5.0, stub=3.4):
    c = net_color(net)
    d = {"l": (-1, 0), "r": (1, 0), "u": (0, 1), "d": (0, -1)}[side]
    x2, y2 = x + d[0] * stub, y + d[1] * stub
    ax.plot([x, x2], [y, y2], color=c, lw=1.0, zorder=5, solid_capstyle="round")
    w = max(3.2, 1.35 * len(net) + 2.0)
    h = 2.9
    if d[0] > 0:
        bx, by = x2 + 0.2, y2 - h / 2
    elif d[0] < 0:
        bx, by = x2 - w - 0.2, y2 - h / 2
    elif d[1] > 0:
        bx, by = x2 - w / 2, y2 + 0.2
    else:
        bx, by = x2 - w / 2, y2 - h - 0.2
    rrect(ax, bx, by, w, h, BOARD, c, lw=0.8, r=1.0, z=6)
    txt(ax, bx + w / 2, by + h / 2, net, fs, c, z=7)


def comp(ax, x, y, w, h, ref, val, pads, ref_pos="top", fs_ref=5.2, fs_val=4.6,
         inside_val=None):
    rrect(ax, x, y, w, h, BOARD, SILK, lw=0.9, r=0.9, z=3, alpha=0.55)
    ax.add_patch(Rectangle((x, y), w, h, fc="none", ec=SILK, lw=0.7,
                           ls=(0, (2.2, 1.6)), zorder=3))
    if ref_pos == "top":
        txt(ax, x + w / 2, y + h + 2.2, ref, fs_ref, SILK, weight="bold")
        txt(ax, x + w / 2, y + h + 5.6, val, fs_val, "#cbd5e1")
    elif ref_pos == "bottom":
        txt(ax, x + w / 2, y - 2.2, ref, fs_ref, SILK, weight="bold")
        txt(ax, x + w / 2, y - 5.6, val, fs_val, "#cbd5e1")
    elif ref_pos == "inside":
        txt(ax, x + w / 2, y + h / 2 + 1.3, ref, fs_ref, SILK, weight="bold")
        txt(ax, x + w / 2, y + h / 2 - 2.1, inside_val or val, fs_val, "#cbd5e1")
    for (px, py, net, side) in pads:
        pad(ax, px, py)
        if net and side:
            flag(ax, px, py, net, side)


def plabel(ax, x, y, s, size=4.3, color="#e2e8f0"):
    return txt(ax, x, y, s, size, color, weight="bold")


# ======================================================================
# 1) PCB üst görünüm
# ======================================================================
def pcb_ust():
    TEXTS.clear()
    fig, ax = plt.subplots(figsize=(10.8, 8.0), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(-10, 162)
    ax.set_ylim(-20, 114)
    ax.set_aspect("equal")
    ax.axis("off")

    rrect(ax, 0, 0, 150, 100, BOARD, BOARD_EDGE, lw=1.6, r=3, z=1)
    for i in range(6, 146, 7):
        ax.plot([i, i], [3, 97], color=COPPER, lw=0.25, alpha=0.15, zorder=1)

    for (hx, hy) in ((6, 6), (144, 6), (6, 94), (144, 94)):
        ax.add_patch(Circle((hx, hy), 3.1, fc="#d6d3c4", ec="#8a8675", lw=0.8, zorder=4))
        ax.add_patch(Circle((hx, hy), 1.6, fc=BG, ec="#8a8675", lw=0.6, zorder=4))

    # yüksek gerilim bölgesi
    rrect(ax, 1.5, 4, 69, 94, "none", C_MAINS, lw=0.9, r=2, z=2, ls=(0, (4, 2)))
    txt(ax, 3, 12, "220 V BÖLGESİ", 4.6, "#fca5a5", ha="left", weight="bold")

    # izolasyon yuvası (5 V geçişi için aralık)
    for (y0, y1) in ((22, 38), (46, 82)):
        rrect(ax, 70.6, y0, 2.0, y1 - y0, "#cbd5e1", "#94a3b8", lw=0.6, r=1.0, z=4)
    txt(ax, 72.0, 42, "5 V", 3.8, MUT, ha="left")
    txt(ax, 73.4, 19.5, "izolasyon yuvası", 3.8, MUT, ha="left", rot=90)

    # ---------------- şebeke girişi + koruma
    comp(ax, 5, 80, 16, 11, "J1", "220 V AC 3P", [
        (9, 80, "L", "d"), (13, 80, "N", "d"), (17, 80, "PE", "d")])
    comp(ax, 27, 90, 21, 6, "F1", "250 mA T", [
        (30, 93, "L", "l"), (45, 93, "L_F", "r")], ref_pos="bottom")
    comp(ax, 7, 70, 8, 10, "MOV1", "275 V", [
        (11, 80, "L", "u"), (11, 70, "N", "d")], ref_pos="inside",
        inside_val="275V", fs_val=4.0)
    comp(ax, 21, 70, 8, 10, "C1", "100n X2", [
        (25, 80, "L", "u"), (25, 70, "N", "d")], ref_pos="inside",
        inside_val="100nX2", fs_val=3.8)

    # ---------------- 5 V besleme
    comp(ax, 10, 42, 36, 18, "PS1", "HLK-PM01", [
        (18, 60, "L", "u"), (26, 60, "N", "u"),
        (36, 42, "+5V_IN", "d"), (42, 42, "GND", "d")], ref_pos="inside",
        inside_val="5 V / 0,6 A", fs_val=4.4)

    # ---------------- triac + opto
    comp(ax, 50, 36, 12, 16, "Q1", "BTA16-600B", [
        (53.5, 36, "L_F", "l"), (56, 36, "GATE", "d"), (59.5, 36, "J2_L", "r")])
    comp(ax, 50, 66, 10, 9, "U2", "MOC3063", [
        (50, 72, "OA", "l"), (50, 68, "GND", "l"),
        (60, 72, "OB", "r"), (60, 68, "L_F", "r")])

    # ---------------- geçit / snubber dirençleri
    comp(ax, 10, 34, 8, 4, "R2", "", [(14, 36, None, None), (18, 36, None, None)],
         ref_pos=None)
    comp(ax, 22, 34, 8, 4, "R4", "", [(26, 36, None, None), (30, 36, None, None)],
         ref_pos=None)
    comp(ax, 10, 26, 8, 4, "R3", "", [(14, 28, None, None), (18, 28, None, None)],
         ref_pos=None)
    comp(ax, 22, 26, 8, 4, "C4", "", [(26, 28, None, None), (30, 28, None, None)],
         ref_pos=None)
    comp(ax, 34, 34, 8, 4, "R1", "", [(38, 36, None, None), (42, 36, None, None)],
         ref_pos=None)
    plabel(ax, 14, 40.4, "R2 360R")
    plabel(ax, 26, 40.4, "R4 1k")
    plabel(ax, 14, 24, "R3 100R")
    plabel(ax, 26, 24, "C4 100n")
    plabel(ax, 38, 40.4, "R1 330R")

    # ---------------- havya çıkışı
    comp(ax, 58, 86, 18, 11, "J2", "", [
        (62, 86, "J2_L", "l"), (67, 86, "N", "d"), (72, 86, "PE", "r")],
        ref_pos=None)
    txt(ax, 67, 77.6, "J2", 5.2, SILK, weight="bold")
    txt(ax, 67, 74.2, "HAVYA 3P", 4.6, "#cbd5e1")
    ax.add_patch(Circle((82, 92), 1.7, fc=PAD, ec="#6b5a1e", lw=0.6, zorder=6))
    txt(ax, 82, 95.2, "PE", 4.4, C_PE, weight="bold")

    # ---------------- alçak gerilim
    comp(ax, 78, 26, 44, 12, "J6", "", [
        (80 + 3 * i, 26, None, None) for i in range(14)], ref_pos=None)
    txt(ax, 100, 35.0, "1 +5V   2 GND   3 D2   4 D3   5 D4   6 D5   7 D6", 3.2,
        "#cbd5e1")
    txt(ax, 100, 31.6, "8 D7   9 D10   10 D12   11 D13   12 A4   13 A5   14 -", 3.2,
        "#cbd5e1")
    for i in range(14):
        txt(ax, 80 + 3 * i, 28.2, str(i + 1), 3.2, "#94a3b8")
    txt(ax, 100, 23.0, "J6 · UNO 2×7 · 14 telli şerit", 4.0, "#cbd5e1")

    comp(ax, 88, 50, 7, 4, "D1", "1N5819", [
        (90, 52, "+5V_IN", "l"), (94, 52, "+5V", "r")], ref_pos="top",
        fs_val=3.8)
    comp(ax, 98, 50, 4, 6, "C2", "", [
        (100, 56, "+5V", "u"), (100, 50, "GND", "d")], ref_pos=None)
    txt(ax, 100, 62.4, "C2", 4.4, SILK, weight="bold")
    txt(ax, 100, 65.4, "470u", 4.0, "#cbd5e1")
    comp(ax, 108, 50, 4, 6, "C3", "", [
        (110, 56, "+5V", "u"), (110, 50, "GND", "d")], ref_pos=None)
    txt(ax, 110, 62.4, "C3", 4.4, SILK, weight="bold")
    txt(ax, 110, 65.4, "100n", 4.0, "#cbd5e1")

    comp(ax, 114, 42, 9, 9, "BZ1", "buzzer", [
        (116, 42, "D6", "l"), (121, 42, "GND", "r")], ref_pos="top", fs_val=3.8)
    comp(ax, 126, 50, 8, 4, "R5", "1k", [
        (128, 52, "D7", None), (132, 52, None, None)], ref_pos="top", fs_val=3.8)
    ax.add_patch(Polygon([[136, 45.4], [136, 50.6], [141, 48]], closed=True,
                         fc="#fbbf24", ec="#78350f", lw=0.6, zorder=6))
    ax.plot([141, 141], [45.4, 50.6], color="#78350f", lw=1.0, zorder=6)
    txt(ax, 138.5, 42.4, "LED1", 3.8, "#e2e8f0")

    # alt kenar konnektörleri
    comp(ax, 78, 9, 18, 6, "J3", "ENCODER", [
        (81, 15, "+5V", "u"), (84, 15, "GND", "u"), (87, 15, "D2", "u"),
        (90, 15, "D3", "u"), (93, 15, "D4", "u")], ref_pos="bottom")
    comp(ax, 100, 9, 14, 6, "J4", "OLED", [
        (102, 15, "GND", "u"), (105, 15, "+5V", "u"),
        (108, 15, "A4", "u"), (111, 15, "A5", "u")], ref_pos="bottom")
    comp(ax, 118, 9, 18, 6, "J5", "MAX6675", [
        (121, 15, "+5V", "u"), (124, 15, "GND", "u"), (127, 15, "D10", "u"),
        (130, 15, "D12", "u"), (133, 15, "D13", "u")], ref_pos="bottom")

    # boş alan: Uno ayrı monte edilir
    txt(ax, 110, 78, "UNO AYRI MONTE EDİLİR", 4.6, "#94a3b8", weight="bold")
    txt(ax, 110, 74.4, "J6'dan 14 telli şerit · D0/D1 boş", 4.0, MUT)

    # başlık
    txt(ax, 0, 106, "220 V / 30 W HAVYA KONTROL KARTI — ÜST GÖRÜNÜŞ", 10.0, INK,
        ha="left", weight="bold")
    txt(ax, 0, 101.4, "150 × 100 mm · 2 katman · 35 µm · REV A · "
                      "montaj yerleşimi (netler için şema + bağlantı resmi)", 5.4, MUT,
        ha="left")

    # lejant
    ly = -8
    items = [("220 V AC", C_MAINS), ("TRIAC", C_TRIAC), ("PE", C_PE),
             ("+5 V", C_5V), ("GND", C_GND), ("sinyal", C_SIG)]
    lx = 0
    for name, col in items:
        ax.plot([lx, lx + 6], [ly, ly], color=col, lw=2.2, solid_capstyle="round")
        txt(ax, lx + 7.2, ly, name, 5.2, INK, ha="left")
        lx += 7.2 + len(name) * 2.3 + 8
    txt(ax, 0, -14.5, "R1 → MOC LED · R2 → gate · R4 gate-MT1 · R3+C4 snubber. "
                      "D0/D1 boş bırakılır.", 4.8, MUT, ha="left")

    fig.tight_layout(pad=0.6)
    out = os.path.join(HERE, "pcb_ust.png")
    fig.savefig(out, facecolor=fig.get_facecolor())
    print("yazildi:", out)
    return fig, ax


# ======================================================================
# 2) Sistem bağlantı resmi
# ======================================================================
def baglanti():
    TEXTS.clear()
    fig, ax = plt.subplots(figsize=(11.4, 8.0), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(-8, 214)
    ax.set_ylim(-24, 118)
    ax.set_aspect("equal")
    ax.axis("off")

    def box(x, y, w, h, title, lines, accent=C_5V, fs=4.8):
        rrect(ax, x, y, w, h, "#ffffff", "#94a3b8", lw=1.0, r=2.0, z=3)
        ax.add_patch(Rectangle((x, y + h - 1.0), w, 1.0, fc=accent, ec="none",
                               zorder=4))
        txt(ax, x + w / 2, y + h - 3.4, title, 5.4, INK, weight="bold")
        yy = y + h - 7.0
        for ln in lines:
            txt(ax, x + 2.4, yy, ln, fs, "#334155", ha="left")
            yy -= 3.4

    def wire(pts, color, lw=1.6, label=None, dx=0, dy=0, fs=4.4):
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, lw=lw,
                zorder=5, solid_capstyle="round", solid_joinstyle="round")
        if label:
            mx, my = pts[len(pts) // 2]
            txt(ax, mx + dx, my + dy, label, fs, color, weight="bold")

    # kart
    rrect(ax, 54, 14, 56, 82, BOARD, BOARD_EDGE, lw=1.4, r=2.5, z=2)
    txt(ax, 82, 92.4, "HAVYA KONTROL KARTI", 5.2, SILK, weight="bold")

    blocks = [
        (58, 84, 20, 6, "J1  L / N / PE", C_MAINS),
        (86, 84, 20, 6, "J2  HAVYA", C_TRIAC),
        (58, 66, 20, 6, "J3  ENKODER", C_SIG),
        (58, 56, 20, 6, "J4  OLED", C_SIG),
        (58, 46, 20, 6, "J5  MAX6675", C_SIG),
        (86, 36, 20, 6, "J6  UNO 2×7", C_5V),
    ]
    for (x, y, w, h, t, c) in blocks:
        rrect(ax, x, y, w, h, "#0a3a27", c, lw=1.0, r=1.0, z=4)
        txt(ax, x + w / 2, y + h / 2, t, 4.4, "#e2e8f0")

    txt(ax, 82, 27, "F1 · MOV · X2 · HLK-PM01", 4.0, "#a7f3d0")
    txt(ax, 82, 22.5, "BTA16 + MOC3063 + snubber", 4.0, "#a7f3d0")
    txt(ax, 83, 62, "220 V", 7.0, "#fca5a5", weight="bold", rot=90)

    # şebeke
    box(8, 78, 34, 20, "ŞEBEKE FİŞİ", ["3 telli (L/N/PE)", "RCD + sigorta",
                                        "topraklı priz"], accent=C_MAINS)
    wire([(42, 90), (50, 90), (54, 87)], C_MAINS, 2.4, "L / N / PE", 0, 3.6)

    # havya
    box(112, 78, 32, 20, "HAVYA 30 W", ["220 V · 3 tel", "uç topraklı/izole",
                                        "3×0,75 kablo"], accent=C_TRIAC)
    wire([(106, 87), (112, 87)], C_TRIAC, 2.4)
    txt(ax, 109, 90.2, "L", 4.2, C_TRIAC, weight="bold")

    # Uno
    box(150, 28, 58, 50, "ARDUINO UNO R3", [
        "D2  enkoder CLK", "D3  enkoder DT", "D4  enkoder SW",
        "D5  MOC3063", "D6  buzzer", "D7  durum LED",
        "D10 · D12 · D13  MAX6675", "A4 · A5  OLED I2C",
        "5V  HLK çıkışı · GND ortak"], accent=C_5V, fs=4.6)
    wire([(106, 39), (128, 39), (128, 56), (150, 56)], C_5V, 3.0)
    txt(ax, 117, 43, "14 telli şerit", 4.4, C_5V, weight="bold")
    txt(ax, 117, 35, "5V · GND · D2..D7 · D10 · D12 · D13 · A4 · A5", 3.8, MUT)

    # enkoder
    box(8, 56, 34, 18, "DÖNER ENKODER", ["KY-040", "CLK · DT · SW", "+5V · GND"],
        accent=C_SIG)
    wire([(42, 65), (50, 65), (58, 68)], C_SIG, 1.4, "5 tel", 0, -3.2)

    # OLED
    box(8, 40, 34, 14, "OLED 0.96\"", ["SSD1306 I2C", "SDA · SCL · 5V · GND"],
        accent=C_SIG)
    wire([(42, 47), (50, 47), (58, 58)], C_SIG, 1.4, "4 tel", 0, 3.4)

    # MAX6675
    box(8, 18, 34, 18, "MAX6675 + K TİPİ", ["CS · SO · SCK",
                                            "VCC · GND", "uç izole + topraklı"],
        accent=C_SIG)
    wire([(42, 27), (50, 27), (58, 48)], C_SIG, 1.4, "5 tel", 0, -3.2)
    ax.plot([44, 52, 52, 44], [22, 22, 16, 16], color=C_TRIAC, lw=1.6, zorder=5)
    txt(ax, 54, 15.4, "prob", 3.8, C_TRIAC, ha="left")

    # HLK 5V
    wire([(70, 24), (74, 24), (74, 14), (120, 14), (120, 28)], C_5V, 2.0)
    txt(ax, 96, 10.4, "5 V besleme (kart üzerinde HLK-PM01)", 4.2, C_5V)

    # başlık
    txt(ax, -6, 114, "HAVYA KONTROL SİSTEMİ — TAM BAĞLANTI / MONTAJ ŞEMASI", 10.0,
        INK, ha="left", weight="bold")
    txt(ax, -6, 109, "J1..J6 klemensleri modüllere gider. Kırmızı = 220 V AC, "
                     "turuncu = TRIAC çıkışı, mavi = 5 V, mor = sinyal.", 5.2,
        MUT, ha="left")

    ly = -12
    items = [("220 V AC (L/N/PE)", C_MAINS, 2.4), ("TRIAC çıkışı", C_TRIAC, 2.4),
             ("+5 V", C_5V, 1.6), ("GND", C_GND, 1.6), ("sinyal", C_SIG, 1.2)]
    lx = -6
    for name, col, lw in items:
        ax.plot([lx, lx + 6], [ly, ly], color=col, lw=lw, solid_capstyle="round")
        txt(ax, lx + 7.2, ly, name, 4.8, INK, ha="left")
        lx += 7.2 + len(name) * 2.2 + 8

    txt(ax, -6, -18.5, "220 V bölgesi ile Arduino/OLED arası ≥ 6 mm; kart topraklı "
                       "metal kutuda kullanılmalı.", 4.8, C_MAINS, ha="left",
        weight="bold")

    fig.tight_layout(pad=0.6)
    out = os.path.join(HERE, "baglanti.png")
    fig.savefig(out, facecolor=fig.get_facecolor())
    print("yazildi:", out)
    return fig, ax


# ======================================================================
def report(fig, name):
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    boxes = [(t.get_text(), t.get_window_extent(renderer=r)) for t in TEXTS]
    bad = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i][1], boxes[j][1]
            ox = min(a.x1, b.x1) - max(a.x0, b.x0)
            oy = min(a.y1, b.y1) - max(a.y0, b.y0)
            if ox > 1.0 and oy > 1.0:
                bad.append((boxes[i][0], boxes[j][0], round(ox, 1), round(oy, 1)))
    print(f"{name}: {len(TEXTS)} metin, {len(bad)} çakışma")
    for t in bad[:40]:
        print("  ", t)
    return bad


if __name__ == "__main__":
    if "--check" in sys.argv:
        fig1, _ = pcb_ust()
        report(fig1, "pcb_ust")
        TEXTS.clear()
        fig2, _ = baglanti()
        report(fig2, "baglanti")
    else:
        pcb_ust()
        baglanti()
