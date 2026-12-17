"""Build OpenMC fixed-source models for OKTAVIAN Si-60."""

from pathlib import Path
import subprocess

import numpy as np
import openmc

from benchmark_data import (
    ENERGY_MEV,
    GAMMA_EDGES_MEV,
    INTENSITY,
    MU,
    NEUTRON_EDGES_MEV,
    SOURCE_HALF_WIDTH,
    TARGET_THICKNESS,
)
from geometry import build_geometry


def build_model(gamma=False):
    geometry, detector = build_geometry(gamma)
    settings = openmc.Settings()
    settings.run_mode = "fixed source"
    settings.particles = 10_000_000
    settings.batches = 30
    settings.photon_transport = gamma

    # Pass the spot dimensions and (cosine, yield, energy in eV) to source.cpp.
    curve = np.column_stack((MU, INTENSITY, ENERGY_MEV * 1.0e6))
    parameters = [SOURCE_HALF_WIDTH, TARGET_THICKNESS, *curve.ravel()]
    settings.source = openmc.CompiledSource(
        "build/oktavian_source.so", parameters=" ".join(map(str, parameters))
    )

    particle = "photon" if gamma else "neutron"
    edges = (GAMMA_EDGES_MEV if gamma else NEUTRON_EDGES_MEV) * 1.0e6
    flux = openmc.Tally(name=f"{particle}_detector_flux_energy")
    flux.filters = [openmc.CellFilter(detector), openmc.EnergyFilter(edges)]
    flux.scores = ["flux"]
    flux.estimator = "tracklength"

    if gamma:
        # Retain low-energy neutrons that can produce secondary photons.
        flux.filters.append(openmc.ParticleFilter(["photon"]))
    else:
        # Match the MC/DC low-energy neutron roulette throughout the sphere.
        mesh = openmc.RegularMesh()
        mesh.dimension = (1, 1, 1)
        mesh.lower_left = (-2000.0, -2000.0, -2000.0)
        mesh.upper_right = (2000.0, 2000.0, 2000.0)
        settings.weight_windows = openmc.WeightWindows(
            mesh=mesh,
            energy_bounds=[0.0, edges[0]],
            lower_ww_bounds=[5.0e6],
            upper_ww_bounds=[1.0e7],
            survival_ratio=2.0,
            max_split=10_000_000,
        )
        settings.weight_windows_on = True

    return openmc.Model(geometry=geometry, settings=settings, tallies=[flux])


def export_inputs(model):
    subprocess.run(["cmake", "-S", Path(__file__).parent, "-B", "build"], check=True)
    subprocess.run(["cmake", "--build", "build"], check=True)
    model.export_to_xml()
