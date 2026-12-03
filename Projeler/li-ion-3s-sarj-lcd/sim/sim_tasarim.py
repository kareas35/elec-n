"""3S Li-Ion sarj devresi - sayisal simulasyon ve grafikler.

Bu betik ngspice gerektirmez; numpy/scipy/matplotlib ile calisir.
Urettigi grafikler sim/cikti/ klasorune yazilir.

  1) sarj_profili.png : on-sarj -> CC (2.0 A) -> CV (12.60 V) -> sonlanma
  2) buck_dalga.png   : 600 kHz senkron buck, bobin akimi ve cikis dalgasi
  3) ts_pencere.png   : 103AT NTC + TS agi, sicaklik penceresi
  4) verim_egrisi.png : tahmini verim / kayip dagilimi

Model varsayimlari egitim amaclidir; gercek pil ve MOSFET
davranisi sicaklik, yaslanma ve toleranslarla degisir.
"""
import os

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cikti")
os.makedirs(OUT, exist_ok=True)

# ----------------------------------------------------------------------
# Devre parametreleri (design.py ile ayni)
# ----------------------------------------------------------------------
VIN = 19.0
VCHG = 12.60
ICHG = 2.00
IPRE = 0.30
ITERM = 0.30
FSW = 600e3
L = 6.8e-6
RSR = 10e-3            # R17 akim sensoru
RAC = 10e-3            # R1 giris akim sensoru
CO = 120e-6            # 2x10u + 100u
ESR = 5e-3
VBAT_MIN = 9.0
VBAT_MAX = 12.6
CAP_AH = 2.5
CELLS = 3
RINT = 0.090           # 3 x 30 mOhm paket ici direnc

VREF = 3.30
R_TS_TOP = 9.31e3
R_TS_BOT = 430e3
VLTF = 0.735 * VREF    # soguk esigi (TS yuksek)
VHTF = 0.370 * VREF    # sicak esigi (TS dusuk)
VTCO = 0.344 * VREF    # sicaklik kompanzasyonu esigi
NTC_R25 = 10e3
NTC_B = 3435.0
T25 = 298.15


def ntc_r(t_c):
    t = t_c + 273.15
    return NTC_R25 * np.exp(NTC_B * (1.0 / t - 1.0 / T25))


def ts_voltage(t_c):
    rp = 1.0 / (1.0 / ntc_r(t_c) + 1.0 / R_TS_BOT)
    return VREF * rp / (R_TS_TOP + rp)


# ----------------------------------------------------------------------
# 1) Sarj profili
# ----------------------------------------------------------------------
def sarj_profili():
    dt = 5.0
    t_end = 6 * 3600.0
    n = int(t_end / dt)
    t = np.arange(n) * dt

    soc = 0.08
    ocv = lambda s: VBAT_MIN + (VBAT_MAX - VBAT_MIN) * s
    v = np.empty(n)
    i = np.empty(n)
    mode = np.zeros(n, dtype=int)   # 0 on-sarj, 1 CC, 2 CV, 3 bitti

    for k in range(n):
        vb = ocv(soc)
        if soc <= 0.0:
            cur = 0.0
            m = 3
        elif vb < 3.0 * CELLS + 0.05:      # ~9.05 V altinda on-sarj
            cur = min(IPRE, (VCHG - vb) / RINT)
            m = 0
        elif vb >= VCHG - 1e-3:
            cur = 0.0
            m = 3
        else:
            cc = min(ICHG, (VCHG - vb) / RINT)
            cur = cc
            m = 1 if cc >= ITERM else 2
        v[k] = vb + cur * RINT
        i[k] = cur
        mode[k] = m
        # dV/dt yuk: akim * verim ~ pil gerilimine gore
        dsoc = cur / (CAP_AH * 3600.0)
        soc = min(1.0, soc + dsoc * dt)
        # sonlanma: CV ve akim esigin alti
        if m == 2 and cur <= ITERM:
            mode[k] = 3
            v[k] = vb
            i[k] = 0.0
            break

    t = t[:k + 1] / 3600.0
    v = v[:k + 1]
    i = i[:k + 1]
    mode = mode[:k + 1]

    fig, ax1 = plt.subplots(figsize=(9, 5))
    ax1.plot(t, v, color="#c0392b", lw=2.2, label="Pil gerilimi (V)")
    ax1.axhline(VCHG, ls="--", lw=1.2, color="#7f8c8d")
    ax1.text(t[-1] * 0.02, VCHG + 0.06, "CV = 12.60 V", color="#7f8c8d", fontsize=9)
    ax1.set_xlabel("Zaman (saat)")
    ax1.set_ylabel("Pil gerilimi (V)", color="#c0392b")
    ax1.tick_params(axis="y", labelcolor="#c0392b")
    ax1.set_ylim(8.6, 13.1)
    ax1.grid(alpha=0.3)

    ax2 = ax1.twinx()
    ax2.plot(t, i, color="#2471a3", lw=1.6, label="Sarj akimi (A)")
    ax2.set_ylabel("Sarj akimi (A)", color="#2471a3")
    ax2.tick_params(axis="y", labelcolor="#2471a3")
    ax2.set_ylim(-0.1, 2.3)

    for idx, txt, col in [(0, "on-sarj 0.30 A", "#f39c12"),
                          (1, "CC 2.0 A", "#1e8449"),
                          (2, "CV 12.60 V", "#8e44ad")]:
        m = mode == idx
        if m.any():
            ax1.axvspan(t[m][0], t[m][-1], color=col, alpha=0.10)

    ax1.set_title("3S Li-Ion sarj profili (BQ24610, 19 V giris)")
    fig.tight_layout()
    p = os.path.join(OUT, "sarj_profili.png")
    fig.savefig(p, dpi=160)
    plt.close(fig)
    return p, float(t[-1]), float(v[-1]), float(i.max())


# ----------------------------------------------------------------------
# 2) Buck dalga sekli
# ----------------------------------------------------------------------
def buck_dalga():
    f = FSW
    d = VCHG / VIN
    tsw = 1.0 / f
    steps = 2400
    periods = 40
    dt = tsw / steps             # 40 periyot, kararli hal
    n = steps * periods
    il = np.zeros(n)
    vc = np.zeros(n)
    vout = np.zeros(n)
    il[0] = ICHG
    vc[0] = VCHG
    vout[0] = VCHG
    for k in range(1, n):
        on = (k % steps) / steps < d
        vsw = VIN if on else 0.0
        dIl = (vsw - vout[k - 1] - il[k - 1] * RSR) / L
        il[k] = il[k - 1] + dIl * dt
        # cikis: bobin akimi - yuk akimi
        iout = (vout[k - 1] - 3.0 * 0.0) / (VCHG / ICHG)
        ic = il[k] - iout
        vc[k] = vc[k - 1] + ic / CO * dt
        vout[k] = vc[k] + ic * ESR
    t_us = np.arange(n) * dt * 1e6

    # kararli hal son 5 periyot
    sl = slice(n - steps * 5, n)
    d_il = il[sl].max() - il[sl].min()
    d_vo = vout[sl].max() - vout[sl].min()

    fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    a1.plot(t_us[sl], il[sl], color="#1e8449", lw=1.3)
    a1.set_ylabel("Bobin akimi (A)")
    a1.grid(alpha=0.3)
    a1.set_title(f"600 kHz senkron buck - L=6.8 uH, Co=120 uF "
                 f"(dIL ~ {d_il:.2f} A pk-pk)")
    a2.plot(t_us[sl], (vout[sl] - VCHG) * 1e3, color="#c0392b", lw=1.3)
    a2.set_xlabel("Zaman (us)")
    a2.set_ylabel("Cikis dalgasi (mV)")
    a2.grid(alpha=0.3)
    a2.set_title(f"Vout = 12.60 V, dalgalanma ~ {d_vo * 1e3:.1f} mV pk-pk")
    fig.tight_layout()
    p = os.path.join(OUT, "buck_dalga.png")
    fig.savefig(p, dpi=160)
    plt.close(fig)
    return p, float(d_il), float(d_vo)


# ----------------------------------------------------------------------
# 3) TS / NTC penceresi
# ----------------------------------------------------------------------
def ts_pencere():
    temps = np.linspace(-20, 80, 501)
    vts = np.array([ts_voltage(x) for x in temps])
    ratio = vts / VREF

    # esik gecislerini bul
    def cross(level, rising):
        for a, b in zip(ratio[:-1], ratio[1:]):
            if rising and a < level <= b:
                return True
        return False

    # esik gecislerini interpolasyonla bul (sicaklik artarken oran duser)
    below = np.where(ratio <= VLTF / VREF)[0]
    if len(below):
        i = below[0]
        t_cold = np.interp(VLTF / VREF, [ratio[i], ratio[i - 1]], [temps[i], temps[i - 1]]) if i else temps[0]
    else:
        t_cold = temps[-1]
    over = np.where(ratio <= VHTF / VREF)[0]
    if len(over):
        i = over[0]
        t_hot = np.interp(VHTF / VREF, [ratio[i], ratio[i - 1]], [temps[i], temps[i - 1]]) if i else temps[0]
    else:
        t_hot = temps[-1]

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(temps, ratio * 100, color="#2471a3", lw=2.2, label="TS / VREF (%)")
    ax.axhline(73.5, color="#2980b9", ls="--", lw=1.2, label="VLTF %73.5 (soguk)")
    ax.axhline(37.0, color="#c0392b", ls="--", lw=1.2, label="VHTF %37 (sicak)")
    ax.axhline(34.4, color="#8e44ad", ls=":", lw=1.2, label="VTCO %34.4")
    ax.axvspan(t_hot, t_cold, color="#27ae60", alpha=0.10)
    ax.axvline(25, color="#7f8c8d", ls=":", lw=1)
    ax.set_xlabel("NTC sicakligi (°C)")
    ax.set_ylabel("TS gerilimi / VREF (%)")
    ax.set_title(f"103AT NTC + TS agi: sarj penceresi ~ {t_hot:.0f} C ... {t_cold:.0f} C")
    ax.set_xlim(-20, 80)
    ax.grid(alpha=0.3)
    ax.legend(loc="upper right", fontsize=9)
    fig.tight_layout()
    p = os.path.join(OUT, "ts_pencere.png")
    fig.savefig(p, dpi=160)
    plt.close(fig)
    print(f"  TS penceresi: {t_hot:.1f} C ... {t_cold:.1f} C")
    print(f"  25 C'de TS = %{ts_voltage(25) / VREF * 100:.1f} VREF")
    return p, t_hot, t_cold


# ----------------------------------------------------------------------
# 4) Verim / kayip dagilimi (tahmini)
# ----------------------------------------------------------------------
def verim():
    # ana kayiplar: iletim (Rds_on 2x12 mOhm + RSR + RAC), anahtarlama, bobin DCR 25 mOhm
    p_out = VCHG * ICHG
    rds = 2 * 12e-3
    p_cond = ICHG ** 2 * (rds + RSR + RAC + 25e-3)
    p_sw = 0.5 * VIN * ICHG * 25e-9 * FSW * 2      # tr/tf + Coss kaba
    p_ctrl = 0.030                                  # BQ24610 + surme
    p_total = p_cond + p_sw + p_ctrl
    eff = p_out / (p_out + p_total)

    labels = ["MOSFET iletim", "Bobin DCR + sensorler", "Anahtarlama", "Kontrolcu"]
    vals = [ICHG ** 2 * rds, ICHG ** 2 * (RSR + RAC + 25e-3), p_sw, p_ctrl]
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    ax.barh(labels, np.array(vals) * 1e3, color=["#c0392b", "#e67e22", "#2980b9", "#7f8c8d"])
    ax.set_xlabel("Kayip (mW)")
    ax.set_title(f"Tahmini kayip dagilimi - verim ~ %{eff * 100:.1f} (2.0 A, 19 V giris)")
    ax.grid(axis="x", alpha=0.3)
    for y, v in enumerate(vals):
        ax.text(v * 1e3 + 5, y, f"{v * 1e3:.0f} mW", va="center", fontsize=9)
    fig.tight_layout()
    p = os.path.join(OUT, "verim_egrisi.png")
    fig.savefig(p, dpi=160)
    plt.close(fig)
    return p, eff, vals


if __name__ == "__main__":
    print("1) sarj profili...")
    p1, t_top, v_top, i_max = sarj_profili()
    print(f"   {p1}  (toplam {t_top:.2f} h, tepe {i_max:.2f} A, son {v_top:.2f} V)")
    print("2) buck dalgasi...")
    p2, dil, dvo = buck_dalga()
    print(f"   {p2}  (dIL {dil:.2f} A, dVo {dvo * 1e3:.1f} mV)")
    print("3) TS penceresi...")
    p3, thot, tcold = ts_pencere()
    print(f"   {p3}")
    print("4) verim...")
    p4, eff, vals = verim()
    print(f"   {p4}  (verim %{eff * 100:.1f})")
    print("bitti.")
