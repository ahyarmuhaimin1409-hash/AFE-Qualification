
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from pathlib import Path

# ==========================================
# CHAPTER 0 - PHASE 3
# Plot 2: 2D PASS/FAIL Map
# ==========================================

# Output directory
ROOT = Path(__file__).resolve().parent.parent
PLOTS = ROOT / "results" / "plots"
DATA = ROOT / "results" / "data"

PLOTS.mkdir(parents=True, exist_ok=True)
DATA.mkdir(parents=True, exist_ok=True)

# Teaching parameters
RIN = 1e6
T_ACQ = 2e-6
ERROR_LIMIT = 0.1

RS_NOMINAL = 1e3
C_NOMINAL = 200e-12
C_PROBE = 100e-12

# Sweep ranges
RS = np.logspace(2, 5, 500)
C_TOTAL = np.logspace(-11, -9, 500)

# Create 2D combinations
RS_GRID, C_GRID = np.meshgrid(RS, C_TOTAL)

# Analytical model
RTH_GRID = (RS_GRID * RIN) / (RS_GRID + RIN)

TAU_GRID = RTH_GRID * C_GRID

ERROR_GRID = np.exp(-T_ACQ / TAU_GRID) * 100

# PASS = 1, FAIL = 0
PASS_MAP = (ERROR_GRID <= ERROR_LIMIT).astype(int)

# Nominal condition
RTH_NOMINAL = (
    RS_NOMINAL * RIN
) / (RS_NOMINAL + RIN)

TAU_NOMINAL = RTH_NOMINAL * C_NOMINAL

ERROR_NOMINAL = np.exp(
    -T_ACQ / TAU_NOMINAL
) * 100

# Condition with probe
C_WITH_PROBE = C_NOMINAL + C_PROBE

TAU_PROBE = RTH_NOMINAL * C_WITH_PROBE

ERROR_PROBE = np.exp(
    -T_ACQ / TAU_PROBE
) * 100

# Maximum capacitance at nominal Rs
TAU_MAX = T_ACQ / np.log(100 / ERROR_LIMIT)

C_MAX = TAU_MAX / RTH_NOMINAL

# Display results
print("=== 2D PASS/FAIL MAP ===")

print("\n--- Nominal Condition ---")
print(f"Rs             : {RS_NOMINAL:.2f} ohm")
print(f"Ctotal         : {C_NOMINAL * 1e12:.2f} pF")
print(f"Tau            : {TAU_NOMINAL * 1e6:.6f} us")
print(f"Settling error : {ERROR_NOMINAL:.6f} %")
print("Status         :", 
      "PASS" if ERROR_NOMINAL <= ERROR_LIMIT else "FAIL")

print("\n--- With Probe ---")
print(f"Rs             : {RS_NOMINAL:.2f} ohm")
print(f"Ctotal         : {C_WITH_PROBE * 1e12:.2f} pF")
print(f"Tau            : {TAU_PROBE * 1e6:.6f} us")
print(f"Settling error : {ERROR_PROBE:.6f} %")
print("Status         :", 
      "PASS" if ERROR_PROBE <= ERROR_LIMIT else "FAIL")

print("\n--- Design Boundary ---")
print(f"Maximum Ctotal at Rs = 1 kOhm: {C_MAX * 1e12:.4f} pF")

# Export data
np.savetxt(
    DATA / "pass_fail_map.csv",
    np.column_stack((
        RS_GRID.ravel(),
        C_GRID.ravel() * 1e12,
        RTH_GRID.ravel(),
        TAU_GRID.ravel(),
        ERROR_GRID.ravel(),
        PASS_MAP.ravel()
    )),
    delimiter=",",
    header=(
        "Rs_ohm,Ctotal_pF,Rth_ohm,"
        "tau_s,settling_error_percent,pass_status"
    ),
    comments=""
)

# Plot
fig, ax = plt.subplots(figsize=(10, 7))

cmap = ListedColormap(["#f4a6a6", "#a8d5a2"])

ax.contourf(
    RS_GRID / 1e3,
    C_GRID * 1e12,
    PASS_MAP,
    levels=[-0.5, 0.5, 1.5],
    cmap=cmap
)

# Acceptance boundary
boundary = ax.contour(
    RS_GRID / 1e3,
    C_GRID * 1e12,
    ERROR_GRID,
    levels=[ERROR_LIMIT],
    colors="black",
    linewidths=2,
    linestyles="--"
)

ax.clabel(
    boundary,
    fmt={ERROR_LIMIT: "Error = 0.1%"}
)

# Nominal condition
nominal_point = ax.scatter(
    RS_NOMINAL / 1e3,
    C_NOMINAL * 1e12,
    color="green",
    edgecolor="black",
    s=100,
    zorder=5,
    label="Nominal: 1 kOhm, 200 pF"
)

# Condition with probe
probe_point = ax.scatter(
    RS_NOMINAL / 1e3,
    C_WITH_PROBE * 1e12,
    color="red",
    edgecolor="black",
    marker="X",
    s=130,
    zorder=5,
    label="With probe: 1 kOhm, 300 pF"
)

# Maximum capacitance point
ax.axhline(
    C_MAX * 1e12,
    color="orange",
    linestyle=":",
    alpha=0.8
)

ax.set_xscale("log")
ax.set_yscale("log")

ax.set_xlabel("Source Resistance (kOhm)")
ax.set_ylabel("Total Capacitance (pF)")
ax.set_title("2D PASS/FAIL Map - Settling Error")

ax.grid(True, which="both", alpha=0.25)

legend_items = [
    Patch(facecolor="#a8d5a2", label="PASS"),
    Patch(facecolor="#f4a6a6", label="FAIL"),
    nominal_point,
    probe_point
]

ax.legend(handles=legend_items, loc="lower left")

plt.tight_layout()

plt.savefig(
    PLOTS / "pass_fail_map.png",
    dpi=300
)

plt.show()
