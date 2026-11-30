
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# CHAPTER 0 - Q4
# Transient Settling Verification
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "results" / "data"
PLOTS = ROOT / "results" / "plots"

PLOTS.mkdir(parents=True, exist_ok=True)

# Read SPICE simulation data
data = np.loadtxt(
    DATA / "transient_settling.csv",
    skiprows=1
)

# Extract columns
time = data[:, 0]
vs = data[:, 1]
vport = data[:, 2]
isource = -data[:, 3]

# Teaching model parameters
RS = 1e3
RIN = 1e6

T_STEP = 1e-6
T_RISE = 1e-9
T_ACQ = 2e-6

T_SAMPLE = T_STEP + T_RISE + T_ACQ

ERROR_LIMIT = 0.1

# Initial and final target voltage
V_INITIAL = np.interp(0.9e-6, time, vport)
V_FINAL = 1.2 * RIN / (RS + RIN)

V_SAMPLE = np.interp(T_SAMPLE, time, vport)

# Settling error
settling_error = (
    np.abs(V_FINAL - vport)
    / abs(V_FINAL - V_INITIAL)
    * 100
)

sample_error = (
    abs(V_FINAL - V_SAMPLE)
    / abs(V_FINAL - V_INITIAL)
    * 100
)

# Print summary
print("=== SPICE TRANSIENT SUMMARY ===")
print(f"Total data points : {len(time)}")
print(f"Initial Vport     : {V_INITIAL:.9f} V")
print(f"Final target      : {V_FINAL:.9f} V")
print(f"Sampling time     : {T_SAMPLE * 1e6:.3f} us")
print(f"Sampled voltage   : {V_SAMPLE:.9f} V")
print(f"Settling error    : {sample_error:.7f} %")

print(
    "Settling status   :",
    "PASS" if sample_error <= ERROR_LIMIT else "FAIL"
)

# ==========================================
# Plot 1 - Transient response
# ==========================================

plt.figure(figsize=(10, 6))

plt.plot(
    time * 1e6,
    vs,
    "--",
    color="red",
    linewidth=2,
    label="Source voltage"
)

plt.plot(
    time * 1e6,
    vport,
    color="blue",
    linewidth=2,
    label="ADC port voltage"
)

plt.axvline(
    T_STEP * 1e6,
    color="gray",
    linestyle=":",
    label="Step begins"
)

plt.axvline(
    T_SAMPLE * 1e6,
    color="orange",
    linestyle="--",
    label="Sampling point: 3.001 us"
)

plt.scatter(
    T_SAMPLE * 1e6,
    V_SAMPLE,
    color="green",
    s=70,
    zorder=5
)

plt.axhline(
    V_FINAL,
    color="black",
    linestyle=":",
    label="Final DC target"
)

plt.xlabel("Time (us)")
plt.ylabel("Voltage (V)")
plt.title("Transient Response - Source vs ADC Port")
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    PLOTS / "transient_response.png",
    dpi=300
)

# ==========================================
# Plot 2 - Settling error
# ==========================================

# Analyze after the rising edge
mask = time >= (T_STEP + T_RISE)

elapsed_time = (
    time[mask] - T_STEP - T_RISE
) * 1e6

plt.figure(figsize=(10, 6))

plt.semilogy(
    elapsed_time,
    np.maximum(settling_error[mask], 1e-9),
    color="blue",
    linewidth=2,
    label="SPICE settling error"
)

plt.axhline(
    ERROR_LIMIT,
    color="red",
    linestyle="--",
    label="Acceptance limit: 0.1%"
)

plt.axvline(
    T_ACQ * 1e6,
    color="orange",
    linestyle="--",
    label="Acquisition deadline: 2 us"
)

plt.scatter(
    T_ACQ * 1e6,
    sample_error,
    color="green",
    s=80,
    zorder=5,
    label=f"Sample error: {sample_error:.6f}%"
)

plt.xlabel("Time After Rising Edge (us)")
plt.ylabel("Settling Error (%)")
plt.title("Settling Error vs Acquisition Time")
plt.ylim(1e-6, 120)
plt.grid(True, which="both", alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    PLOTS / "transient_settling_error.png",
    dpi=300
)

# ==========================================
# Plot 3 - Source current
# ==========================================

plt.figure(figsize=(10, 6))

plt.plot(
    time * 1e6,
    isource * 1e3,
    color="blue",
    linewidth=2,
    label="Current delivered by source"
)

plt.axvline(
    T_STEP * 1e6,
    color="gray",
    linestyle=":",
    label="Step begins"
)

plt.axvline(
    T_SAMPLE * 1e6,
    color="orange",
    linestyle="--",
    label="Sampling point"
)

plt.xlabel("Time (us)")
plt.ylabel("Source Current (mA)")
plt.title("Source Current During Capacitor Charging")
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    PLOTS / "transient_source_current.png",
    dpi=300
)

plt.show()
