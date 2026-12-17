"""Build the MC/DC OKTAVIAN Si-60 model."""

import numpy as np
import mcdc

from benchmark_data import (
    ENERGY_MEV,
    INTENSITY,
    MU,
    NEUTRON_EDGES_MEV,
    SOURCE_HALF_WIDTH,
    TARGET_THICKNESS,
)
from geometry import build_geometry


def build_model(gamma=False):
    label = "gamma" if gamma else "neutron"
    simulation = mcdc.Simulation(f"SINBAD OKTAVIAN Si-60 {label}-leakage experiment")
    detector = build_geometry(simulation, gamma)

    # Correlated D-T source along the deuteron beam (+y).
    source = mcdc.Source(
        name="D-T neutron source",
        x=[-SOURCE_HALF_WIDTH, SOURCE_HALF_WIDTH],
        y=[0.0, TARGET_THICKNESS],
        z=[-SOURCE_HALF_WIDTH, SOURCE_HALF_WIDTH],
        direction=[0.0, 1.0, 0.0],
        polar_cosine=(MU, INTENSITY),
        azimuthal=[0.0, 2.0 * np.pi],
        energy_at_polar_cosine=ENERGY_MEV * 1.0e6,
    )
    simulation.set_sources([source])

    if gamma:
        raise NotImplementedError(
            "The OKTAVIAN gamma-leakage case requires neutron-induced photon production."
        )

    flux = mcdc.Tally(
        name="neutron_detector_flux_energy",
        cell=detector,
        particle_type="neutron",
        energy=NEUTRON_EDGES_MEV * 1.0e6,
        scores=["flux"],
    )
    simulation.set_tallies([flux])

    # A unit-weight neutron below the measured range survives with probability
    # 1e-7 and receives a weight of 1e7 upon survival.
    simulation.technique.weight_windows(
        np.array([[1.0e7, 1.0e7, 1.0e7], [0.5, 1.0, 2.0]]),
        energy=np.array([0.0, NEUTRON_EDGES_MEV[0] * 1.0e6, np.inf]),
    )
    simulation.settings.N_particle = 10_000_000
    simulation.settings.N_batch = 30
    simulation.settings.active_bank_buffer = 1_000
    simulation.settings.output_name = "output"
    return simulation
