
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# CHAPTER 0 - PHASE 3
# Independent Analytical Model
# Plot 1: Settling Error vs Source Resistance
# ==========================================

# Output directory
ROOT = Path(__file__).resolve().parent.parent
PLOTS = ROOT / "results" / "plots"
DATA = ROOT / "results" / "data"

PLOTS.mkdir(parents=True, exist_ok=True)
DATA.mkdir(parents=True, exist_ok=True)

# Teaching model parameters
RS_nominal = 1e3
RIN = 1e6
CP = 100e-12
CIN = 100e-12
C_TOTAL = CP + CIN
T_ACQ = 2e-6
ERROR_LIMIT = 0.1

# Source resistance sweep: 100 ohm - 100 kohm
RS = np.logspace(2, 5, 1000)

# Analytical equations
RTH = (RS * RIN) / (RS + RIN)
tau = RTH * C_TOTAL
settling_error = np.exp(-T_ACQ / tau) * 100

# Nominal calculation
RTH_nominal = (RS_nominal * RIN) / (RS_nominal + RIN)
tau_nominal = RTH_nominal * C_TOTAL

error_nominal = np.exp(
    -T_ACQ / tau_nominal
) * 100

# Maximum source resistance
tau_max = T_ACQ / np.log(100 / ERROR_LIMIT)
RTH_max = tau_max / C_TOTAL

RS_max = (RTH_max * RIN) / (RIN - RTH_max)

# PASS / FAIL
status = "PASS" if error_nominal <= ERROR_LIMIT else "FAIL"

# Display numerical results
print("=== CHAPTER 0: ANALYTICAL MODEL ===")
print(f"Total capacitance : {C_TOTAL * 1e12:.2f} pF")
print(f"Nominal Rs        : {RS_nominal:.2f} ohm")
print(f"Nominal Rth       : {RTH_nominal:.4f} ohm")
print(f"Nominal tau       : {tau_nominal * 1e6:.6f} us")
print(f"Settling error    : {error_nominal:.6f} %")
print(f"Maximum Rs        : {RS_max:.4f} ohm")
print(f"Settling status   : {status}")

# Export analytical data
np.savetxt(
    DATA / "settling_vs_rs.csv",
    np.column_stack((RS, RTH, tau, settling_error)),
    delimiter=",",
    header="Rs_ohm,Rth_ohm,tau_s,settling_error_percent",
    comments=""
)

# Plot
plt.figure(figsize=(10, 6))

plt.loglog(
    RS / 1e3,
    settling_error,
    color="blue",
    linewidth=2,
    label="Analytical settling error"
)

plt.axhline(
    ERROR_LIMIT,
    color="red",
    linestyle="--",
    label="Acceptance limit: 0.1%"
)

plt.axvline(
    RS_max / 1e3,
    color="orange",
    linestyle="--",
    label=f"Maximum Rs: {RS_max / 1e3:.3f} kOhm"
)

plt.scatter(
    RS_nominal / 1e3,
    error_nominal,
    color="green",
    s=70,
    zorder=5,
    label="Nominal condition"
)

plt.axvspan(
    RS.min() / 1e3,
    RS_max / 1e3,
    color="green",
    alpha=0.08
)

plt.axvspan(
    RS_max / 1e3,
    RS.max() / 1e3,
    color="red",
    alpha=0.08
)

plt.xlabel("Source Resistance (kOhm)")
plt.ylabel("Settling Error (%)")
plt.title("Settling Error vs Source Resistance")
plt.ylim(1e-6, 100)
plt.grid(True, which="both", alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    PLOTS / "settling_vs_rs.png",
    dpi=300
)

plt.show()
