
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# Output directory
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "results" / "data"
PLOTS = ROOT / "results" / "plots"

PLOTS.mkdir(parents=True, exist_ok=True)

# Read ngspice output
data = np.loadtxt(
    DATA / "dc_loading.csv",
    skiprows=1
)

# Extract columns
vs = data[:, 1]
vport = data[:, 2]
voltage_drop = data[:, 3]
dc_error = data[:, 4]

# Acceptance criterion
ERROR_LIMIT = 1.0

# Print summary
print("=== SPICE DC LOADING SUMMARY ===")
print(f"Total data points : {len(vs)}")
print(f"Minimum Vport     : {vport.min():.7f} V")
print(f"Maximum Vport     : {vport.max():.7f} V")
print(f"Maximum DC error  : {dc_error.max():.6f} %")

print(
    "DC loading status :",
    "PASS" if dc_error.max() <= ERROR_LIMIT else "FAIL"
)

# Plot 1: Source and delivered voltage
plt.figure(figsize=(10, 6))

plt.plot(
    vs, vs,
    linestyle="--",
    color="black",
    linewidth=2,
    label="Ideal source voltage"
)

plt.plot(
    vs, vport,
    color="blue",
    linewidth=2,
    label="SPICE ADC port voltage"
)

plt.xlabel("Source Voltage (V)")
plt.ylabel("Delivered Voltage (V)")
plt.title("DC Source Voltage vs ADC Port Voltage")
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    PLOTS / "dc_voltage_transfer.png",
    dpi=300
)

# Plot 2: DC loading error
plt.figure(figsize=(10, 6))

plt.plot(
    vs, dc_error,
    color="blue",
    linewidth=2,
    label="SPICE DC loading error"
)

plt.axhline(
    ERROR_LIMIT,
    color="red",
    linestyle="--",
    label="Acceptance limit: 1%"
)

plt.axhspan(
    0, ERROR_LIMIT,
    color="green",
    alpha=0.08
)

plt.xlabel("Source Voltage (V)")
plt.ylabel("DC Loading Error (%)")
plt.title("DC Loading Error vs Source Voltage")
plt.ylim(0, 1.2)
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    PLOTS / "dc_loading_error.png",
    dpi=300
)

plt.show()
