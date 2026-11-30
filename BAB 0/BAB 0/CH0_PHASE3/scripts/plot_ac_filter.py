
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# CHAPTER 0 - Q4
# AC Frequency Response Verification
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "results" / "data"
PLOTS = ROOT / "results" / "plots"

PLOTS.mkdir(parents=True, exist_ok=True)

# Signal and disturbance frequencies
F_SIGNAL = 2e3
F_NOISE = 100e3

# Candidate filter configurations
cases = [
    ("100 pF", "ac_cf_100p.csv", "blue"),
    ("1 nF", "ac_cf_1n.csv", "green"),
    ("10 nF", "ac_cf_10n.csv", "orange"),
    ("100 nF", "ac_cf_100n.csv", "red")
]

results = []

# Read SPICE data
for label, filename, color in cases:

    data = np.loadtxt(
        DATA / filename,
        skiprows=1
    )

    frequency = data[:, 0]
    gain_norm = data[:, 1]
    gain_db = data[:, 2]
    phase_deg = data[:, 3]

    # Measure pole from -3.0103 dB crossing
    pole_hz = np.interp(
        -3.0102999566,
        gain_db[::-1],
        frequency[::-1]
    )

    # Measure response at selected frequencies
    signal_mag = np.interp(
        F_SIGNAL,
        frequency,
        gain_norm
    )

    noise_mag = np.interp(
        F_NOISE,
        frequency,
        gain_norm
    )

    noise_db = -np.interp(
        F_NOISE,
        frequency,
        gain_db
    )

    results.append({
        "label": label,
        "color": color,
        "frequency": frequency,
        "gain_norm": gain_norm,
        "gain_db": gain_db,
        "phase_deg": phase_deg,
        "pole_hz": pole_hz,
        "signal_percent": signal_mag * 100,
        "noise_percent": noise_mag * 100,
        "noise_db": noise_db
    })

# ==========================================
# Print numerical summary
# ==========================================

print("=== SPICE AC RESPONSE SUMMARY ===")

for r in results:

    print(f"\n--- CF = {r['label']} ---")

    print(f"Data points       : {len(r['frequency'])}")
    print(f"Pole frequency    : {r['pole_hz']/1e3:.6f} kHz")
    print(f"Signal at 2 kHz   : {r['signal_percent']:.6f} %")
    print(f"Noise at 100 kHz  : {r['noise_percent']:.6f} %")
    print(f"Noise attenuation : {r['noise_db']:.6f} dB")

print("\nFilter attenuation target: OPEN")
print("Passband tolerance       : OPEN")

# ==========================================
# Plot 1 - Bode magnitude
# ==========================================

plt.figure(figsize=(11, 7))

for r in results:

    plt.semilogx(
        r["frequency"],
        r["gain_db"],
        color=r["color"],
        linewidth=2,
        label=(
            f"CF = {r['label']} | "
            f"Pole = {r['pole_hz']/1e3:.3f} kHz"
        )
    )

    plt.scatter(
        r["pole_hz"],
        -3.0103,
        color=r["color"],
        s=65,
        zorder=5
    )

plt.axhline(
    -3.0103,
    color="black",
    linestyle=":",
    label="-3.01 dB pole"
)

plt.axvline(
    F_SIGNAL,
    color="green",
    linestyle="--",
    label="Measurement signal: 2 kHz"
)

plt.axvline(
    F_NOISE,
    color="red",
    linestyle="--",
    label="Disturbance: 100 kHz"
)

plt.xlabel("Frequency (Hz)")
plt.ylabel("Normalized Magnitude (dB)")
plt.title("Bode Magnitude Response - Candidate RC Filter")

plt.grid(True, which="both", alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    PLOTS / "ac_bode_magnitude.png",
    dpi=300
)

# ==========================================
# Plot 2 - Bode phase
# ==========================================

plt.figure(figsize=(11, 7))

for r in results:

    plt.semilogx(
        r["frequency"],
        r["phase_deg"],
        color=r["color"],
        linewidth=2,
        label=f"CF = {r['label']}"
    )

    phase_pole = np.interp(
        r["pole_hz"],
        r["frequency"],
        r["phase_deg"]
    )

    plt.scatter(
        r["pole_hz"],
        phase_pole,
        color=r["color"],
        s=65,
        zorder=5
    )

plt.axhline(
    -45,
    color="black",
    linestyle=":",
    label="Expected phase at pole: -45 deg"
)

plt.axvline(
    F_SIGNAL,
    color="green",
    linestyle="--",
    label="Measurement signal: 2 kHz"
)

plt.axvline(
    F_NOISE,
    color="red",
    linestyle="--",
    label="Disturbance: 100 kHz"
)

plt.xlabel("Frequency (Hz)")
plt.ylabel("Phase (degrees)")
plt.title("Bode Phase Response - Candidate RC Filter")

plt.grid(True, which="both", alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    PLOTS / "ac_bode_phase.png",
    dpi=300
)

# ==========================================
# Plot 3 - Signal and disturbance comparison
# ==========================================

labels = [r["label"] for r in results]

signal = [
    r["signal_percent"]
    for r in results
]

noise = [
    r["noise_percent"]
    for r in results
]

x = np.arange(len(labels))
width = 0.35

fig, ax = plt.subplots(figsize=(11, 6))

bars1 = ax.bar(
    x - width/2,
    signal,
    width,
    color="green",
    label="Measurement signal: 2 kHz"
)

bars2 = ax.bar(
    x + width/2,
    noise,
    width,
    color="red",
    label="Disturbance: 100 kHz"
)

ax.bar_label(
    bars1,
    fmt="%.2f%%",
    padding=3
)

ax.bar_label(
    bars2,
    fmt="%.2f%%",
    padding=3
)

ax.set_xticks(x)
ax.set_xticklabels(labels)

ax.set_xlabel("Filter Capacitance Cf")
ax.set_ylabel("Normalized Amplitude (%)")

ax.set_title(
    "Signal and Disturbance Amplitude Comparison"
)

ax.set_ylim(0, 115)
ax.grid(True, axis="y", alpha=0.3)
ax.legend()

plt.tight_layout()

plt.savefig(
    PLOTS / "ac_signal_noise_comparison.png",
    dpi=300
)

plt.show()
