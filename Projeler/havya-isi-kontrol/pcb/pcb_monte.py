# -*- coding: utf-8 -*-
"""Gerçek malzeme montaj görünümü (temsilî render).

Çıktı: pcb/pcb_monte.png
Kart üst görünümündeki yerleşim noktalarına gerçek parçaların (klemens, cam
sigorta, MOV, X2, HLK-PM01, BTA16 + soğutucu, MOC3063, eksenel dirençler,
elektrolitik, buzzer, LED, 2x7 şerit başlık) çizilmiş hâli.
"""
from __future__ import annotations

import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import (FancyBboxPatch, Rectangle, Circle, Ellipse,
                                Polygon, Wedge)
from matplotlib.colors import LinearSegmentedColormap, to_rgb

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pcb_monte.png")

BG = "#0b0f14"
SILK = "#e8eef4"
SILK_MUT = "#aebdca"
MAINS = "#ef4444"
TEXTS = []
AX = None


def shade(c, f):
    r, g, b = to_rgb(c)
    if f >= 1.0:
        t = f - 1.0
        return (r + (1 - r) * t, g + (1 - g) * t, b + (1 - b) * t)
    return (r * f, g * f, b * f)


def rr(x, y, w, h, fc, ec, lw=0.5, r=0.6, z=10, alpha=1.0, ls="-"):
    p = FancyBboxPatch((x, y), w, h,
                       boxstyle=f"round,pad=0,rounding_size={r}",
                       fc=fc, ec=ec, lw=lw, zorder=z, alpha=alpha,
                       linestyle=ls)
    AX.add_patch(p)
    return p


def shadowed(p, dx=1.4, dy=-1.4, a=0.32):
    p.set_path_effects([pe.withSimplePatchShadow(offset=(dx, dy),
                                                 shadow_rgbFace="#000000",
                                                 alpha=a, rho=0.9),
                        pe.Normal()])
    return p


def silk(x, y, s, size=4.2, color=SILK, ha="center", va="center",
         weight="normal", rot=0, z=40):
    t = AX.text(x, y, s, fontsize=size, color=color, ha=ha, va=va,
                fontweight=weight, rotation=rot, zorder=z,
                family="DejaVu Sans")
    TEXTS.append((s, t))
    return t


def part_text(x, y, s, size=3.2, color="#dbe3ea", rot=0, weight="normal"):
    AX.text(x, y, s, fontsize=size, color=color, ha="center", va="center",
            rotation=rot, zorder=31, family="DejaVu Sans", fontweight=weight)


def lead(x1, y1, x2, y2, w=0.6):
    AX.plot([x1, x2], [y1, y2], color="#aeb6bf", lw=w,
            solid_capstyle="round", zorder=8)
    AX.plot([x1, x2], [y1, y2], color="#eef2f6", lw=w * 0.35,
            solid_capstyle="round", zorder=8.1, alpha=0.9)


def solder(x, y, r=0.72):
    AX.add_patch(Circle((x, y), r, fc="#9aa3ad", ec="#616a75", lw=0.3,
                        zorder=9))
    AX.add_patch(Circle((x - r * 0.2, y + r * 0.2), r * 0.52, fc="#dde3e9",
                        ec="none", zorder=9.1, alpha=0.85))


# ------------------------------------------------------------------ parçalar
def terminal(cx, cy, n, w, h):
    body = rr(cx - w / 2, cy - h / 2, w, h, "#1f7a46", "#0a3a22",
              lw=0.9, r=1.1, z=12)
    shadowed(body)
    AX.add_patch(Rectangle((cx - w / 2 + 0.7, cy + h / 2 - 1.5), w - 1.4,
                           0.8, fc=shade("#1f7a46", 1.35), ec="none",
                           zorder=13, alpha=0.85))
    pitch = min(5.08, (w - 3.0) / (n - 1))
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * pitch
        AX.add_patch(Rectangle((x - 1.25, cy + h / 2 - 2.0), 2.5, 1.3,
                               fc="#082d1b", ec="#0d3c25", lw=0.4,
                               zorder=13))
        AX.add_patch(Circle((x, cy - 0.2), 2.0, fc=shade("#1f7a46", 0.6),
                            ec=shade("#1f7a46", 0.4), lw=0.6, zorder=13))
        AX.add_patch(Circle((x, cy - 0.2), 1.6, fc="#cdd3da", ec="#7d858f",
                            lw=0.45, zorder=14))
        AX.add_patch(Circle((x - 0.35, cy + 0.1), 0.95, fc="#eef2f6",
                            ec="none", zorder=14.1, alpha=0.45))
        AX.plot([x - 1.0, x + 1.0], [cy - 0.2, cy - 0.2], color="#5b636d",
                lw=1.0, zorder=15, solid_capstyle="round")


def fuse(cx, cy, length=18.5, dia=3.1):
    for s in (-1, 1):
        x = cx + s * (length / 2 - 0.5)
        AX.add_patch(FancyBboxPatch((x - 1.0, cy - dia / 2 - 1.0), 2.0,
                                    dia + 2.0,
                                    boxstyle="round,pad=0,rounding_size=0.4",
                                    fc="#b7bec7", ec="#6b7280", lw=0.4,
                                    zorder=11))
    body = FancyBboxPatch((cx - length / 2, cy - dia / 2), length, dia,
                          boxstyle="round,pad=0,rounding_size=1.1",
                          fc="#e7dfb2", ec="#a39a6a", lw=0.5, zorder=12,
                          alpha=0.96)
    AX.add_patch(body)
    shadowed(body, 1.2, -1.2, 0.22)
    AX.add_patch(Rectangle((cx - length / 2 + 1.2, cy + 0.25),
                           length - 4.4, 0.6, fc="#ffffff", ec="none",
                           alpha=0.55, zorder=13))
    for s in (-1, 1):
        x = cx + s * (length / 2 - 1.1)
        AX.add_patch(Rectangle((x - 1.1, cy - dia / 2), 2.2, dia,
                               fc="#cbd1d8", ec="#7f8790", lw=0.4,
                               zorder=14))
    AX.plot([cx - length / 2 + 1.7, cx + length / 2 - 1.7], [cy, cy],
            color="#8a6a2a", lw=0.45, zorder=13.5)


def mov(cx, cy, r=4.1):
    lead(cx, cy - r, cx, cy - r - 2.0)
    lead(cx, cy + r, cx, cy + r + 2.0)
    c = Circle((cx, cy), r, fc="#cf5b22", ec="#7c2d12", lw=0.6, zorder=12)
    AX.add_patch(c)
    shadowed(c, 1.5, -1.5, 0.3)
    AX.add_patch(Circle((cx - 0.45, cy + 0.45), r * 0.78, fc="#e2762f",
                        ec="none", zorder=13, alpha=0.95))
    AX.add_patch(Circle((cx - 1.1, cy + 1.1), r * 0.34, fc="#f3ac6d",
                        ec="none", zorder=13, alpha=0.6))
    AX.text(cx, cy - 0.1, "275V", fontsize=2.8, color="#601f07",
            ha="center", va="center", zorder=14, family="DejaVu Sans")


def film_cap(cx, cy, w, h, label, leads="v", body="#b9c1ca"):
    if leads == "v":
        lead(cx, cy - h / 2, cx, cy - h / 2 - 1.2)
        lead(cx, cy + h / 2, cx, cy + h / 2 + 1.2)
    else:
        lead(cx - w / 2, cy, cx - w / 2 - 1.4, cy)
        lead(cx + w / 2, cy, cx + w / 2 + 1.4, cy)
    p = rr(cx - w / 2, cy - h / 2, w, h, body, "#6b7280", lw=0.5,
           r=0.35, z=12)
    shadowed(p)
    AX.add_patch(Rectangle((cx - w / 2, cy - h / 2), w * 0.15, h,
                           fc=shade(body, 0.74), ec="none", zorder=13))
    AX.add_patch(Rectangle((cx + w / 2 - w * 0.15, cy - h / 2), w * 0.15, h,
                           fc=shade(body, 0.74), ec="none", zorder=13))
    AX.add_patch(Rectangle((cx - w / 2 + 0.4, cy + h / 2 - 0.8), w - 0.8,
                           0.45, fc="#ffffff", ec="none", alpha=0.5,
                           zorder=13))
    AX.text(cx, cy, label, fontsize=3.0, color="#24303b", ha="center",
            va="center", zorder=14, family="DejaVu Sans")


def hlk(cx, cy, w=35.0, h=17.0):
    p = rr(cx - w / 2, cy - h / 2, w, h, "#123152", "#07182a", lw=0.8,
           r=1.0, z=12)
    shadowed(p)
    AX.add_patch(Rectangle((cx - w / 2 + 0.6, cy + h / 2 - 1.1), w - 1.2,
                           0.6, fc="#2d5c88", ec="none", zorder=13,
                           alpha=0.85))
    AX.add_patch(FancyBboxPatch((cx - w / 2 + 2.0, cy - h / 2 + 2.2),
                                w - 4.0, h - 4.4,
                                boxstyle="round,pad=0,rounding_size=0.5",
                                fc="#f4f6f8", ec="#d7dde3", lw=0.3,
                                zorder=13))
    part_text(cx, cy + 2.3, "HLK-PM01", 5.2, "#111827", weight="bold")
    part_text(cx, cy - 0.8, "AC 100–264 V  →  DC 5 V / 0,6 A", 2.85, "#374151")
    part_text(cx, cy - 3.1, "izole = güvenli düşük gerilim", 2.5, "#6b7280")
    for (px, py) in ((18, 60), (26, 60), (36, 42), (42, 42)):
        AX.add_patch(Rectangle((px - 0.45, py - 0.55), 0.9, 1.1,
                               fc="#cbd1d8", ec="#6b7280", lw=0.3,
                               zorder=16))


def to220(cx, cy):
    hs = rr(cx - 5.2, cy - 1.2, 10.4, 8.8, "#b3bac3", "#6b7280", lw=0.5,
            r=0.5, z=12)
    shadowed(hs)
    for i in range(1, 7):
        x = cx - 5.2 + i * 10.4 / 7
        AX.plot([x, x], [cy - 0.9, cy + 7.3], color="#8b939d", lw=0.5,
                zorder=13, alpha=0.85)
        AX.plot([x + 0.18, x + 0.18], [cy - 0.9, cy + 7.3],
                color="#e7ebf0", lw=0.3, zorder=13, alpha=0.6)
    AX.add_patch(Circle((cx, cy + 5.6), 1.1, fc="#c9ced6", ec="#6b7280",
                        lw=0.4, zorder=14))
    AX.plot([cx - 0.8, cx + 0.8], [cy + 5.6, cy + 5.6], color="#5b636d",
            lw=0.8, zorder=15)
    b = rr(cx - 4.4, cy - 6.6, 8.8, 6.0, "#17191c", "#000000", lw=0.5,
           r=0.35, z=14)
    shadowed(b, 1.0, -1.0, 0.28)
    part_text(cx, cy - 3.6, "BTA16", 3.5, "#dbe3ea")
    for x in (53.5, 56.0, 59.5):
        lead(x, 36.0, x, 38.0)


def dip6(cx, cy):
    b = rr(cx - 3.8, cy - 3.7, 7.6, 7.4, "#15171a", "#05070a", lw=0.5,
           r=0.35, z=14)
    shadowed(b)
    AX.add_patch(Wedge((cx - 3.8, cy), 0.9, 90, 270, fc="#0b0f14",
                       ec="none", zorder=15))
    AX.add_patch(Circle((cx - 2.9, cy - 2.9), 0.32, fc="#6b7280",
                        ec="none", zorder=15))
    part_text(cx, cy, "MOC3063", 3.0)
    for i, y in enumerate((cy - 2.6, cy, cy + 2.6)):
        if i == 1:
            lead(cx - 3.8, y, cx - 3.0, y, 0.45)
            lead(cx + 3.0, y, cx + 3.8, y, 0.45)
        else:
            lead(cx - 5.0, y, cx - 3.8, y)
            lead(cx + 3.8, y, cx + 5.0, y)


def resistor(cx, cy, bands, length=6.6, dia=2.4):
    lead(cx - length / 2 - 0.8, cy, cx - length / 2, cy)
    lead(cx + length / 2, cy, cx + length / 2 + 0.8, cy)
    p = FancyBboxPatch((cx - length / 2, cy - dia / 2), length, dia,
                       boxstyle="round,pad=0,rounding_size=0.95",
                       fc="#d9c9a2", ec="#8b7b57", lw=0.4, zorder=13)
    AX.add_patch(p)
    shadowed(p, 1.2, -1.2, 0.28)
    for off, col in zip((-2.25, -1.6, 0.95, 2.3), bands):
        AX.add_patch(Rectangle((cx + off - 0.26, cy - dia / 2 + 0.12),
                               0.52, dia - 0.24, fc=col, ec="none",
                               zorder=13.5))
    AX.plot([cx - length / 2 + 0.9, cx + length / 2 - 0.9], [cy + 0.62, cy + 0.62],
            color="#ffffff", lw=0.35, zorder=14, alpha=0.55)


def diode(cx, cy, length=5.4, dia=2.3):
    lead(cx - length / 2 - 1.1, cy, cx - length / 2, cy)
    lead(cx + length / 2, cy, cx + length / 2 + 1.1, cy)
    p = FancyBboxPatch((cx - length / 2, cy - dia / 2), length, dia,
                       boxstyle="round,pad=0,rounding_size=1.0",
                       fc="#1b1d21", ec="#05070a", lw=0.4, zorder=13)
    AX.add_patch(p)
    shadowed(p, 1.1, -1.1, 0.3)
    AX.add_patch(Rectangle((cx + length / 2 - 1.15, cy - dia / 2), 0.9, dia,
                           fc="#cbd1d8", ec="#8a9199", lw=0.3, zorder=14))
    AX.plot([cx - 1.4, cx + 1.4], [cy + 0.55, cy + 0.55], color="#ffffff",
            lw=0.3, zorder=14, alpha=0.35)


def ecap(cx, cy, r=2.9):
    lead(cx, cy - r, cx, cy - r - 1.0)
    lead(cx, cy + r, cx, cy + r + 1.0)
    c = Circle((cx, cy), r, fc="#1c3550", ec="#0a1725", lw=0.6, zorder=12)
    AX.add_patch(c)
    shadowed(c, 1.3, -1.3, 0.32)
    AX.add_patch(Circle((cx, cy), r * 0.84, fc="#c7d0d9", ec="#8a939d",
                        lw=0.35, zorder=13))
    AX.add_patch(Circle((cx - r * 0.22, cy + r * 0.24), r * 0.5,
                        fc="#eef2f6", ec="none", zorder=13.2, alpha=0.55))
    AX.plot([cx - r * 0.55, cx + r * 0.55], [cy, cy], color="#7c8792",
            lw=0.6, zorder=14)
    AX.plot([cx, cx], [cy - r * 0.55, cy + r * 0.55], color="#7c8792",
            lw=0.6, zorder=14)
    AX.add_patch(Rectangle((cx - r * 0.92, cy - r * 0.95), r * 0.5, r * 1.9,
                           fc="#f1f5f9", ec="none", zorder=13.4, alpha=0.85))


def disc_cap(cx, cy, r=2.25):
    lead(cx, cy - r, cx, cy - r - 1.6)
    lead(cx, cy + r, cx, cy + r + 1.6)
    c = Circle((cx, cy), r, fc="#d9772f", ec="#8a3f14", lw=0.5, zorder=12)
    AX.add_patch(c)
    shadowed(c, 1.2, -1.2, 0.3)
    AX.add_patch(Circle((cx - 0.4, cy + 0.4), r * 0.7, fc="#eb9a52",
                        ec="none", zorder=13, alpha=0.9))
    AX.text(cx, cy, "100n", fontsize=2.5, color="#4a1d05", ha="center",
            va="center", zorder=14, family="DejaVu Sans")


def buzzer(cx, cy, r=4.0):
    lead(cx - 1.3, cy - r * 0.75, 116, 42.0)
    lead(cx + 1.3, cy - r * 0.75, 121, 42.0)
    c = Circle((cx, cy), r, fc="#1b1e23", ec="#05070a", lw=0.6, zorder=12)
    AX.add_patch(c)
    shadowed(c, 1.4, -1.4, 0.32)
    AX.add_patch(Circle((cx, cy), r * 0.78, fc="#2c3038", ec="#14171b",
                        lw=0.4, zorder=13))
    AX.add_patch(Circle((cx, cy), r * 0.16, fc="#05070a", ec="none",
                        zorder=14))
    AX.add_patch(Circle((cx - r * 0.35, cy + r * 0.35), r * 0.16,
                        fc="#4b5058", ec="none", zorder=13.5))
    part_text(cx, cy - r * 0.55, "+", 3.0, "#dbe3ea")


def led(cx, cy, r=1.55):
    lead(cx - 0.8, cy - r * 0.7, cx - 0.8, 45.5)
    lead(cx + 0.8, cy - r * 0.7, cx + 0.8, 45.5)
    c = Circle((cx, cy), r, fc="#e11d48", ec="#7f1d1d", lw=0.5, zorder=12)
    AX.add_patch(c)
    shadowed(c, 1.0, -1.0, 0.3)
    AX.add_patch(Circle((cx - 0.45, cy + 0.45), r * 0.35, fc="#fecdd3",
                        ec="none", zorder=13, alpha=0.9))
    AX.add_patch(Rectangle((cx - r * 0.72, cy - r - 0.35), r * 1.44, 0.4,
                           fc="#cbd1d8", ec="#7f8790", lw=0.25,
                           zorder=12.5))


def header(cx, cy, cols, rows=1, pitch=2.54):
    w = (cols - 1) * pitch + 2.54
    h = (rows - 1) * pitch + 2.54
    b = rr(cx - w / 2, cy - h / 2, w, h, "#15171a", "#05070a", lw=0.4,
           r=0.3, z=13)
    shadowed(b, 1.2, -1.2, 0.3)
    for i in range(cols):
        for j in range(rows):
            x = cx + (i - (cols - 1) / 2) * pitch
            y = cy + ((rows - 1) / 2 - j) * pitch
            AX.add_patch(Rectangle((x - 0.32, y - 0.32), 0.64, 0.64,
                                   fc="#c8a63c", ec="#7a5f18", lw=0.25,
                                   zorder=15))
            AX.add_patch(Rectangle((x - 0.17, y - 0.17), 0.34, 0.34,
                                   fc="#f0d67a", ec="none", zorder=15.2))
    AX.add_patch(Polygon([[cx - w / 2 + 0.35, cy - h / 2 + 0.35],
                          [cx - w / 2 + 1.25, cy - h / 2 + 0.35],
                          [cx - w / 2 + 0.35, cy - h / 2 + 1.25]],
                         closed=True, fc="#e8eef4", ec="none", zorder=16))


# ------------------------------------------------------------------ sahne
def board():
    global AX
    fig, ax = plt.subplots(figsize=(13.6, 7.5), dpi=190)
    AX = ax
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(-6, 216)
    ax.set_ylim(-10, 112)
    ax.set_aspect("equal")
    ax.axis("off")

    n = 420
    v = np.linspace(-1, 1, n)
    X, Y = np.meshgrid(v, v)
    rad = np.clip(1 - np.sqrt((X * 0.82) ** 2 + (Y * 0.72) ** 2), 0, 1) ** 1.7
    ax.imshow(rad, extent=[-6, 216, -10, 112], origin="lower",
              cmap=LinearSegmentedColormap.from_list("bg", ["#070a0e", "#18232e"]),
              zorder=0, aspect="auto", interpolation="bicubic")

    clip = FancyBboxPatch((0, 0), 150, 100,
                          boxstyle="round,pad=0,rounding_size=2.8",
                          transform=ax.transData)
    for off, al in ((0.9, 0.32), (1.9, 0.2), (3.1, 0.11), (4.6, 0.05)):
        ax.add_patch(FancyBboxPatch((0.7, 0.2 - off), 149.2, 99.4,
                                    boxstyle="round,pad=0,rounding_size=2.8",
                                    fc="#000000", ec="none", alpha=al,
                                    zorder=2))

    g = np.linspace(0, 1, 600)
    img = np.tile(g.reshape(-1, 1), (1, 300))
    im = ax.imshow(img, extent=[0, 150, 0, 100], origin="lower",
                   cmap=LinearSegmentedColormap.from_list(
                       "pcb", ["#0a3726", "#105039", "#0e4833", "#0b3b2a"]),
                   zorder=3, aspect="auto", interpolation="bicubic")
    im.set_clip_path(clip)

    xx = np.linspace(0, 1, 600)
    yy = np.linspace(0, 1, 300)
    G = (xx[None, :] + yy[:, None]) / 2
    sheen = np.zeros((300, 600, 4))
    sheen[..., :3] = 1.0
    sheen[..., 3] = 0.05 * G
    ax.imshow(sheen, extent=[0, 150, 0, 100], origin="lower", zorder=3.1,
              aspect="auto", interpolation="bicubic")

    rng = np.random.default_rng(11)
    noise = rng.normal(0, 1, (300, 600))
    im3 = ax.imshow(noise, extent=[0, 150, 0, 100], cmap="gray",
                    alpha=0.05, zorder=3.2, aspect="auto",
                    interpolation="bilinear")
    im3.set_clip_path(clip)

    ax.add_patch(FancyBboxPatch((0, 0), 150, 100,
                                boxstyle="round,pad=0,rounding_size=2.8",
                                fc="none", ec="#052018", lw=2.4, zorder=4))
    ax.add_patch(FancyBboxPatch((0.75, 0.75), 148.5, 98.5,
                                boxstyle="round,pad=0,rounding_size=2.4",
                                fc="none", ec="#237a58", lw=0.9, zorder=4.1))

    for (hx, hy) in ((6, 6), (144, 6), (6, 94), (144, 94)):
        ax.add_patch(Circle((hx, hy), 3.2, fc="#c9a64b", ec="#7a5f18",
                            lw=0.6, zorder=5))
        ax.add_patch(Circle((hx, hy), 2.4, fc="#0b3a29", ec="none", zorder=5.1))
        ax.add_patch(Circle((hx, hy), 1.65, fc="#05080c", ec="#2b3442",
                            lw=0.5, zorder=5.2))
        ax.add_patch(Circle((hx - 0.35, hy + 0.45), 2.65, fc="none",
                            ec="#f5e2a0", lw=0.4, alpha=0.45, zorder=5.3))

    for (y0, y1) in ((22, 38), (46, 82)):
        ax.add_patch(FancyBboxPatch((70.6, y0), 2.0, y1 - y0,
                                    boxstyle="round,pad=0,rounding_size=1.0",
                                    fc="#05080c", ec="#3b4654", lw=0.5,
                                    zorder=6))
        ax.add_patch(FancyBboxPatch((70.78, y0 + 0.5), 1.64, y1 - y0 - 1.2,
                                    boxstyle="round,pad=0,rounding_size=0.8",
                                    fc="#010305", ec="none", zorder=6.1,
                                    alpha=0.95))

    for (x, y, w, h) in ((4.5, 79.3, 17.0, 12.4),
                         (58.8, 85.7, 16.4, 12.2),
                         (9.8, 41.8, 36.4, 18.4),
                         (50.1, 36.8, 11.8, 15.6),
                         (89.3, 28.9, 20.4, 6.2)):
        ax.add_patch(FancyBboxPatch((x, y), w, h,
                                    boxstyle="round,pad=0,rounding_size=0.8",
                                    fc="none", ec=SILK, lw=0.35,
                                    alpha=0.55, zorder=5.5))

    for (vx, vy) in ((64, 44), (66, 58), (76, 52), (84, 44), (95, 41),
                     (104, 41), (116, 38), (66, 20), (76, 20), (112, 20)):
        ax.add_patch(Circle((vx, vy), 0.62, fc="#c9a64b", ec="#7a5f18",
                            lw=0.25, zorder=7))
        ax.add_patch(Circle((vx, vy), 0.3, fc="#052018", ec="none", zorder=7.1))

    # ---------------- gerçek parçalar
    terminal(13, 85.5, 3, 16.0, 11.0)
    fuse(37.5, 93.0)
    mov(11, 75)
    film_cap(25, 75, 7.6, 8.2, "100n X2", leads="v")
    hlk(28, 51)
    to220(56, 44)
    dip6(55, 70.5)
    resistor(16, 36, ("orange", "blue", "brown", "gold"))
    resistor(28, 36, ("brown", "black", "red", "gold"))
    resistor(16, 28, ("brown", "black", "brown", "gold"))
    film_cap(28, 28, 7.2, 3.4, "100n", leads="h")
    resistor(40, 36, ("orange", "orange", "brown", "gold"))
    terminal(67, 91.5, 3, 15.2, 10.5)
    header(99.5, 32, 7, rows=2)
    diode(92, 52)
    ecap(100, 53)
    disc_cap(110, 53)
    buzzer(118.5, 47)
    resistor(130, 52, ("brown", "black", "red", "gold"))
    led(139, 48)
    header(87, 12, 5)
    header(106.5, 12, 4)
    header(127, 12, 5)

    for (sx, sy) in ((11, 70), (11, 80), (25, 70), (25, 80),
                     (18, 60), (26, 60), (36, 42), (42, 42),
                     (53.5, 36), (56, 36), (59.5, 36),
                     (50, 68), (50, 72), (60, 68), (60, 72),
                     (116, 42), (121, 42),
                     (100, 56), (100, 50), (110, 56), (110, 50),
                     (138.2, 45.5), (139.8, 45.5)):
        solder(sx, sy, 0.62)

    # ---------------- ipek baskı etiketler
    silk(22.0, 86.6, "J1 · 220 V AC", 4.1, ha="left", weight="bold")
    silk(37.5, 97.0, "F1  250 mA T", 4.0)
    silk(11, 68.4, "MOV1 275 V", 4.0)
    silk(25, 68.4, "C1 100n X2", 4.0)
    silk(10.2, 61.2, "PS1", 4.2, ha="left", weight="bold")
    silk(56, 53.6, "Q1  BTA16-600B", 4.1)
    silk(55, 76.4, "U2  MOC3063", 4.0)
    silk(16, 41.1, "R2 360R", 3.9)
    silk(28, 41.1, "R4 1k", 3.9)
    silk(40, 41.1, "R1 330R", 3.9)
    silk(16, 24.2, "R3 100R", 3.9)
    silk(28, 24.2, "C4 100n", 3.9)
    silk(67, 84.0, "J2 · HAVYA 3P", 4.0)
    silk(99.5, 26.0, "J6 · UNO 2×7 · 14 telli şerit", 3.7)
    silk(92, 55.4, "D1 1N5819", 3.9)
    silk(100, 58.0, "C2 470µ", 3.9)
    silk(110, 56.9, "C3 100n", 3.9)
    silk(118.5, 40.8, "BZ1", 3.9)
    silk(130, 55.4, "R5 1k", 3.9)
    silk(139, 43.7, "LED1", 3.8)
    silk(87, 7.6, "J3 ENKODER", 3.8)
    silk(106.5, 7.6, "J4 OLED", 3.8)
    silk(127, 7.6, "J5 MAX6675", 3.8)
    silk(115, 72.4, "UNO AYRI MONTE EDİLİR · J6 14 TELLİ ŞERİT", 3.6, SILK_MUT)
    silk(73.2, 42.0, "5 V geçişi", 3.0, SILK_MUT, ha="left")
    silk(69.4, 52, "YALITIM YUVASI · ≥ 6 mm", 3.1, "#fca5a5", rot=90)
    silk(3.2, 96.4, "⚠ 220 V", 4.9, "#ff6b6b", ha="left", weight="bold")
    silk(9, 78.2, "L", 3.6, MAINS, weight="bold")
    silk(13, 78.2, "N", 3.6, MAINS, weight="bold")
    silk(17, 78.2, "PE", 3.6, "#4ade80", weight="bold")
    silk(147, 3.4, "HAVYA KONTROL · REV A · 12.2026", 3.5, SILK_MUT, ha="right")

    # ---------------- başlık + lejant
    silk(-4, 108.2, "220 V / 30 W HAVYA KONTROL KARTI — GERÇEK MALZEME MONTAJ GÖRÜNÜMÜ",
         11.2, "#f8fafc", ha="left", weight="bold", z=60)
    silk(-4, 103.6, "150 × 100 mm · 2 katman · 35 µm · REV A · BTA16-600B + MOC3063 · "
                     "HLK-PM01 · Uno 2×7 şerit · temsilî render",
         4.9, "#93a4b5", ha="left", z=60)

    panel(156, 2, 59, 101)
    legend()


def panel(x, y, w, h):
    p = rr(x, y, w, h, "#111820", "#2b3542", lw=0.8, r=2.0, z=50)
    p.set_path_effects([pe.withSimplePatchShadow(offset=(2.0, -2.0),
                                                 alpha=0.4), pe.Normal()])
    silk(x + 2, y + h - 4.2, "GERÇEK MALZEME LİSTESİ", 5.0, "#e6edf3",
         ha="left", weight="bold", z=60)
    silk(x + 2, y + h - 8.6, "ŞEBEKE / SÜRÜCÜ", 3.7, "#7dd3fc", ha="left",
         weight="bold", z=60)
    silk(x + 28, y + h - 8.6, "ALÇAK GERİLİM", 3.7, "#7dd3fc", ha="left",
         weight="bold", z=60)


def legend():
    rows_l = [
        ("J1", "3× klemens 5,08 mm"),
        ("F1", "5×20 cam sigorta 250 mA T"),
        ("MOV1", "275 V disk varistör"),
        ("C1", "100 nF X2 film"),
        ("PS1", "HLK-PM01 5 V / 0,6 A"),
        ("Q1", "BTA16-600B + soğutucu"),
        ("U2", "MOC3063 DIP-6"),
        ("R1", "330 Ω (MOC LED)"),
        ("R2", "360 Ω (gate)"),
        ("R3", "100 Ω (snubber)"),
        ("R4", "1 kΩ (gate–MT1)"),
        ("C4", "100 nF X2 (snubber)"),
    ]
    rows_r = [
        ("J2", "3× klemens (havya)"),
        ("J6", "2×7 2,54 mm (Uno)"),
        ("D1", "1N5819 Schottky"),
        ("C2", "470 µF / 16 V"),
        ("C3", "100 nF seramik"),
        ("BZ1", "5 V aktif buzzer"),
        ("R5", "1 kΩ (durum LED)"),
        ("LED1", "3 mm kırmızı"),
        ("J3", "1×5 enkoder"),
        ("J4", "1×4 OLED I²C"),
        ("J5", "1×5 MAX6675"),
        ("—", "Uno kart üzerinde değil"),
    ]
    y0 = 89.5
    step = 4.75
    for i, (ref, desc) in enumerate(rows_l):
        y = y0 - i * step
        silk(158, y, ref, 4.0, "#e6edf3", ha="left", weight="bold", z=60)
        silk(165.2, y, desc, 3.7, "#9fb0c0", ha="left", z=60)
    for i, (ref, desc) in enumerate(rows_r):
        y = y0 - i * step
        silk(184, y, ref, 4.0, "#e6edf3", ha="left", weight="bold", z=60)
        silk(191.2, y, desc, 3.7, "#9fb0c0", ha="left", z=60)

    AX.plot([158, 213], [31.0, 31.0], color="#2b3542", lw=0.6, zorder=55)
    notes = [
        ("• Boyutlar üreticiye göre ±%10 değişir.", "#9fb0c0"),
        ("• Kart Uno'suz taşıyıcıdır; J6 14 telli.", "#9fb0c0"),
        ("• 220 V: kapalı + topraklı kutu, 250 mA T.", "#fca5a5"),
        ("• Termokupl yalnızca izole + topraklı uçta.", "#fca5a5"),
        ("• Deney/öğretim amaçlı; CE/UL yok.", "#fbbf24"),
    ]
    yy = 27.2
    for s, c in notes:
        silk(158, yy, s, 3.45, c, ha="left", z=60)
        yy -= 4.4

    silk(158, 5.2, "ELEKTRONİK AKADEMİ · havya-isi-kontrol", 3.4, "#64748b",
         ha="left", z=60)


def report():
    fig = AX.figure
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    boxes = [(s, t.get_window_extent(renderer=r)) for s, t in TEXTS]
    bad = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i][1], boxes[j][1]
            ox = min(a.x1, b.x1) - max(a.x0, b.x0)
            oy = min(a.y1, b.y1) - max(a.y0, b.y0)
            if ox > 1.0 and oy > 1.0:
                bad.append((boxes[i][0], boxes[j][0], round(ox, 1), round(oy, 1)))
    print(f"etiket: {len(TEXTS)} metin, {len(bad)} çakışma")
    for t in bad[:20]:
        print("  ", t)
    return bad


if __name__ == "__main__":
    board()
    fig = AX.figure
    fig.tight_layout(pad=0.2)
    fig.savefig(OUT, facecolor=fig.get_facecolor())
    print("yazildi:", OUT)
    if "--check" in sys.argv:
        report()
