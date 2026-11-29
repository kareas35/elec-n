"""Astable multivibrator için el hesabını doğrulayan olay tabanlı model.

Model, 9 V besleme, 10 kOhm baz dirençleri, 100 uF çapraz kapasitörler ve
1N4148 baz-emitter kelepçe diyotları için çalışır. Kullanıcı SimulIDE
kaynağına dokunulmaz; bu dosya yalnızca fiziksel doğrulama içindir.
"""
import csv
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

VCC = 9.0
VBE = 0.7
VCE_SAT = 0.2
V_CLAMP = -0.7          # 1N4148 anot GND, katot baz
R_BASE = 10_000.0
C_CROSS = 100e-6
TAU = R_BASE * C_CROSS  # 1.0 s

# Kelepçeli: baz -0.7 V'dan 0.7 V'a dolar.
T_HALF = TAU * math.log((VCC - V_CLAMP) / (VCC - VBE))
# Kelepçesiz karşılaştırma: baz yaklaşık -8.1 V'a iner (BC547B VEBO=5 V aşılır).
V_BASE_NO_CLAMP = VBE - (VCC - VCE_SAT)
T_HALF_NO_CLAMP = TAU * math.log((VCC - V_BASE_NO_CLAMP) / (VCC - VBE))


def simulate(t_end=1.0, dt=0.002):
    rows = []
    state = 0           # 0: Q1 açık/Q2 kapalı, 1: Q2 açık/Q1 kapalı
    t_phase = 0.0
    t = 0.0
    while t <= t_end + 1e-9:
        off_base = VCC + (V_CLAMP - VCC) * math.exp(-t_phase / TAU)
        if state == 0:
            vb1, vb2 = VBE, off_base
            vc1, vc2 = VCE_SAT, VCC
        else:
            vb1, vb2 = off_base, VBE
            vc1, vc2 = VCC, VCE_SAT
        # C1: COL1 (+ taraf) -> BASE2, C2: COL2 (+ taraf) -> BASE1
        c1 = vc1 - vb2
        c2 = vc2 - vb1
        rows.append((t, vb1, vb2, vc1, vc2, c1, c2))
        t_phase += dt
        t += dt
        if t_phase >= T_HALF:
            state = 1 - state
            t_phase -= T_HALF
    return rows


def main():
    rows = simulate(t_end=4 * T_HALF)
    csv_path = os.path.join(HERE, "dalga_bicimi.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["t_s", "BASE1_V", "BASE2_V", "COL1_V", "COL2_V",
                    "C1_COL1_minus_BASE2_V", "C2_COL2_minus_BASE1_V"])
        for r in rows:
            w.writerow([round(x, 5) for x in r])

    t = [r[0] for r in rows]
    fig, ax = plt.subplots(3, 1, figsize=(11, 8), sharex=True)
    ax[0].plot(t, [r[1] for r in rows], label="BASE1")
    ax[0].plot(t, [r[2] for r in rows], label="BASE2")
    ax[0].axhline(VBE, color="#888", ls="--", lw=0.8)
    ax[0].axhline(V_CLAMP, color="#c33", ls="--", lw=0.8)
    ax[0].set_ylabel("Baz gerilimi (V)")
    ax[0].set_title("Astable multivibrator - 9 V, 10 kOhm, 100 uF, 1N4148 kelepçe")
    ax[0].legend(loc="upper right", fontsize=8)

    ax[1].plot(t, [r[3] for r in rows], label="COL1")
    ax[1].plot(t, [r[4] for r in rows], label="COL2")
    ax[1].set_ylabel("Kolektör (V)")

    ax[2].plot(t, [r[5] for r in rows], label="C1 = COL1-BASE2")
    ax[2].plot(t, [r[6] for r in rows], label="C2 = COL2-BASE1")
    ax[2].axhline(0, color="#888", lw=0.8)
    ax[2].set_ylabel("Kapasitör gerilimi (V)")
    ax[2].set_xlabel("Zaman (s)")
    ax[2].legend(loc="upper right", fontsize=8)
    for a in ax:
        a.grid(alpha=0.25)
    fig.tight_layout()
    png = os.path.join(HERE, "dalga_bicimi.png")
    fig.savefig(png, dpi=160)
    print("CSV:", csv_path)
    print("PNG:", png)
    print(f"T_half (kelepçeli) = {T_HALF:.4f} s, T_full = {2*T_HALF:.4f} s, f = {1/(2*T_HALF):.2f} Hz")
    print(f"Kelepçesiz taban ~ {V_BASE_NO_CLAMP:.2f} V, T_half = {T_HALF_NO_CLAMP:.4f} s")


if __name__ == "__main__":
    main()
