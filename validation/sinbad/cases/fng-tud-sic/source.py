"""D-T neutron source shared by the FNG/TUD SiC inputs for P1–P4."""

from pathlib import Path

import numpy as np

import mcdc


def build_sources():
    """Represent each row of Table 2 by one energy curve over polar cosine."""
    # Normalize the rounded yields separately at each angle.
    probability = YIELDS / YIELDS.sum(axis=1, keepdims=True)

    # MC/DC normalizes each angular PDF separately. Weight each source by
    # its integral to recover the joint angular and energy distribution.
    sources = []
    for energies, weights in zip(ENERGY_MEV.T, probability.T):
        angular_yield = INTENSITY * weights
        sources.append(
            mcdc.Source(
                name="D-T neutron source",
                position=[0.0, 0.001, 0.0],
                direction=[0.0, 1.0, 0.0],
                polar_cosine=(MU, angular_yield),
                azimuthal=[0.0, 2.0 * np.pi],
                energy_at_polar_cosine=energies * 1.0e6,
                probability=np.trapezoid(angular_yield, MU),
            )
        )
    return sources


with np.load(Path(__file__).with_name("reference.npz")) as reference:
    MU = reference["mu"]
    INTENSITY = reference["intensity"]
    ENERGY_MEV = reference["energy_mev"]
    YIELDS = reference["yields"]
