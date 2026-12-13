# -*- coding: utf-8 -*-
"""220 V / 30 W havya icin Arduino + TRIAC isi kontrol semasi (SVG uretir).

Cikti: sema.svg  (svg2png.py ile sema.png)
Olcu: 1920 x 1200 px, beyaz zemin (baski dostu).
"""
from __future__ import annotations

W, H = 1920, 1200

BG = "#ffffff"
INK = "#111827"
MUT = "#6b7280"
RED = "#b91c1c"       # 220 V AC
BLUE = "#1d4ed8"      # 5 V DC
GREEN = "#15803d"     # sinyal / net
ORANGE = "#c2410c"    # uyari
VIOLET = "#6d28d9"
PANEL = "#f8fafc"
BORDER = "#cbd5e1"
LWM = 3.2   # mains cizgi
LWL = 2.4   # 5V
LWS = 1.9   # sinyal

S: list[str] = []


def esc(t: str) -> str:
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def add(s: str) -> None:
    S.append(s)


def text(x, y, s, size=15, fill=INK, anchor="start", weight="normal",
         family="Segoe UI, Arial, sans-serif", opacity=1.0):
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" '
        f'font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
        f'font-weight="{weight}" dominant-baseline="central" '
        f'opacity="{opacity}">{esc(s)}</text>')


def line(x1, y1, x2, y2, color=GREEN, w=LWS, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{color}" stroke-width="{w}" stroke-linecap="round"{d}/>')


def poly(pts, color=GREEN, w=LWS, fill="none", dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    add(f'<polyline points="{p}" fill="{fill}" stroke="{color}" '
        f'stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"{d}/>')


def rect(x, y, w, h, fill=PANEL, stroke=BORDER, lw=1.5, rx=10):
    add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
        f'rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{lw}"/>')


def dot(x, y, color=INK, r=3.6):
    add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}"/>')


def flag(x, y, name, side="right", color=GREEN):
    name = str(name)
    w = max(30, len(name) * 8.0 + 16)
    stub = 13
    if side == "right":
        line(x, y, x + stub, y, color, LWS)
        bx, by = x + stub, y - 12
        rect(bx, by, w, 24, "#ffffff", color, 1.4, 5)
        text(bx + w / 2, y + 0.5, name, 11.5, color, "middle")
    elif side == "left":
        line(x, y, x - stub, y, color, LWS)
        bx, by = x - stub - w, y - 12
        rect(bx, by, w, 24, "#ffffff", color, 1.4, 5)
        text(bx + w / 2, y + 0.5, name, 11.5, color, "middle")
    elif side == "up":
        line(x, y, x, y - stub, color, LWS)
        bx, by = x - w / 2, y - stub - 24
        rect(bx, by, w, 24, "#ffffff", color, 1.4, 5)
        text(x, by + 12.5, name, 11.5, color, "middle")
    elif side == "down":
        line(x, y, x, y + stub, color, LWS)
        bx, by = x - w / 2, y + stub
        rect(bx, by, w, 24, "#ffffff", color, 1.4, 5)
        text(x, by + 12.5, name, 11.5, color, "middle")


def resistor_h(x1, x2, y, ref, val, color=BLUE, lab="above"):
    mx = (x1 + x2) / 2
    bh = 20
    line(x1, y, mx - 26, y, color, LWS)
    line(mx + 26, y, x2, y, color, LWS)
    rect(mx - 26, y - bh / 2, 52, bh, "#ffffff", INK, 1.6, 2)
    ty = y - 20 if lab == "above" else y + 22
    text(mx, ty, f"{ref}  {val}", 11.5, MUT, "middle")


def resistor_v(x, y1, y2, ref, val, color=BLUE, lab="right"):
    my = (y1 + y2) / 2
    bh = 20
    line(x, y1, x, my - 26, color, LWS)
    line(x, my + 26, x, y2, color, LWS)
    rect(x - bh / 2, my - 26, bh, 52, "#ffffff", INK, 1.6, 2)
    if lab == "right":
        text(x + 16, my - 7, ref, 11.5, MUT, "start")
        text(x + 16, my + 9, val, 11.5, MUT, "start")
    else:
        text(x - 16, my - 7, ref, 11.5, MUT, "end")
        text(x - 16, my + 9, val, 11.5, MUT, "end")


def cap_v(x, y1, y2, ref, val, color=BLUE, lab="right"):
    my = (y1 + y2) / 2
    line(x, y1, x, my - 6, color, LWS)
    line(x, my + 6, x, y2, color, LWS)
    line(x - 14, my - 6, x + 14, my - 6, INK, 2.4)
    line(x - 14, my + 6, x + 14, my + 6, INK, 2.4)
    if lab == "right":
        text(x + 20, my - 7, ref, 11.5, MUT, "start")
        text(x + 20, my + 9, val, 11.5, MUT, "start")
    elif lab == "left":
        text(x - 20, my - 7, ref, 11.5, MUT, "end")
        text(x - 20, my + 9, val, 11.5, MUT, "end")
    else:  # below
        text(x, y2 + 16, ref, 11, MUT, "middle")
        text(x, y2 + 30, val, 11, MUT, "middle")


def fuse_h(x1, x2, y, ref, val, color=RED):
    mx = (x1 + x2) / 2
    line(x1, y, mx - 22, y, color, LWM)
    line(mx + 22, y, x2, y, color, LWM)
    rect(mx - 22, y - 9, 44, 18, "#ffffff", INK, 1.6, 2)
    line(mx - 22, y, mx + 22, y, INK, 1.4)
    text(mx, y - 18, ref, 11.5, MUT, "middle")
    text(mx, y + 23, val, 11.5, MUT, "middle")


def mov_v(x, y1, y2, ref, val, color=RED):
    my = (y1 + y2) / 2
    line(x, y1, x, my - 14, color, LWM)
    line(x, my + 14, x, y2, color, LWM)
    rect(x - 11, my - 14, 22, 28, "#ffffff", INK, 1.6, 2)
    line(x - 7, my + 10, x + 7, my - 10, INK, 1.4)
    text(x + 18, my - 7, ref, 11.5, MUT, "start")
    text(x + 18, my + 9, val, 11.5, MUT, "start")


def earth(x, y, color=GREEN):
    line(x, y, x, y + 16, color, 2.2)
    for i, wd in enumerate((22, 14, 7)):
        yy = y + 16 + i * 6
        line(x - wd / 2, yy, x + wd / 2, yy, color, 2.2)
    text(x + 16, y + 20, "PE", 11.5, color, "start")


def header(px, py, w, title, accent=BLUE):
    add(f'<rect x="{px:.1f}" y="{py:.1f}" width="{w:.1f}" height="34" '
        f'rx="10" fill="{accent}" opacity="0.10"/>')
    add(f'<rect x="{px:.1f}" y="{py:.1f}" width="8" height="34" rx="3" '
        f'fill="{accent}"/>')
    text(px + 20, py + 17, title, 16.5, INK, "start", "700")


def panel(x, y, w, h, title, accent=BLUE):
    rect(x, y, w, h, PANEL, BORDER, 1.6, 12)
    header(x, y, w, title, accent)


def bullets(x, y, lines, size=13.2, lh=21, color=INK, bcolor=BLUE):
    cy = y
    for ln in lines:
        add(f'<circle cx="{x + 3:.1f}" cy="{cy:.1f}" r="2.7" fill="{bcolor}"/>')
        text(x + 14, cy, ln, size, color, "start")
        cy += lh
    return cy


# ---------------------------------------------------------------- zemin
add(f'<rect x="0" y="0" width="{W}" height="{H}" fill="{BG}"/>')

text(48, 56, "220 V / 30 W HAVYA — ARDUINO ISI KONTROL MODÜLÜ", 31, INK, "start", "800")
text(50, 94, "BTA16 TRIAC + MOC3063 sıfır-geçiş optokuplör + Arduino Uno + K-tipi termokupl (opsiyonel). "
             "Açık çevrim güç kontrolü veya kapalı çevrim PID.", 15.5, MUT, "start")
text(50, 118, "Bağlantı şeması — net etiketleri aynı isimli noktaları birbirine bağlar. "
              "Renk: kırmızı = 220 V AC, mavi = 5 V DC, yeşil = sinyal/net.", 12.8, MUT, "start")

# ================================================================ PANEL 1
panel(40, 150, 430, 300, "1 · 220 V GİRİŞ + KORUMA", RED)

rect(60, 210, 90, 150, "#ffffff", INK, 1.8, 8)
text(105, 224, "J1", 14, INK, "middle", "700")
text(105, 240, "220 V AC", 11.5, MUT, "middle")
for yy, nm in ((255, "L"), (290, "N"), (325, "PE")):
    text(78, yy, nm, 12, INK, "start", "700")
    line(120, yy, 150, yy, RED if nm != "PE" else GREEN, LWM)
    add(f'<circle cx="150" cy="{yy}" r="4.2" fill="{RED if nm != "PE" else GREEN}"/>')
text(105, 348, "3 telli", 10.5, MUT, "middle")

fuse_h(150, 240, 255, "F1", "250 mA (T)")
dot(240, 255, RED)
line(240, 255, 300, 255, RED, LWM)

line(150, 290, 420, 290, RED, LWM)

mov_v(300, 255, 290, "MOV1", "275 V")
dot(300, 255, RED)
dot(300, 290, RED)
cap_v(370, 255, 290, "C1", "100 nF X2", RED, "right")
dot(370, 255, RED)
dot(370, 290, RED)

flag(420, 255, "L_F", "right", RED)
flag(420, 290, "N", "right", RED)
flag(420, 325, "PE", "right", GREEN)
line(150, 325, 240, 325, GREEN, LWS)
earth(240, 325)
line(240, 325, 420, 325, GREEN, LWS)
dot(240, 325, GREEN)

text(60, 392, "Sigorta daima L hattında; nötr anahtarlanmaz.", 12.2, MUT)
text(60, 412, "MOV + X2: şebeke darbesi ve EMI bastırma.", 12.2, MUT)
text(60, 432, "PE → metal kutu ve havya ucu (3 telli ise).", 12.2, MUT)

# ================================================================ PANEL 2
panel(490, 150, 350, 340, "2 · 5 V BESLEME (HLK-PM01)", BLUE)

rect(520, 250, 180, 118, "#ffffff", INK, 1.8, 10)
text(610, 270, "HLK-PM01", 15, INK, "middle", "700")
text(610, 291, "AC 90–264 V", 11.5, MUT, "middle")
text(610, 309, "5 V / 0,6 A", 11.5, MUT, "middle")
text(610, 327, "izole çıkış", 11.5, MUT, "middle")
text(610, 347, "3 W", 11.5, MUT, "middle")

line(560, 250, 560, 235, RED, LWM)
flag(560, 235, "L_F", "up", RED)
line(640, 250, 640, 235, RED, LWM)
flag(640, 235, "N", "up", RED)

# +5V cikisi -> D1 -> ray
line(620, 368, 620, 400, BLUE, LWL)
line(620, 400, 650, 400, BLUE, LWL)
poly([(650, 391), (650, 409), (668, 400), (650, 391)], INK, 1.5, "#ffffff")
line(668, 391, 668, 409, INK, 2.4)
line(668, 400, 800, 400, BLUE, LWL)
text(668, 382, "D1  1N5819", 11, MUT, "middle")

# GND rayi
line(540, 368, 540, 440, BLUE, LWL)
line(540, 440, 800, 440, INK, LWL)

# C2 / C3
cap_v(720, 400, 440, "C2", "470 µF", BLUE, "below")
cap_v(770, 400, 440, "C3", "100 nF", BLUE, "below")
dot(720, 400, BLUE)
dot(720, 440, INK)
dot(770, 400, BLUE)
dot(770, 440, INK)

flag(800, 400, "+5V", "up", BLUE)
flag(800, 440, "GND", "up", GREEN)
text(505, 484, "D1: USB beslemesini OR'lar.", 10.5, MUT)

# ================================================================ PANEL 3
panel(850, 150, 550, 490, "3 · TRIAC GÜÇ KATI + HAVYA SOKETİ", ORANGE)

rect(890, 257, 135, 126, "#ffffff", INK, 1.8, 10)
text(957, 287, "BTA16-600B", 14, INK, "middle", "700")
text(957, 309, "16 A / 600 V", 11.5, MUT, "middle")
text(957, 331, "TRIAC", 11.5, MUT, "middle")
text(957, 356, "MT2 ↑ / MT1 ↓", 11, INK, "middle")

line(957, 257, 957, 232, ORANGE, LWM)
flag(957, 232, "L_F", "up", RED)
line(957, 383, 957, 408, ORANGE, LWM)
flag(957, 408, "J2_L", "down", ORANGE)

# gate: saga sonra asagi (soket flag'lariyla cakismasin)
line(1025, 320, 1055, 320, GREEN, LWS)
line(1055, 320, 1055, 400, GREEN, LWS)
flag(1055, 405, "GATE", "down", GREEN)

# Havya soketi
rect(1150, 210, 170, 190, "#ffffff", INK, 1.8, 10)
text(1235, 234, "J2 · HAVYA", 14, INK, "middle", "700")
text(1235, 253, "SOKETİ", 14, INK, "middle", "700")
for yy, nm in ((285, "1  L (anahtarlı)"), (315, "2  N"), (345, "3  PE")):
    text(1162, yy, nm, 11.5, INK, "start")
    line(1150, yy, 1135, yy, ORANGE, LWS)
flag(1135, 285, "J2_L", "left", ORANGE)
flag(1135, 315, "N", "left", RED)
flag(1135, 345, "PE", "left", GREEN)
text(1235, 375, "220 V / 30 W", 11, MUT, "middle")

# MOC3063
rect(980, 452, 140, 120, "#ffffff", INK, 1.8, 10)
text(1050, 474, "MOC3063", 14, INK, "middle", "700")
text(1050, 493, "sıfır-geçiş", 11, MUT, "middle")
text(1050, 510, "optotriak", 11, MUT, "middle")
text(1050, 534, "1 ←   → 4", 11, INK, "middle")
text(1050, 554, "2 ←   → 6", 11, INK, "middle")

# pin 1 -> R1 -> D5
line(980, 480, 958, 480, GREEN, LWS)
resistor_h(918, 958, 480, "R1", "330 Ω", GREEN, "above")
flag(918, 480, "D5", "left", GREEN)

# pin 2 -> GND
line(980, 540, 952, 540, GREEN, LWS)
flag(952, 540, "GND", "left", GREEN)

# pin 4 -> R2 -> GATE  (MOC3063: 6 -> MT2/L_F, 4 -> gate)
line(1120, 480, 1145, 480, GREEN, LWS)
resistor_h(1145, 1188, 480, "R2", "360 Ω", GREEN, "above")
flag(1188, 480, "GATE", "right", GREEN)

# pin 6 -> L_F (MT2)
line(1120, 540, 1142, 540, ORANGE, LWS)
flag(1142, 540, "L_F", "right", RED)

# gate bleeder
flag(1295, 450, "GATE", "up", GREEN)
resistor_v(1295, 462, 502, "R4", "1 kΩ", GREEN, "left")
flag(1295, 516, "J2_L", "down", ORANGE)

# snubber
flag(1340, 450, "L_F", "up", RED)
resistor_v(1340, 462, 502, "R3", "100 Ω", ORANGE, "right")
cap_v(1340, 514, 554, "C4", "100 nF", ORANGE, "right")
flag(1340, 568, "J2_L", "down", ORANGE)

text(870, 600, "⚠ 220 V CANLI — fişi çekmeden dokunma. 30 W için soğutucu gerekmez.", 13, RED, "start", "700")

# ================================================================ PANEL 4
panel(40, 620, 430, 400, "4 · ARDUINO UNO KONTROLCÜ", BLUE)

rect(120, 700, 240, 250, "#ffffff", INK, 1.9, 12)
text(240, 724, "ARDUINO UNO R3", 14.5, INK, "middle", "700")
text(240, 744, "ATmega328P · 16 MHz", 11, MUT, "middle")
text(240, 762, "USB-B / ICSP", 11, MUT, "middle")

left_pins = [("D2", 792), ("D3", 820), ("D4", 848), ("D5", 876), ("D6", 904), ("D7", 932)]
for nm, yy in left_pins:
    text(130, yy, nm, 12, INK, "start", "700")
    line(120, yy, 100, yy, GREEN, LWS)
    flag(100, yy, nm, "left", GREEN)

right_pins = [("D10", 792), ("D12", 820), ("D13", 848), ("A4", 876), ("A5", 904)]
for nm, yy in right_pins:
    text(350, yy, nm, 12, INK, "end", "700")
    line(360, yy, 380, yy, GREEN, LWS)
    flag(380, yy, nm, "right", GREEN)

line(200, 950, 200, 972, BLUE, LWL)
flag(200, 972, "+5V", "down", BLUE)
line(280, 950, 280, 972, BLUE, LWL)
flag(280, 972, "GND", "down", GREEN)

text(62, 968, "Uno 5 V pinine HLK +5V (VIN değil); D0/D1 boş.", 11.5, MUT)

# ================================================================ PANEL 5
panel(490, 620, 450, 540, "5 · KULLANICI ARAYÜZÜ", VIOLET)

rect(520, 700, 170, 160, "#ffffff", INK, 1.8, 10)
text(605, 722, "KY-040", 14, INK, "middle", "700")
text(605, 740, "döner enkoder", 11, MUT, "middle")
for yy, nm in ((768, "CLK"), (796, "DT"), (824, "SW"), (852, "+"), (880, "GND")):
    text(530, yy, nm, 12, INK, "start")
    line(690, yy, 712, yy, GREEN, LWS)
    flag(712, yy, {"CLK": "D2", "DT": "D3", "SW": "D4", "+": "+5V", "GND": "GND"}[nm],
         "right", BLUE if nm == "+" else GREEN)

rect(520, 930, 170, 150, "#ffffff", INK, 1.8, 10)
text(605, 952, "SSD1306", 14, INK, "middle", "700")
text(605, 970, "0,96\" OLED I2C", 11, MUT, "middle")
for yy, nm in ((998, "SDA"), (1024, "SCL"), (1050, "VCC"), (1076, "GND")):
    text(530, yy, nm, 12, INK, "start")
    line(690, yy, 712, yy, GREEN, LWS)
    flag(712, yy, {"SDA": "A4", "SCL": "A5", "VCC": "+5V", "GND": "GND"}[nm],
         "right", BLUE if nm == "VCC" else GREEN)

# Durum LED
flag(748, 760, "D7", "left", GREEN)
line(761, 760, 778, 760, GREEN, LWS)
resistor_h(778, 818, 760, "R5", "1 kΩ", GREEN, "above")
line(818, 760, 840, 760, GREEN, LWS)
poly([(840, 752), (856, 768), (840, 768), (840, 752)], GREEN, 1.5, GREEN)
line(856, 752, 856, 768, GREEN, 2.4)
line(856, 760, 900, 760, GREEN, LWS)
line(900, 760, 900, 800, GREEN, LWS)
flag(900, 804, "GND", "down", GREEN)
text(878, 726, "LED", 11, MUT, "middle")

# Buzzer
flag(748, 900, "D6", "left", GREEN)
line(761, 900, 800, 900, GREEN, LWS)
add('<circle cx="812" cy="900" r="12" fill="#ffffff" stroke="#111827" stroke-width="1.8"/>')
add('<path d="M806 894 A 9 9 0 0 1 818 894" fill="none" stroke="#111827" stroke-width="1.6"/>')
line(824, 900, 900, 900, GREEN, LWS)
line(900, 900, 900, 936, GREEN, LWS)
flag(900, 940, "GND", "down", GREEN)
text(812, 872, "BZ1", 12, MUT, "middle")

# ================================================================ PANEL 6
panel(980, 620, 430, 380, "6 · TERMOKUPL (OPSİYONEL)", GREEN)

rect(1060, 700, 180, 190, "#ffffff", INK, 1.8, 10)
text(1150, 722, "MAX6675", 14, INK, "middle", "700")
text(1150, 740, "K-tipi amplifikatör", 11, MUT, "middle")
for yy, nm in ((772, "VCC"), (800, "GND"), (828, "SCK"), (856, "CS"), (884, "SO")):
    text(1072, yy, nm, 12, INK, "start")
    line(1060, yy, 1038, yy, GREEN, LWS)
    flag(1038, yy, {"VCC": "+5V", "GND": "GND", "SCK": "D13",
                    "CS": "D10", "SO": "D12"}[nm], "left",
         BLUE if nm == "VCC" else GREEN)

line(1240, 772, 1275, 772, ORANGE, LWS)
line(1240, 828, 1275, 828, ORANGE, LWS)
line(1275, 772, 1300, 800, ORANGE, LWS)
line(1275, 828, 1300, 800, ORANGE, LWS)
dot(1300, 800, ORANGE, 4)
text(1306, 800, "K tipi", 11.5, MUT, "start")
text(1240, 748, "T+", 11, INK, "middle")
text(1240, 852, "T−", 11, INK, "middle")

text(1000, 918, "Yalnız ucu izole ve topraklı havyada!", 12.5, RED, "start", "700")
text(1000, 940, "Aksi halde MAX6675 ve Arduino şebeke", 11.5, MUT)
text(1000, 958, "potansiyeline gelir → ölümcül risk.", 11.5, MUT)
text(1000, 980, "Termokupl yoksa: açık çevrim (güç %) modu.", 11.5, GREEN)

# ================================================================ PANEL 7
panel(1430, 150, 450, 1010, "7 · GÜVENLİK / ÖZET / MALİYET", RED)

text(1452, 200, "GÜVENLİK", 14, RED, "start", "700")
bullets(1452, 224, [
    "220 V ölümcüldür. Fişi çek, deşarj et.",
    "RCD + izolasyon trafosu ile ilk test.",
    "Şebeke–5 V arası ≥ 6 mm mesafe.",
    "PE → metal kutu ve havya ucu.",
    "Sigorta L'de; nötr anahtarlanmaz.",
    "İlk açılış: seri 60 W ampul.",
    "Termokupl ucu izole değilse bağlama.",
    "Kart üzerinde 220 V bölgesi kapalı olsun.",
], 12.4, 20, INK, RED)

text(1452, 412, "BAĞLANTI ÖZETİ", 14, BLUE, "start", "700")
rows = [
    ("D2", "enkoder CLK"),
    ("D3", "enkoder DT"),
    ("D4", "enkoder SW"),
    ("D5", "MOC3063 (TRIAC)"),
    ("D6", "buzzer"),
    ("D7", "durum LED"),
    ("D10", "MAX6675 CS"),
    ("D12", "MAX6675 SO"),
    ("D13", "MAX6675 SCK"),
    ("A4", "OLED SDA"),
    ("A5", "OLED SCL"),
]
yy = 438
for pin, islev in rows:
    text(1452, yy, pin, 12.2, INK, "start", "700")
    text(1508, yy, islev, 12.2, MUT, "start")
    yy += 20

text(1452, 688, "NET ETİKETLERİ", 14, GREEN, "start", "700")
net_rows = [
    ("L_F", "sigortalı faz (220 V)"),
    ("N", "nötr"),
    ("PE", "toprak"),
    ("J2_L", "TRIAC çıkışı / havya L"),
    ("GATE", "TRIAC kapı"),
    ("+5V", "HLK 5 V"),
    ("GND", "ortak 0 V"),
]
yy = 714
for a, b in net_rows:
    text(1452, yy, a, 12.2, GREEN, "start", "700")
    text(1508, yy, b, 12.2, MUT, "start")
    yy += 20

text(1452, 872, "MALİYET (yaklaşık)", 14, ORANGE, "start", "700")
text(1452, 896, "Uno + güç katı + PCB:   ~ 640 TL", 12.2, INK)
text(1452, 916, "Termokupl + MAX6675:     ~ 150 TL", 12.2, INK)
text(1452, 936, "OLED + enkoder:          ~ 100 TL", 12.2, INK)
text(1452, 956, "Kutu + kablaj:           ~ 140 TL", 12.2, INK)
text(1452, 980, "Toplam (havya hariç):   ~ 1030 TL", 12.2, INK, "start", "700")

text(1452, 1020, "NOT: Bu deneysel eğitim projesidir;", 12, MUT)
text(1452, 1040, "CE/UL sertifikası veya üretim onayı yoktur.", 12, MUT)
text(1452, 1060, "Ticari bir ısı kontrollü havya daha güvenli", 12, MUT)
text(1452, 1080, "ve genelde daha ucuz olabilir.", 12, MUT)
text(1452, 1114, "REV A · 2026-12-12 · Elektronik Akademi", 11.5, MUT)

# ---------------------------------------------------------------- alt lejant
line(48, 1148, 1872, 1148, BORDER, 1.2)
text(48, 1170, "Lejant:", 12, INK, "start", "700")
line(112, 1170, 142, 1170, RED, LWM)
text(148, 1170, "220 V AC", 12, MUT)
line(240, 1170, 270, 1170, BLUE, LWL)
text(276, 1170, "5 V DC", 12, MUT)
line(360, 1170, 390, 1170, GREEN, LWS)
text(396, 1170, "sinyal / net", 12, MUT)
text(520, 1170, "Aynı isimli net etiketi = aynı elektriksel nokta.", 12, MUT)

svg = ('<?xml version="1.0" encoding="UTF-8"?>\n'
       f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
       f'viewBox="0 0 {W} {H}">' + "\n".join(S) + "</svg>")

# utf-8-sig => BOM: Chrome/Edge yerel SVG'yi UTF-8 cozer, Turkce harfler bozulmaz.
with open("sema.svg", "w", encoding="utf-8-sig", newline="\n") as f:
    f.write(svg)
print("yazildi: sema.svg", len(svg), "bayt")
