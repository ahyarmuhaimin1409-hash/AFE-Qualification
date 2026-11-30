"""
AG-EQE-02 – Model analitis INDEPENDEN (persamaan, tidak membaca SPICE).
 Rasio cermin:  IOUT = IREF * (W/L)out/(W/L)ref           (MODEL-ASSUMED, di dalam batas perangkat)
 Daya diam:     PQ = VDD * (IREF + sum(IOUT) + overhead)
 Compliance (DETERMINISTIK, bergantung VDS):
     V >= VOV : I = Inom*(1 + lam*(V - VGSref))            (kemiringan ro berhingga)
     V <  VOV : I = Inom*(1+lam*(V-VGSref))*(2V/VOV - (V/VOV)^2)  (triode: kehilangan operasi)
 Startup jalur bias: t(0.1%) = RBIAS*CBIAS*ln(1000)
 Mismatch (ACAK, estimasi pembelajaran): |dI/I| ~ 2|dVTH|/VOV  -- BUKAN jaminan proses
"""
import os, json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); FIG = os.path.join(H, "..", "fig"); os.makedirs(FIG, exist_ok=True)
VDD, IREF, OVH, LAM, VOV, VGS = 3.3, 20e-6, 10e-6, 0.1, 0.2, 0.65
RB, CB = 50e3, 50e-12
res = {}
ratios = {"A": 1, "B": 2, "C": 5}
itot = IREF + sum(k * IREF for k in ratios.values()) + OVH
res.update(I_supply_uA=itot * 1e6, P_uW=VDD * itot * 1e6, marginC_mV=(0.30 - 0.25) * 1e3,
           tau_us=RB * CB * 1e6, t01_us=RB * CB * np.log(1000) * 1e6,
           mismatch_pct=2 * 5e-3 / VOV * 100, tau_f22_us=RB * 150e-12 * 1e6, t01_f22_us=RB * 150e-12 * np.log(1000) * 1e6,
           RBmax_f22_k=20e-6 / (150e-12 * np.log(1000)) / 1e3, t01_fix_us=15e3 * 150e-12 * np.log(1000) * 1e6)
def Iout(V, Inom=100e-6, vov=VOV, vgs=VGS):
    V = np.asarray(V, float); sat = Inom * (1 + LAM * (V - vgs))
    tri = sat * (2 * V / vov - (V / vov) ** 2)
    return np.where(V >= vov, sat, np.maximum(tri, 0))
res["IC_at_0p30_uA"] = float(Iout(0.30)) * 1e6; res["IC_at_0p15_uA"] = float(Iout(0.15)) * 1e6
res["IC_at_0p15_fix_uA"] = float(Iout(0.15, vov=0.1, vgs=0.55)) * 1e6
fig, ax = plt.subplots(2, 2, figsize=(10, 7))
k = np.arange(1, 11)
ax[0, 0].bar(k, k * IREF * 1e6, color="#7aa6d6"); ax2 = ax[0, 0].twinx()
ax2.plot(k, VDD * (IREF + k * IREF) * 1e6, "r.-"); ax2.set_ylabel("P cabang+ref [µW]", color="r")
ax[0, 0].set_xlabel("rasio cermin (W/L)out/(W/L)ref"); ax[0, 0].set_ylabel("IOUT [µA]")
ax[0, 0].set_title(f"Sweep rasio. Anggaran total: {itot*1e6:.0f} µA → {VDD*itot*1e6:.0f} µW")
V = np.linspace(0, 1.5, 600)
ax[0, 1].plot(V, Iout(V) * 1e6, label="cabang C, VOV 0.2 V")
ax[0, 1].plot(V, Iout(V, vov=0.1, vgs=0.55) * 1e6, "--", label="perbaikan F2.1: VOV 0.1 V")
ax[0, 1].axhspan(95, 105, color="g", alpha=0.15, label="pita ±5 %")
ax[0, 1].axvline(0.25, color="k", ls=":", label="batas compliance 0.25 V"); ax[0, 1].axvline(0.30, color="b", ls=":", label="VO,C nominal 0.30 V")
ax[0, 1].axvline(0.15, color="r", ls=":", label="F2.1: 0.15 V")
ax[0, 1].set_ylim(0, 115); ax[0, 1].set_xlabel("VOUT [V]"); ax[0, 1].set_ylabel("IOUT,C [µA]")
ax[0, 1].set_title("Compliance: kemiringan ro (landai) vs triode (jatuh)"); ax[0, 1].legend(fontsize=6)
cb = np.logspace(np.log10(10e-12), np.log10(300e-12), 200)
t = RB * cb * np.log(1000) * 1e6
ax[1, 0].loglog(cb * 1e12, t, label="RBIAS 50 kΩ"); ax[1, 0].loglog(cb * 1e12, 15e3 * cb * np.log(1000) * 1e6, label="RBIAS 15 kΩ (perbaikan)")
ax[1, 0].axhline(20, color="r", ls="--", label="target 20 µs")
ax[1, 0].fill_between(cb * 1e12, 0.1, 20, color="g", alpha=0.1)
for c, m in [(50, "o"), (150, "s")]: ax[1, 0].plot(c, RB * c * 1e-12 * np.log(1000) * 1e6, "k" + m)
ax[1, 0].set_xlabel("CBIAS [pF]"); ax[1, 0].set_ylabel("t settling 0.1 % [µs]"); ax[1, 0].set_title("Sweep CBIAS: PASS di bawah garis merah (orde-1)"); ax[1, 0].legend(fontsize=7)
vov = np.linspace(0.05, 0.4, 200)
ax[1, 1].plot(vov, 2 * 5e-3 / vov * 100, label="ACAK: 2·ΔVTH/VOV, ΔVTH = 5 mV")
ax[1, 1].plot(vov, np.abs(LAM * (0.30 - (0.45 + vov))) * 100, label="DETERMINISTIK: λ·(VO,C − VGSref)")
ax[1, 1].axhline(5, color="r", ls="--", label="toleransi ±5 %"); ax[1, 1].axvline(0.2, color="gray", ls=":")
ax[1, 1].set_xlabel("VOV [V]"); ax[1, 1].set_ylabel("|ΔI/I| [%]"); ax[1, 1].set_title("Dua mekanisme galat yang berbeda"); ax[1, 1].legend(fontsize=7); ax[1, 1].set_ylim(0, 25)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "py_model_bab2.png"), dpi=150); plt.close(fig)
json.dump(res, open(os.path.join(H, "model_bab2_results.json"), "w"), indent=2)
for a, b in res.items(): print(f"{a:20s} {b:.5g}")
