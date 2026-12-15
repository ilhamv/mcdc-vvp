from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

with np.load(Path(__file__).resolve().parents[1] / "reference.npz") as data:
    experiment = data["gamma"]

energy_lower, energy_upper, spectrum, uncertainty = experiment.T
energy_edges = np.append(energy_lower, energy_upper[-1])

# ======================================================================================
# Plot
# ======================================================================================

# The uncertainty includes source normalization, detector response and counting.
lower = np.maximum(spectrum - uncertainty, 0.0)
upper = spectrum + uncertainty

fig, ax = plt.subplots(figsize=(5, 3.6))
ax.stairs(
    spectrum,
    energy_edges,
    color="tab:red",
    linewidth=1.25,
    label="Experiment",
)
ax.stairs(
    upper,
    energy_edges,
    baseline=lower,
    fill=True,
    color="tab:red",
    alpha=0.17,
    linewidth=0.0,
    label="Reported uncertainty",
)
ax.set_xlim(energy_edges[0], energy_edges[-1])
ax.set_ylim(0.0, 1.08 * np.max(upper))
ax.set_xlabel("Photon energy [MeV]")
ax.set_ylabel("[MeV$^{-1}$ source neutron$^{-1}$]")
ax.set_title("OKTAVIAN Si-60 — Gamma leakage")
ax.grid(alpha=0.22)
ax.legend(fontsize="x-small")
fig.tight_layout()
fig.savefig("gamma-leakage-experiment.png", dpi=200)
plt.close(fig)
