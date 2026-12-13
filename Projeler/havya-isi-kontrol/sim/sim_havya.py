# -*- coding: utf-8 -*-
"""30 W / 220 V havya + BTA16 burst-fire + PID: termal model ve grafikler.

Model: iki dugumlu (rezistans telı -> uç) dogrusal termal ag.
  Ch * dTh/dt = P(t) - k_ht*(Th - Tt) - k_ha*(Th - Ta)
  Ct * dTt/dt =          k_ht*(Th - Tt) - k_ta*(Tt - Ta)
P(t) = guc_orani * 30 W, burst-fire penceresi 1 s.

Cikti: cikti/*.png + cikti/sonuc.json
"""
from __future__ import annotations

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cikti")
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ model
P_NOM = 30.0          # W, 220 V
TA = 25.0             # ortam
CH = 1.5              # J/K, rezistans telı (hizli)
CT = 9.0             # J/K, uç (yavas)
K_HT = 1.20           # W/K, tel <-> uç
K_HA = 0.018          # W/K, tel -> ortam
K_TA = 0.058          # W/K, uç -> ortam
DT = 0.02             # s

C_MAINS = "#b91c1c"
C_TIP = "#c2410c"
C_BLUE = "#1d4ed8"
C_GREEN = "#15803d"
C_MUT = "#6b7280"
C_GRID = "#e5e7eb"


def simulate(power_fn, t_end, ta=TA, dt=DT, t0=None):
    """power_fn(t) -> 0..1. Donus: t, Th, Tt."""
    n = int(t_end / dt) + 1
    t = np.arange(n) * dt
    th = np.empty(n)
    tt = np.empty(n)
    th[0] = ta if t0 is None else t0[0]
    tt[0] = ta if t0 is None else t0[1]
    for i in range(1, n):
        p = power_fn(t[i - 1]) * P_NOM
        dth = (p - K_HT * (th[i - 1] - tt[i - 1]) - K_HA * (th[i - 1] - ta)) / CH
        dtt = (K_HT * (th[i - 1] - tt[i - 1]) - K_TA * (tt[i - 1] - ta)) / CT
        th[i] = th[i - 1] + dth * dt
        tt[i] = tt[i - 1] + dtt * dt
    return t, th, tt


def steady_temp(duty):
    """Verilen guc oraninda kararli uç sicakligi (analitik)."""
    # Kararli halde: P = (K_HA+K_TA)*(Tt-Ta) + K_HA*K_HT/(K_HT+K_HA)*(Tt-Ta)
    k_eff = (K_HA + K_TA) + K_HA * K_TA / K_HT
    return TA + duty * P_NOM / k_eff


def duty_for(temp):
    k_eff = (K_HA + K_TA) + K_HA * K_TA / K_HT
    return (temp - TA) * k_eff / P_NOM


def burst_power(duty, window=1.0, t_off=0.0):
    return lambda t: 1.0 if ((t - t_off) % window) < duty * window else 0.0


# ------------------------------------------------------------------ PID
class PID:
    def __init__(self, kp, ki, kd, umin=0.0, umax=1.0, tau_d=2.0):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.umin, self.umax = umin, umax
        self.tau_d = tau_d
        self.i = 0.0
        self.d_f = 0.0
        self.prev_meas = None

    def step(self, sp, meas, dt):
        err = sp - meas
        p = self.kp * err
        # kosullu integrasyon (anti-windup)
        self.i += self.ki * err * dt
        # olcumun turevi (setpoint kick yok) + alçak geçiren
        if self.prev_meas is None:
            d_raw = 0.0
        else:
            d_raw = -(meas - self.prev_meas) / dt
        self.prev_meas = meas
        a = dt / (self.tau_d + dt)
        self.d_f += a * (d_raw - self.d_f)
        u = p + self.i + self.kd * self.d_f
        u = max(self.umin, min(self.umax, u))
        # geri hesaplama: doyumda integrali geri al
        if (u >= self.umax and err > 0) or (u <= self.umin and err < 0):
            self.i -= self.ki * err * dt
        return u


def run_pid(sp, kp, ki, kd, t_end=900.0, dt=0.1, ta=TA, sensor_tau=0.8):
    pid = PID(kp, ki, kd)
    n = int(t_end / dt) + 1
    t = np.arange(n) * dt
    tt = np.empty(n)
    th = np.empty(n)
    uu = np.empty(n)
    meas_arr = np.empty(n)
    th[0] = tt[0] = ta
    meas = ta
    for i in range(1, n):
        u = pid.step(sp, meas, dt)
        # burst-fire: 1 s pencerede ortalama = u
        p = u * P_NOM
        dth = (p - K_HT * (th[i - 1] - tt[i - 1]) - K_HA * (th[i - 1] - ta)) / CH
        dtt = (K_HT * (th[i - 1] - tt[i - 1]) - K_TA * (tt[i - 1] - ta)) / CT
        th[i] = th[i - 1] + dth * dt
        tt[i] = tt[i - 1] + dtt * dt
        uu[i] = u
        # termokupl/MAX6675 gecikmesi (1. mertebe)
        meas += (tt[i] - meas) * dt / sensor_tau
        meas_arr[i] = meas
    return t, th, tt, uu, meas_arr


# ------------------------------------------------------------------ 1) acik cevrim
def grafik_acik_cevrim():
    fig, ax = plt.subplots(figsize=(10, 5.6), dpi=150)
    for duty, col in ((0.25, "#93c5fd"), (0.50, "#3b82f6"),
                      (0.75, "#1d4ed8"), (1.00, C_MAINS)):
        t, th, tt = simulate(burst_power(duty), 900)
        ax.plot(t / 60, tt, color=col, lw=2.2, label=f"%{duty*100:.0f} güç")
        ax.plot(t / 60, th, color=col, lw=0.9, alpha=0.45)
    ax.axhline(25, color=C_MUT, lw=0.8, ls=":")
    ax.set_xlabel("süre (dakika)")
    ax.set_ylabel("sıcaklık (°C)")
    ax.set_title("Açık çevrim burst-fire: uç sıcaklığı (koyu) ve rezistans teli (soluk)")
    ax.grid(color=C_GRID, lw=0.7)
    ax.legend(frameon=False, ncol=4, loc="upper left")
    ax.set_xlim(0, 15)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "acik_cevrim.png"))
    plt.close(fig)


# ------------------------------------------------------------------ 2) kalibrasyon
def grafik_kalibrasyon():
    duties = np.linspace(0, 1, 101)
    temps = np.array([steady_temp(d) for d in duties])
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
    ax.plot(duties * 100, temps, color=C_TIP, lw=2.4)
    hedefler = [150, 200, 250, 300, 350, 400]
    for h in hedefler:
        d = duty_for(h)
        if 0 <= d <= 1:
            ax.plot([d * 100], [h], "o", color=C_MAINS, ms=5)
            ax.annotate(f"%{d*100:.0f}", (d * 100, h), textcoords="offset points",
                        xytext=(6, -12), fontsize=8.5, color=C_MUT)
    ax.set_xlabel("güç oranı (%)")
    ax.set_ylabel("kararlı uç sıcaklığı (°C)")
    ax.set_title("Açık çevrim kalibrasyon eğrisi (30 W, 220 V, oda 25 °C)")
    ax.grid(color=C_GRID, lw=0.7)
    ax.set_xlim(0, 100)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "kalibrasyon.png"))
    plt.close(fig)


# ------------------------------------------------------------------ 3) PID
def grafik_pid(kp, ki, kd):
    sp = 320.0
    t, th, tt, uu, meas = run_pid(sp, kp, ki, kd)
    i_set = np.argmax(tt >= sp - 2)
    settle = t[i_set] if tt[i_set] >= sp - 2 else t[-1]
    overshoot = max(0.0, tt.max() - sp)
    # %2 bandinda kalma
    band = np.abs(tt - sp) > 0.02 * sp
    last_out = np.where(band)[0]
    t_settle = t[last_out[-1]] if len(last_out) else 0.0

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6.4), dpi=150,
                                   sharex=True, gridspec_kw={"height_ratios": [3, 1]})
    ax1.plot(t, tt, color=C_TIP, lw=2.2, label="uç sıcaklığı")
    ax1.plot(t, meas, color=C_BLUE, lw=1.0, alpha=0.8, label="ölçülen (termokupl)")
    ax1.axhline(sp, color=C_MUT, lw=1.0, ls="--", label=f"setpoint {sp:.0f} °C")
    ax1.axhspan(sp * 0.98, sp * 1.02, color=C_GREEN, alpha=0.08)
    ax1.set_ylabel("sıcaklık (°C)")
    ax1.set_title(f"PID kapalı çevrim yanıtı — Kp={kp}, Ki={ki}, Kd={kd}")
    ax1.grid(color=C_GRID, lw=0.7)
    ax1.legend(frameon=False, loc="lower right")
    ax1.annotate(f"aşım +{overshoot:.0f} °C", (t[np.argmax(tt)], tt.max()),
                 textcoords="offset points", xytext=(10, -4), fontsize=9, color=C_MAINS)
    ax2.plot(t, uu * 100, color=C_GREEN, lw=1.4)
    ax2.set_ylabel("güç (%)")
    ax2.set_xlabel("süre (s)")
    ax2.set_ylim(-2, 105)
    ax2.grid(color=C_GRID, lw=0.7)
    ax2.axhline(duty_for(sp) * 100, color=C_MUT, lw=0.8, ls=":")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "pid_yanit.png"))
    plt.close(fig)
    return {"kp": kp, "ki": ki, "kd": kd, "overshoot_C": round(float(overshoot), 1),
            "settle_2pct_s": round(float(t_settle), 0),
            "reach_s": round(float(settle), 0),
            "peak_C": round(float(tt.max()), 1)}


# ------------------------------------------------------------------ 4) burst dalga
def grafik_burst():
    duty = 0.40
    fig, ax = plt.subplots(figsize=(10, 3.8), dpi=150)
    # 1 s pencere, 50 Hz: 10 ms yarim dalga
    t = np.linspace(0, 2, 4000)
    on = ((t % 1.0) < duty * 1.0).astype(float)
    ax.fill_between(t, 0, on, step="post", color=C_MAINS, alpha=0.25, lw=0)
    ax.step(t, on, where="post", color=C_MAINS, lw=1.8)
    for k in range(0, 201, 20):
        ax.axvline(k / 100, color=C_GRID, lw=0.5)
    ax.set_xlabel("süre (s) — 1 s burst penceresi, %40 güç = 20 yarım dalga")
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["kapalı", "açık"])
    ax.set_ylim(-0.1, 1.15)
    ax.set_title("Burst-fire anahtarlama: MOC3063 her yarım dalgada sıfır geçişte tetikler")
    ax.grid(axis="x", color=C_GRID, lw=0.6)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "burst.png"))
    plt.close(fig)


# ------------------------------------------------------------------ 5) maliyet
def grafik_maliyet(gruplar):
    ad = list(gruplar.keys())
    de = list(gruplar.values())
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=150)
    bars = ax.barh(ad[::-1], de[::-1], color=[C_BLUE, C_GREEN, C_TIP, C_MAINS, "#7c3aed"][:len(ad)])
    for b, v in zip(bars, de[::-1]):
        ax.text(b.get_width() + 8, b.get_y() + b.get_height() / 2, f"{v:.0f} TL",
                va="center", fontsize=9.5, color="#111827")
    ax.set_xlabel("yaklaşık maliyet (TL)")
    ax.set_title("Malzeme maliyeti dağılımı (tek adet, kargo hariç)")
    ax.grid(axis="x", color=C_GRID, lw=0.7)
    ax.set_xlim(0, max(de) * 1.18)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "maliyet.png"))
    plt.close(fig)


# ------------------------------------------------------------------ PID kazançları
# Seçilmiş PI: 320 °C'de aşım yok, ±%2 bant yerleşmesi 186 s, kararlı hâlde ~%76 güç.
# Kd = 0; daha sert yanıt istenirse 0,5'e kadar türev eklenebilir (dalgalanma artar).
KP_SEC, KI_SEC, KD_SEC = 0.30, 0.003, 0.0


if __name__ == "__main__":
    grafik_acik_cevrim()
    grafik_kalibrasyon()

    kp, ki, kd = KP_SEC, KI_SEC, KD_SEC
    print(f"PID: Kp={kp} Ki={ki} Kd={kd}")
    pid_metrik = grafik_pid(kp, ki, kd)

    grafik_burst()

    maliyet = {
        "Arduino Uno R3 (klon) + USB kablo": 260,
        "TRIAC + optotriak + pasifler": 145,
        "HLK-PM01 5 V + sigorta/MOV/X2": 165,
        "OLED + enkoder + buzzer + LED": 110,
        "Termokupl + MAX6675 (opsiyonel)": 150,
        "Kutu, klemens, kablo, işçilik": 140,
        "PCB (2 katman, 150×100 mm)": 60,
    }
    grafik_maliyet(maliyet)

    # kalibrasyon tablosu
    hedef = [150, 200, 250, 300, 320, 350, 380, 400]
    tablo = [{"hedef_C": h, "guc_pct": round(duty_for(h) * 100, 1),
              "kararli_C": round(steady_temp(duty_for(h)), 1)} for h in hedef]

    sonuc = {
        "model": {"P_nom_W": P_NOM, "Ta_C": TA, "Ch_J_K": CH, "Ct_J_K": CT,
                  "k_ht_W_K": K_HT, "k_ha_W_K": K_HA, "k_ta_W_K": K_TA,
                  "tau_isinma_s": round(CT / (K_TA + K_HA * K_HT / (K_HT + K_HA)), 0)},
        "kalibrasyon": tablo,
        "pid": pid_metrik,
        "maliyet_TL": maliyet,
        "toplam_TL": int(sum(maliyet.values())),
        "toplam_termokuplsuz_TL": int(sum(maliyet.values()) - maliyet["Termokupl + MAX6675 (opsiyonel)"]),
        "not": "Termal model temsilidir; gerçek havyanın ısınma eğrisi ölçülerek katsayılar güncellenmelidir.",
    }
    with open(os.path.join(OUT, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=2)

    print(json.dumps(sonuc, ensure_ascii=False, indent=2))
    print("grafikler:", os.listdir(OUT))
