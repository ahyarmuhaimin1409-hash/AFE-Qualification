
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# CHAPTER 0 - PHASE 3
# Plot 3: Anti-Alias Filter Sensitivity
# ==========================================

# Output directories
ROOT = Path(__file__).resolve().parent.parent
PLOTS = ROOT / "results" / "plots"
DATA = ROOT / "results" / "data"

PLOTS.mkdir(parents=True, exist_ok=True)
DATA.mkdir(parents=True, exist_ok=True)

# Teaching model parameters
RS = 1e3
RIN = 1e6
CP = 100e-12
CIN = 100e-12
T_ACQ = 2e-6
ERROR_LIMIT = 0.1

# Candidate filter resistor
RF = 1e3

# Signal and disturbance frequencies
F_SIGNAL = 2e3
F_NOISE = 100e3

# Sweep CF from 10 pF to 100 nF
CF = np.logspace(-11, -7, 1000)

# Effective resistance and capacitance
R_EFF = ((RS + RF) * RIN) / (RS + RF + RIN)

C_EFF = CF + CP + CIN

# DC gain and loading error
H0 = RIN / (RS + RF + RIN)
DC_ERROR = (1 - H0) * 100

# Time constant and cutoff frequency
TAU = R_EFF * C_EFF

FC = 1 / (2 * np.pi * TAU)

# Normalized magnitude response
H_SIGNAL = 1 / np.sqrt(
    1 + (F_SIGNAL / FC)**2
)

H_NOISE = 1 / np.sqrt(
    1 + (F_NOISE / FC)**2
)

# Amplitude in percent
SIGNAL_PERCENT = H_SIGNAL * 100
NOISE_PERCENT = H_NOISE * 100

# Attenuation relative to DC gain
SIGNAL_DB = -20 * np.log10(H_SIGNAL)
NOISE_DB = -20 * np.log10(H_NOISE)

# Settling error for full input step
SETTLING_ERROR = np.exp(-T_ACQ / TAU) * 100

# Settling status
PASS_STATUS = (
    SETTLING_ERROR <= ERROR_LIMIT
).astype(int)

# Export analytical sweep data
np.savetxt(
    DATA / "anti_alias_filter.csv",
    np.column_stack((
        CF * 1e12,
        C_EFF * 1e12,
        FC,
        SIGNAL_PERCENT,
        NOISE_PERCENT,
        SIGNAL_DB,
        NOISE_DB,
        TAU,
        SETTLING_ERROR,
        PASS_STATUS
    )),
    delimiter=",",
    header=(
        "Cf_pF,Ceff_pF,cutoff_Hz,"
        "signal_amplitude_percent,"
        "noise_amplitude_percent,"
        "signal_attenuation_dB,"
        "noise_attenuation_dB,"
        "tau_s,settling_error_percent,"
        "settling_pass"
    ),
    comments=""
)

# Print numerical results
print("=== ANTI-ALIAS FILTER SENSITIVITY ===")

print(f"Rs              : {RS:.2f} ohm")
print(f"Rf (candidate)  : {RF:.2f} ohm")
print(f"R effective     : {R_EFF:.4f} ohm")
print(f"DC loading error: {DC_ERROR:.6f} %")

print("\nFilter attenuation target: OPEN")
print("Passband tolerance       : OPEN")

# Selected CF values
CF_TEST = [100e-12, 1e-9, 10e-9, 100e-9]

for c in CF_TEST:

    c_eff = c + CP + CIN

    tau = R_EFF * c_eff

    fc = 1 / (2 * np.pi * tau)

    h_signal = 1 / np.sqrt(
        1 + (F_SIGNAL / fc)**2
    )

    h_noise = 1 / np.sqrt(
        1 + (F_NOISE / fc)**2
    )

    noise_db = -20 * np.log10(h_noise)

    settling = np.exp(-T_ACQ / tau) * 100

    status = (
        "PASS"
        if settling <= ERROR_LIMIT
        else "FAIL"
    )

    print(f"\n--- Cf = {c * 1e9:.3f} nF ---")

    print(f"Total capacitance : {c_eff * 1e12:.2f} pF")
    print(f"Cutoff frequency  : {fc / 1e3:.4f} kHz")
    print(f"Signal at 2 kHz   : {h_signal * 100:.6f} %")
    print(f"Noise at 100 kHz  : {h_noise * 100:.6f} %")
    print(f"Noise attenuation : {noise_db:.4f} dB")
    print(f"Settling error    : {settling:.6f} %")
    print(f"Settling status   : {status}")

# ==========================================
# Plot 1: Filter amplitude sensitivity
# ==========================================

plt.figure(figsize=(10, 6))

plt.semilogx(
    CF * 1e12,
    SIGNAL_PERCENT,
    color="green",
    linewidth=2,
    label="Measurement signal: 2 kHz"
)

plt.semilogx(
    CF * 1e12,
    NOISE_PERCENT,
    color="red",
    linewidth=2,
    label="Disturbance: 100 kHz"
)

plt.xlabel("Filter Capacitance Cf (pF)")
plt.ylabel("Normalized Amplitude (%)")

plt.title(
    "Anti-Alias Filter Sensitivity vs Cf"
)

plt.ylim(0, 105)
plt.grid(True, which="both", alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    PLOTS / "anti_alias_sensitivity.png",
    dpi=300
)

# ==========================================
# Plot 2: Cutoff frequency vs Cf
# ==========================================

plt.figure(figsize=(10, 6))

plt.loglog(
    CF * 1e12,
    FC / 1e3,
    color="blue",
    linewidth=2,
    label="Cutoff frequency"
)

plt.axhline(
    F_SIGNAL / 1e3,
    color="green",
    linestyle="--",
    label="Measurement signal: 2 kHz"
)

plt.axhline(
    F_NOISE / 1e3,
    color="red",
    linestyle="--",
    label="Disturbance: 100 kHz"
)

plt.xlabel("Filter Capacitance Cf (pF)")
plt.ylabel("Cutoff Frequency (kHz)")
plt.title("Cutoff Frequency vs Filter Capacitance")

plt.grid(True, which="both", alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    PLOTS / "cutoff_vs_cf.png",
    dpi=300
)

# ==========================================
# Plot 3: Settling trade-off
# ==========================================

plt.figure(figsize=(10, 6))

plt.loglog(
    CF * 1e12,
    SETTLING_ERROR,
    color="blue",
    linewidth=2,
    label="Settling error"
)

plt.axhline(
    ERROR_LIMIT,
    color="red",
    linestyle="--",
    label="Acceptance limit: 0.1%"
)

plt.xlabel("Filter Capacitance Cf (pF)")
plt.ylabel("Settling Error (%)")

plt.title(
    "Settling Error vs Filter Capacitance"
)

plt.grid(True, which="both", alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    PLOTS / "settling_vs_cf.png",
    dpi=300
)

plt.show()
