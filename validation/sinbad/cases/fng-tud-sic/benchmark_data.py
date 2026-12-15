"""Source distributions and detector grid shared by MC/DC and OpenMC."""

from pathlib import Path

import numpy as np

with np.load(Path(__file__).with_name("reference.npz")) as data:
    MU = data["mu"]
    INTENSITY = data["intensity"]
    ENERGY_MEV = data["energy_mev"]
    YIELDS = data["yields"]
    EXPERIMENT_ENERGY_EDGES_MEV = data["edges_mev"]
