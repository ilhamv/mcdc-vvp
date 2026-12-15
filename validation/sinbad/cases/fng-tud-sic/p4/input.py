"""Detector-explicit model of the SINBAD FNG/TUD SiC spectral experiment."""

import sys
from pathlib import Path

import numpy as np

import mcdc

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from geometry import build_geometry
from source import build_sources

# ======================================================================================
# Benchmark data
# ======================================================================================

DETECTOR_LABEL = "P4"
DETECTOR_DEPTH_CM = 58.42

# The duplicated 6.502 MeV boundary in the migrated experimental table is
# restored to 6.603 MeV from the surrounding regular sequence.
with np.load(Path(__file__).resolve().parents[1] / "reference.npz") as reference:
    EXPERIMENT_ENERGY_EDGES_MEV = reference["edges_mev"]

# ======================================================================================
# Geometry
# ======================================================================================

simulation = mcdc.Simulation(f"SINBAD FNG/TUD SiC detector {DETECTOR_LABEL}")
detector_cell = build_geometry(simulation, DETECTOR_DEPTH_CM)

# ======================================================================================
# Correlated D-T source
# ======================================================================================

simulation.set_sources(build_sources())

# ======================================================================================
# Tally, settings, and run
# ======================================================================================

detector_flux = mcdc.Tally(
    name="neutron_detector_flux_energy",
    cell=detector_cell,
    particle_type="neutron",
    energy=EXPERIMENT_ENERGY_EDGES_MEV * 1.0e6,
    scores=["flux"],
)
simulation.set_tallies([detector_flux])

# Neutrons below the measured range are strongly rouletted rather than
# terminated. A unit-weight neutron survives with probability 1.0e-7 and is
# reweighted by its reciprocal upon survival.
low_energy_survival_probability = 1.0e-7
low_energy_target_weight = 1.0 / low_energy_survival_probability
weight_windows = np.array(
    [
        [
            low_energy_target_weight,
            low_energy_target_weight,
            low_energy_target_weight,
        ],
        [0.5, 1.0, 2.0],
    ]
)
simulation.technique.weight_windows(
    weight_windows,
    energy=np.array([0.0, EXPERIMENT_ENERGY_EDGES_MEV[0] * 1.0e6, np.inf]),
)

simulation.settings.N_particle = 1_000_000
simulation.settings.N_batch = 30
simulation.settings.output_name = "output"

simulation.run()
