"""Plot CSV hasil ngspice Bab 2."""
import os, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); SP = os.path.join(H, "..", "spice"); FIG = os.path.join(H, "..", "fig")
def load(n):
    p = os.path.join(SP, n); hdr = open(p).readline().split(); d = np.loadtxt(p, skiprows=1)
    return {h: d[:, i] for i, h in enumerate(hdr)}
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
for n, lab in [("b2_q4_op_compliance", "nominal (W/L 5, VOV≈0.19 V)"), ("b2_f21_fix_vov100m", "perbaikan F2.1 (W×4, VOV≈0.10 V)")]:
    d = load(n + "_compliance.csv"); v = d["v-sweep"]; i = d["icsw"] * 1e6
    ax[0].plot(v, i, label=lab)
    m = v > 0.05; ax[1].plot(v[m][1:], np.diff(v[m]) / np.diff(i[m] * 1e-6) / 1e3, label=lab)
ax[0].axhspan(95, 105, color="g", alpha=0.15, label="pita ±5 %"); ax[0].axvline(0.25, color="k", ls=":"); ax[0].axvline(0.15, color="r", ls=":"); ax[0].axvline(0.30, color="b", ls=":")
ax[0].set_xlabel("VO,C [V]"); ax[0].set_ylabel("IOUT,C [µA]"); ax[0].set_title("SPICE .dc compliance cabang C"); ax[0].legend(fontsize=7); ax[0].set_ylim(0, 115)
ax[1].set_yscale("log"); ax[1].set_xlabel("VO,C [V]"); ax[1].set_ylabel("r_out lokal = dV/dI [kΩ]"); ax[1].set_title("Resistansi output lokal (ro) vs triode"); ax[1].legend(fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "spice_compliance.png"), dpi=150); plt.close(fig)
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
for n, lab in [("b2_q4_startup", "nominal 50k/50p"), ("b2_f22_cbias150p", "F2.2 50k/150p"), ("b2_f22_fix_rbias15k", "fix 15k/150p"), ("b2_f23_no_startup", "F2.3 tanpa startup")]:
    d = load(n + ".csv"); t = d["time"] * 1e6
    ax[0].plot(t, d["ic"] * 1e6, label=lab); ax[1].plot(t, d["v(vbd)"], label=lab)
ax[0].axvline(20, color="r", ls="--"); ax[1].axvline(20, color="r", ls="--")
ax[0].axhspan(97.42 * 0.95, 97.42 * 1.05, color="g", alpha=0.15)
ax[0].set_xlabel("t [µs]"); ax[0].set_ylabel("IOUT,C [µA]"); ax[0].set_title("Startup: arus cabang C (pita ±5 % hijau)"); ax[0].legend(fontsize=7); ax[0].set_xlim(0, 80)
ax[1].set_xlabel("t [µs]"); ax[1].set_ylabel("VBIAS terdistribusi [V]"); ax[1].set_title("Startup: node bias terdistribusi"); ax[1].legend(fontsize=7); ax[1].set_xlim(0, 80)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "spice_startup.png"), dpi=150); plt.close(fig)
fig, ax = plt.subplots(figsize=(6.2, 3.6))
d = load("b2_q4_startup.csv"); t = d["time"] * 1e6
ax.plot(t, d["v(vbn)"], label="VBN (node referensi)"); ax.plot(t, d["v(vbd)"], label="VBD (setelah RBIAS)"); ax.plot(t, d["iref"] * 1e6 / 40, label="IREF / 40 µA")
ax.set_xlim(0, 30); ax.set_xlabel("t [µs]"); ax.set_title("Divergensi: node referensi ikut turun saat mengisi CBIAS"); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "spice_ref_loading.png"), dpi=150); plt.close(fig)
print("ok")
