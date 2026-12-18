"""Build the OpenMC fixed-source model shared by the four detector positions."""

from pathlib import Path
import subprocess

import numpy as np
import openmc

from benchmark_data import (
    ENERGY_MEV,
    EXPERIMENT_ENERGY_EDGES_MEV,
    INTENSITY,
    MU,
    YIELDS,
)
from geometry import build_geometry


def build_model(depth):
    geometry, detector = build_geometry(depth)

    settings = openmc.Settings()
    settings.run_mode = "fixed source"
    settings.particles = 100_000_000
    settings.batches = 30

    # Each source carries a curve of (cosine, joint density, energy in eV).
    # OpenMC samples the curve and interpolates its energy in source.cpp.
    probability = YIELDS / YIELDS.sum(axis=1, keepdims=True)
    intensity = INTENSITY / np.trapezoid(INTENSITY, MU)
    sources = []
    for energies, weights in zip(ENERGY_MEV.T, probability.T):
        density = intensity * weights
        curve = np.column_stack((MU, density, energies * 1.0e6))
        sources.append(
            openmc.CompiledSource(
                "build/fng_source.so",
                parameters=" ".join(map(str, curve.ravel())),
                strength=np.trapezoid(density, MU),
            )
        )
    settings.source = sources

    edges = EXPERIMENT_ENERGY_EDGES_MEV * 1.0e6
    flux = openmc.Tally(name="neutron_detector_flux_energy")
    flux.filters = [openmc.CellFilter(detector), openmc.EnergyFilter(edges)]
    flux.scores = ["flux"]
    flux.estimator = "tracklength"

    # Below the first tally bin a unit-weight neutron survives with probability
    # 1e-7. OpenMC caps the survival weight at max_split times the incident weight.
    mesh = openmc.RegularMesh()
    mesh.dimension = (1, 1, 1)
    mesh.lower_left = (-1200, -1200, -500)
    mesh.upper_right = (1200, 1200, 600)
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
    # Build against the local OpenMC installation in this position's directory.
    subprocess.run(["cmake", "-S", Path(__file__).parent, "-B", "build"], check=True)
    subprocess.run(["cmake", "--build", "build"], check=True)
    model.export_to_xml()
