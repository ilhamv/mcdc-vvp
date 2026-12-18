"""Build the MC/DC fixed-source model shared by the four detector positions."""

import numpy as np
import mcdc

from benchmark_data import (
    ENERGY_MEV,
    EXPERIMENT_ENERGY_EDGES_MEV,
    INTENSITY,
    MU,
    YIELDS,
)
from geometry import build_geometry


def build_model(label, depth):
    simulation = mcdc.Simulation(f"SINBAD FNG/TUD SiC detector {label}")
    detector_cell = build_geometry(simulation, depth)

    # Correlated D-T source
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
    simulation.set_sources(sources)

    # Detector tally
    detector_flux = mcdc.Tally(
        name="neutron_detector_flux_energy",
        cell=detector_cell,
        particle_type="neutron",
        energy=EXPERIMENT_ENERGY_EDGES_MEV * 1.0e6,
        scores=["flux"],
    )
    simulation.set_tallies([detector_flux])

    # Below the measured range, a unit-weight neutron survives with probability
    # 1e-7 and receives a weight of 1e7 upon survival.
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

    simulation.settings.N_particle = 100_000_000
    simulation.settings.N_batch = 30
    simulation.settings.output_name = "output"
    return simulation
