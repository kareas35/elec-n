# -*- coding: utf-8 -*-
"""Termokuplun havya ucuna bağlanması — teknik anlatım görseli.

Çıktı: termokupl_montaj.png
A) Üç montaj yöntemi (kesit), B) MAX6675 + Uno bağlantısı,
C) Uç izolasyonu ölçümü, D) boncuk konumu / sapma ve kalibrasyon.
"""
from __future__ import annotations

import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import (FancyBboxPatch, Rectangle, Circle, Polygon,
                                Wedge, FancyArrowPatch)
from matplotlib.colors import LinearSegmentedColormap, to_rgb

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "termokupl_montaj.png")

BG = "#0b0f14"
PANEL = "#111820"
EDGE = "#2b3542"
SILK = "#e6edf3"
MUT = "#9fb0c0"
BLUE = "#7dd3fc"
GREEN = "#34d399"
AMBER = "#fbbf24"
RED = "#f87171"
COPPER = "#c2703f"
STEEL = "#b7bec7"

TEXTS = []
AX = None


def shade(c, f):
    r, g, b = to_rgb(c)
    if f >= 1.0:
        t = f - 1.0
        return (r + (1 - r) * t, g + (1 - g) * t, b + (1 - b) * t)
    return (r * f, g * f, b * f)


def rr(x, y, w, h, fc, ec, lw=0.6, r=1.0, z=10, alpha=1.0, ls="-"):
    p = FancyBboxPatch((x, y), w, h,
                       boxstyle=f"round,pad=0,rounding_size={r}",
                       fc=fc, ec=ec, lw=lw, zorder=z, alpha=alpha,
                       linestyle=ls)
    AX.add_patch(p)
    return p


def shadow(p, dx=1.1, dy=-1.1, a=0.32):
    p.set_path_effects([pe.withSimplePatchShadow(offset=(dx, dy),
                                                 shadow_rgbFace="#000000",
                                                 alpha=a, rho=0.9),
                        pe.Normal()])
    return p


def txt(x, y, s, size=4.0, color=SILK, ha="center", va="center",
        weight="normal", rot=0, z=40, style="normal"):
    t = AX.text(x, y, s, fontsize=size, color=color, ha=ha, va=va,
                fontweight=weight, rotation=rot, zorder=z,
                family="DejaVu Sans", style=style)
    TEXTS.append((s, t))
    return t


def panel(x, y, w, h, title, sub=None, accent=BLUE):
    p = rr(x, y, w, h, PANEL, EDGE, lw=0.8, r=1.6, z=4)
    p.set_path_effects([pe.withSimplePatchShadow(offset=(1.6, -1.6),
                                                 alpha=0.35), pe.Normal()])
    txt(x + 2.2, y + h - 3.0, title, 5.3, SILK, ha="left", weight="bold", z=30)
    if sub:
        txt(x + 2.2, y + h - 7.0, sub, 3.4, MUT, ha="left", z=30)
    AX.plot([x + 2.2, x + w - 2.2], [y + h - 9.0, y + h - 9.0],
            color=accent, lw=0.6, alpha=0.5, zorder=30)


# ------------------------------------------------------------------ çizimler
def kablo(x, y, bx, by):
    """Boncuktan çıkıp kılıf üzerinden geri giden K tipi çift (sarı/kırmızı)."""
    for dx, ytop, col in ((0.0, y + 11.4, "#fbbf24"),
                          (0.42, y + 10.9, "#ef4444")):
        AX.plot([bx + dx, bx + dx], [by, ytop], color=col, lw=0.5, zorder=14)
        AX.plot([bx + dx, x + 8.2 + dx], [ytop, ytop], color=col, lw=0.5,
                zorder=14)
        AX.plot([x + 8.2 + dx, x + 8.2 + dx], [ytop, y + 9.6], color=col,
                lw=0.5, zorder=14)


def mini_iron(x, y, method):
    """Bir yöntem için uç kesiti. x,y: sol-alt köşe; genişlik ~27, yükseklik ~14."""
    # gövde / ısıtıcı
    rr(x, y + 4.6, 9.5, 5.0, "#39424d", "#20262e", lw=0.5, r=0.6, z=12)
    rr(x + 0.6, y + 5.2, 8.3, 3.8, "#4b545f", "#20262e", lw=0.3, r=0.4, z=12.5)
    # seramik + rezistans
    rr(x + 9.5, y + 5.1, 4.0, 4.0, "#d8d2c4", "#9c958a", lw=0.4, r=0.3, z=12)
    AX.plot([x + 10.0, x + 13.0], [y + 7.1, y + 7.1], color="#b45309",
            lw=1.0, zorder=13)
    # uç (konik): taban x+13.5, sivri x+26.5
    tip = Polygon([[x + 13.5, y + 4.8], [x + 13.5, y + 9.4],
                   [x + 26.5, y + 7.4], [x + 26.5, y + 6.8]],
                  closed=True, fc=COPPER, ec="#7a3f1d", lw=0.5, zorder=12)
    AX.add_patch(tip)
    AX.plot([x + 14.0, x + 26.0], [y + 8.6, y + 7.3], color="#e8a377",
            lw=0.5, zorder=13, alpha=0.85)
    # tutma halkası / somun
    rr(x + 12.8, y + 4.2, 2.2, 5.8, STEEL, "#6b7280", lw=0.4, r=0.3, z=13)
    for i in range(3):
        AX.plot([x + 13.2 + i * 0.6, x + 13.2 + i * 0.6], [y + 4.6, y + 9.6],
                color="#6b7280", lw=0.3, zorder=13.4)

    if method == "clamp":
        # yaylı kelepçe + boncuk, uç tabanına bastırır
        AX.add_patch(Circle((x + 16.2, y + 9.2), 0.95, fc="#f8fafc",
                            ec="#94a3b8", lw=0.4, zorder=15))
        AX.add_patch(Circle((x + 16.2, y + 9.2), 0.38, fc="#111827",
                            ec="none", zorder=15.2))
        AX.plot([x + 15.4, x + 15.4], [y + 9.4, y + 10.8],
                color=STEEL, lw=0.8, zorder=15)
        AX.plot([x + 17.0, x + 17.0], [y + 9.4, y + 10.8],
                color=STEEL, lw=0.8, zorder=15)
        AX.plot([x + 15.4, x + 17.0], [y + 10.8, y + 10.8],
                color=STEEL, lw=0.8, zorder=15)
        kablo(x, y, 16.2, y + 9.9)
    elif method == "hole":
        # delik + setskur
        AX.add_patch(Circle((x + 18.0, y + 8.7), 0.95, fc="#f8fafc",
                            ec="#94a3b8", lw=0.4, zorder=15))
        AX.add_patch(Circle((x + 18.0, y + 8.7), 0.38, fc="#111827",
                            ec="none", zorder=15.2))
        rr(x + 17.2, y + 9.6, 2.2, 1.0, STEEL, "#6b7280", lw=0.35, r=0.2, z=16)
        kablo(x, y, 18.0, y + 11.0)
    elif method == "weld":
        # uç üzerine seramik yapıştırıcı ile gömülmüş boncuk
        AX.add_patch(Polygon([[x + 21.7, y + 7.2], [x + 22.2, y + 9.6],
                              [x + 23.6, y + 9.9], [x + 25.0, y + 8.9],
                              [x + 24.8, y + 7.4], [x + 23.4, y + 6.9]],
                             closed=True, fc="#cbb79c", ec="#8d775a",
                             lw=0.4, zorder=15, alpha=0.92))
        AX.add_patch(Circle((x + 23.4, y + 8.3), 0.95, fc="#f8fafc",
                            ec="#94a3b8", lw=0.4, zorder=15.5))
        AX.add_patch(Circle((x + 23.4, y + 8.3), 0.38, fc="#111827",
                            ec="none", zorder=15.7))
        kablo(x, y, 23.4, y + 9.5)


def multimeter(x, y, s):
    body = rr(x, y, 11.5, 15.0, "#d9a520", "#8a6510", lw=0.6, r=1.2, z=12)
    shadow(body, 0.9, -0.9, 0.3)
    rr(x + 1.0, y + 8.6, 9.5, 5.2, "#10231c", "#06120e", lw=0.3, r=0.4, z=13)
    txt(x + 5.75, y + 11.2, s, 4.4, "#7CFFB2", z=14)
    AX.add_patch(Circle((x + 5.75, y + 4.4), 3.0, fc="#1f2937", ec="#0b0f14",
                        lw=0.4, zorder=13))
    AX.add_patch(Circle((x + 5.75, y + 4.4), 1.9, fc="#9aa3ad", ec="#4b5563",
                        lw=0.3, zorder=13.5))
    AX.plot([x + 5.75, x + 6.6], [y + 4.4, y + 5.6], color="#111827", lw=0.7,
            zorder=14)
    AX.add_patch(Circle((x + 2.9, y + 1.4), 1.0, fc="#1a1d22", ec="#0b0f14",
                        lw=0.3, zorder=13))
    AX.add_patch(Circle((x + 8.6, y + 1.4), 1.0, fc="#b91c1c", ec="#7f1d1d",
                        lw=0.3, zorder=13))


# ------------------------------------------------------------------ paneller
def panel_a():
    panel(3, 62, 94, 55, "A · UCA BAĞLAMA — ÜÇ YÖNTEM",
          "Boncuk uca ne kadar yakınsa tepki o kadar hızlı; temas gevşekse ölçüm yalan söyler.")
    xs = (6.0, 36.6, 67.2)
    w = 28.6
    for x, m in zip(xs, ("clamp", "hole", "weld")):
        rr(x, 70.0, w, 37.0, "#0d141b", "#232d38", lw=0.5, r=0.9, z=8)
        mini_iron(x + 0.6, 86.0, m)

    txt(xs[0] + w / 2, 104.2, "1 · Yaylı kelepçe", 4.5, SILK, weight="bold")
    txt(xs[0] + w / 2, 100.8, "uç tabanına bastırır", 3.5, MUT)
    txt(xs[1] + w / 2, 104.2, "2 · Delik + setskur", 4.5, SILK, weight="bold")
    txt(xs[1] + w / 2, 100.8, "uç gövdesine gömme", 3.5, MUT)
    txt(xs[2] + w / 2, 104.2, "3 · Seramik yapıştırma", 4.5, SILK, weight="bold")
    txt(xs[2] + w / 2, 100.8, "uç omzuna gömme", 3.5, MUT)

    rows = (
        ("Alet: pense + kelepçe", "Alet: 1,6 mm matkap", "Alet: 1200 °C seramik"),
        ("Tepki: iyi · Sökülebilir", "Tepki: iyi · Kalıcı", "Tepki: iyi · Kalıcı"),
    )
    for i, x in enumerate(xs):
        txt(x + w / 2, 82.6, rows[0][i], 3.4, "#cbd5e1")
        txt(x + w / 2, 79.4, rows[1][i], 3.4, "#cbd5e1")
        if i == 0:
            txt(x + w / 2, 75.6, "±10–25 °C sapma", 3.3, GREEN)
            txt(x + w / 2, 72.4, "İlk deneme için önerilir", 3.3, GREEN)
        elif i == 1:
            txt(x + w / 2, 75.6, "±15–30 °C sapma", 3.3, AMBER)
            txt(x + w / 2, 72.4, "Uç değişince delik de gider", 3.3, MUT)
        else:
            txt(x + w / 2, 75.6, "±5–15 °C sapma", 3.3, GREEN)
            txt(x + w / 2, 72.4, "Sökülmez, kırılgan", 3.3, AMBER)

    txt(6.0, 67.2, "Ortak kural: boncuk paslanmaz kılıfın altında kalmalı; kablo 200 °C fiberglas kılıf içinde,",
        3.1, MUT, ha="left")
    txt(6.0, 64.4, "tutamaktan çıkan şebeke kablosundan ayrı ve bükümlü çift olarak gitmeli.",
        3.1, MUT, ha="left")


def panel_b():
    panel(101, 62, 96, 55, "B · ELEKTRİK BAĞLANTISI — MAX6675 → UNO",
          "K tipi: + sarı (kromel), − kırmızı (alumel). Polarite ters çevrilirse sıcaklık düşer.")

    # MAX6675 modülü
    mod = rr(128, 86, 33, 22, "#123152", "#07182a", lw=0.7, r=1.0, z=12)
    shadow(mod, 1.2, -1.2, 0.3)
    rr(130.5, 96.0, 28.0, 9.0, "#f4f6f8", "#d7dde3", lw=0.3, r=0.5, z=13)
    txt(144.5, 102.4, "MAX6675", 5.0, "#111827", weight="bold", z=14)
    txt(144.5, 98.8, "soğuk uç telafili", 2.9, "#4b5563", z=14)
    # klemens
    rr(126.3, 88.0, 5.6, 9.5, "#0f5132", "#062d1b", lw=0.4, r=0.4, z=14)
    for yy in (90.4, 95.0):
        AX.add_patch(Circle((129.1, yy), 1.35, fc="#cbd5e1", ec="#64748b",
                            lw=0.35, zorder=15))
        AX.plot([128.4, 129.8], [yy, yy], color="#475569", lw=0.6, zorder=15.2)

    # termokupl kablosu (bükümlü çift) + ferrit
    AX.plot([108.0, 126.3], [95.0, 95.0], color="#eab308", lw=1.3, zorder=11)
    AX.plot([108.0, 126.3], [90.4, 90.4], color="#dc2626", lw=1.3, zorder=11)
    for xx in np.linspace(110.5, 124.0, 12):
        AX.plot([xx, xx + 0.6], [95.6, 94.4], color="#fde68a", lw=0.35,
                zorder=11.2, alpha=0.9)
        AX.plot([xx, xx + 0.6], [91.0, 89.8], color="#fca5a5", lw=0.35,
                zorder=11.2, alpha=0.9)
    AX.add_patch(Wedge((111.6, 92.7), 2.6, 0, 360, width=1.35,
                       fc="#374151", ec="#111827", lw=0.4, zorder=13))
    txt(111.6, 87.6, "ferrit", 2.8, MUT, z=14)
    txt(104.0, 98.2, "K tipi", 3.6, "#f8fafc", ha="left", weight="bold")
    txt(104.0, 94.0, "+  sarı", 3.2, "#facc15", ha="left")
    txt(104.0, 91.6, "−  kırmızı", 3.2, "#f87171", ha="left")

    # Modül pinleri -> Uno
    pins = (("VCC", "5 V (HLK)", 0), ("GND", "GND (sinyal)", 1),
            ("SCK", "D13", 2), ("CS", "D10", 3), ("SO", "D12", 4))
    x0 = 163.0
    for name, dest, i in pins:
        y = 104.0 - i * 4.1
        AX.plot([161.0, x0 - 1.2], [y, y], color="#94a3b8", lw=0.55, zorder=11)
        rr(x0 - 1.1, y - 1.2, 4.2, 2.4, "#0f172a", "#475569", lw=0.3, r=0.3, z=13)
        txt(x0 + 1.0, y, name, 2.7, "#e2e8f0", z=14)
        txt(x0 + 6.4, y, dest, 3.5, BLUE, ha="left", z=14)
    txt(161.0, 81.2, "Modül 3,3 V ise VCC'yi 3,3 V'a değil 5 V'a bağla;", 3.0, AMBER, ha="left")
    txt(161.0, 78.2, "SPI seviyesi 5 V toleranslı MAX6675 ile çalışır.", 3.0, AMBER, ha="left")

    txt(104.0, 84.4, "Kablo: bükümlü çift, ekranı yalnız MAX6675 GND'sine;", 3.1, MUT, ha="left")
    txt(104.0, 81.4, "ekranı PE'ye veya uca bağlamayın (toprak döngüsü).", 3.1, MUT, ha="left")
    txt(104.0, 78.4, "Termokupl hattı 220 V kablosuyla aynı kanaldan geçmesin.", 3.1, RED, ha="left")
    txt(104.0, 75.4, "Boncuk gövdesi uca değiyorsa uç PE'de olmak zorunda.", 3.1, RED, ha="left")
    txt(104.0, 71.2, "Uno GND ile PE aynı nokta değildir; sinyal GND yüzer kalır.", 3.1, MUT, ha="left")


def panel_c():
    panel(3, 4, 94, 54, "C · ÖNCE ÖLÇ — UÇ İZOLASYONU",
          "Üç ölçüm de geçmiyorsa termokupl bağlamayın; açık çevrim modunda kalın.")
    multimeter(6.0, 26.0, "MΩ")

    steps = (
        ("1", "Fiş çekik, ısıtıcı soğuk", "uç ↔ L  ve  uç ↔ N  →  OL (sonsuz)"),
        ("2", "500 V megohmmetre", "uç ↔ ısıtıcı uçları  ≥  100 MΩ  (en az 10 MΩ)"),
        ("3", "Süreklilik (bip)", "uç ↔ PE  →  0 Ω; kutu ve gövde de PE'de"),
    )
    y = 45.6
    for n, head, body in steps:
        AX.add_patch(Circle((22.0, y - 0.4), 1.9, fc="#0f2f24", ec=GREEN,
                            lw=0.5, zorder=12))
        txt(22.0, y - 0.4, n, 3.4, GREEN, weight="bold", z=13)
        txt(25.5, y + 0.5, head, 3.9, SILK, ha="left", weight="bold")
        txt(25.5, y - 3.2, body, 3.4, "#cbd5e1", ha="left")
        y -= 8.4

    dec = rr(3.9, 8.6, 92.2, 8.4, "#2a1215", "#7f1d1d", lw=0.6, r=0.8, z=11)
    shadow(dec, 1.0, -1.0, 0.25)
    txt(50.0, 14.6, "ÜÇÜ DE TAMAM  →  termokupl bağlanabilir, PID açılabilir.", 3.8, "#fecaca",
        weight="bold", z=13)
    txt(50.0, 11.0, "BİRİ BİLE EKSİK  →  termokupl YOK; yalnızca açık çevrim % güç.", 3.8,
        "#fca5a5", weight="bold", z=13)
    txt(6.0, 6.0, "İlk enerji: 30 mA RCD + seri lamba, kapalı ve topraklı kutu. Ölçüm sonucunu "
                  "fotoğrafla kaydet.", 3.1, MUT, ha="left")


def panel_d():
    panel(101, 4, 96, 54, "D · BONCUK KONUMU, SAPMA VE KALİBRASYON",
          "MAX6675 ortam sıcaklığını telafi eder; uç ile boncuk arasındaki farkı telafi etmez.")

    rows = (
        ("Konum", "Sapma", "Not"),
        ("Seramik yapıştırma", "5–15 °C", "Uç omzunda, kalıcı"),
        ("Uç tabanı + kelepçe", "10–25 °C", "İyi denge, sökülebilir"),
        ("Delik + setskur", "15–30 °C", "Temas yüzeyi temiz olmalı"),
        ("Uçtan ≥10 mm geride", "30–60 °C", "Yavaş, hedefi şişirir"),
    )
    y = 47.6
    for i, (a, b, c) in enumerate(rows):
        col = SILK if i == 0 else "#cbd5e1"
        wt = "bold" if i == 0 else "normal"
        txt(104.0, y, a, 3.5, col, ha="left", weight=wt, z=20)
        txt(142.0, y, b, 3.5, col if i == 0 else AMBER, ha="left", weight=wt, z=20)
        txt(158.0, y, c, 3.3, col if i == 0 else MUT, ha="left", weight=wt, z=20)
        if i == 0:
            AX.plot([104.0, 194.0], [y - 2.0, y - 2.0], color=EDGE, lw=0.5, zorder=19)
        y -= 5.3

    txt(104.0, 19.4, "Kalibrasyon (uç 300 °C'ye oturunca):", 3.6, BLUE, ha="left", weight="bold")
    txt(104.0, 15.8, "1) Dış termometre/termokupl ile uçtan ölç.   2) Sapma = gerçek − ekran.",
        3.3, "#cbd5e1", ha="left")
    txt(104.0, 12.4, "3) Hedefi sapma kadar kaydır (ekran 300 ise hedef 325) veya koda TC_OFFSET ekle.",
        3.3, "#cbd5e1", ha="left")
    txt(104.0, 8.8, "Örnek: ekran 295 °C, gerçek uç 320 °C → hedefi +25 °C yükselt.", 3.3, GREEN,
        ha="left")
    txt(104.0, 5.6, "Aynı sapmayı 250 / 320 / 380 °C'de kontrol et; sapma sabit değilse tablo kullan.",
        3.1, MUT, ha="left")


def scene():
    global AX
    fig, ax = plt.subplots(figsize=(13.6, 9.0), dpi=190)
    AX = ax
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 200)
    ax.set_ylim(0, 132)
    ax.set_aspect("equal")
    ax.axis("off")

    n = 400
    v = np.linspace(-1, 1, n)
    X, Y = np.meshgrid(v, v)
    rad = np.clip(1 - np.sqrt((X * 0.85) ** 2 + (Y * 0.75) ** 2), 0, 1) ** 1.6
    ax.imshow(rad, extent=[0, 200, 0, 132], origin="lower",
              cmap=LinearSegmentedColormap.from_list("bg", ["#070a0e", "#16202a"]),
              zorder=0, aspect="auto", interpolation="bicubic")

    txt(2.0, 127.4, "HAVYA UCUNA TERMOKUPL BAĞLANTISI — K TİPİ + MAX6675",
        10.6, "#f8fafc", ha="left", weight="bold", z=60)
    txt(2.0, 123.0, "30 W / 220 V havya · temsilî kesit ve bağlantı · ölçüler yaklaşık · "
                    "uç izole + topraklı değilse termokupl bağlanmaz",
        4.4, MUT, ha="left", z=60)

    panel_a()
    panel_b()
    panel_c()
    panel_d()

    txt(2.0, 1.0, "ELEKTRONİK AKADEMİ · havya-isi-kontrol · TERMOKUPL.md ile birlikte okuyun",
        2.9, "#64748b", ha="left", z=60)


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
            if ox > 0.8 and oy > 0.8:
                bad.append((boxes[i][0][:40], boxes[j][0][:40],
                            round(ox, 1), round(oy, 1)))
    print(f"etiket: {len(TEXTS)} metin, {len(bad)} çakışma")
    for t in bad[:25]:
        print("  ", t)
    return bad


if __name__ == "__main__":
    scene()
    fig = AX.figure
    fig.tight_layout(pad=0.2)
    fig.savefig(OUT, facecolor=fig.get_facecolor())
    print("yazildi:", OUT)
    if "--check" in sys.argv:
        report()
