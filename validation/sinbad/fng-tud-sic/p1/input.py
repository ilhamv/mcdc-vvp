"""Detector-explicit model of the SINBAD FNG/TUD SiC spectral experiment."""

from pathlib import Path

import numpy as np

import mcdc

# ======================================================================================
# Benchmark data
# ======================================================================================

DETECTOR_LABEL = "P1"
DETECTOR_DEPTH_CM = 12.70
SOURCE_ENERGY_POINTS = 72

# The duplicated 6.502 MeV boundary in the migrated experimental table is
# restored to 6.603 MeV from the surrounding regular sequence.
with np.load(Path(__file__).resolve().parents[1] / "reference.npz") as reference:
    EXPERIMENT_ENERGY_EDGES_MEV = reference["edges_mev"]

# Source data derived from Tables 1 and 2 of the benchmark description. The
# conditional-energy moments and limits retain the source broadening without
# reproducing the package's complete licensed table.
with np.load(Path(__file__).resolve().parents[1] / "reference.npz") as reference:
    SOURCE_MU = reference["mu"]
    SOURCE_RELATIVE_YIELD = reference["intensity"]
    SOURCE_ENERGY_MEAN_MEV = reference["mean_mev"]
    SOURCE_ENERGY_SDEV_MEV = reference["sdev_mev"]
    SOURCE_ENERGY_MIN_MEV = reference["min_mev"]
    SOURCE_ENERGY_MAX_MEV = reference["max_mev"]

# ======================================================================================
# Materials
# ======================================================================================

simulation = mcdc.Simulation(f"SINBAD FNG/TUD SiC detector {DETECTOR_LABEL}")

# Number densities are those in the supplied MCNP input, in atoms/(barn cm).
sic = mcdc.Material(
    name="SiC assembly",
    nuclide_composition={
        "C12": 4.89e-2,
        "Si28": 4.67e-2,
        "B10": 2.00e-5,
        "B11": 8.03e-5,
        "Fe54": 1.98e-7,
        "Fe56": 3.12e-6,
        "Fe57": 7.49e-8,
        "Fe58": 9.54e-9,
        "Al27": 5.36e-5,
    },
    temperature=293.6,
)
source_air = mcdc.Material(
    name="Source-side air",
    nuclide_composition={
        "N14": 4.614e-5 * 0.788903,
        "O16": 4.614e-5 * 0.211097,
    },
    temperature=293.6,
)
detector_clearance_air = mcdc.Material(
    name="Detector-clearance air",
    nuclide_composition={"N14": 3.969077e-5, "O16": 1.062057e-5},
    temperature=293.6,
)
ne213 = mcdc.Material(
    name="NE213 active scintillator",
    nuclide_composition={"H1": 4.820e-2, "C12": 3.976e-2},
    temperature=293.6,
)
polyethylene = mcdc.Material(
    name="Polyethylene light guide",
    nuclide_composition={"H1": 8.08e-2, "C12": 4.03e-2},
    temperature=293.6,
)

# ======================================================================================
# Geometry
# ======================================================================================

# Coordinate y follows the source and measurement axis.
x_min = mcdc.Surface.PlaneX(x=-22.85, boundary_condition="vacuum")
x_max = mcdc.Surface.PlaneX(x=22.85, boundary_condition="vacuum")
y_world_min = mcdc.Surface.PlaneY(y=-10.0, boundary_condition="vacuum")
y_front = mcdc.Surface.PlaneY(y=5.3)
y_back = mcdc.Surface.PlaneY(y=76.4, boundary_condition="vacuum")
z_min = mcdc.Surface.PlaneZ(z=-22.85, boundary_condition="vacuum")
z_max = mcdc.Surface.PlaneZ(z=22.85, boundary_condition="vacuum")

detector_center_y = 5.3 + DETECTOR_DEPTH_CM
detector_radius = mcdc.Surface.CylinderZ(
    name="NE213 radius", center=[0.0, detector_center_y], radius=1.91
)
clearance_radius = mcdc.Surface.CylinderZ(
    name="Detector insertion clearance",
    center=[0.0, detector_center_y],
    radius=2.5,
)
detector_bottom = mcdc.Surface.PlaneZ(z=-1.91)
detector_top = mcdc.Surface.PlaneZ(z=1.91)

world_region = +x_min & -x_max & +y_world_min & -y_back & +z_min & -z_max
block_region = +x_min & -x_max & +y_front & -y_back & +z_min & -z_max
insertion_region = -clearance_radius & +detector_bottom & -z_max
active_region = -detector_radius & +detector_bottom & -detector_top
light_guide_region = -detector_radius & +detector_top & -z_max
clearance_region = +detector_radius & -clearance_radius & +detector_bottom & -z_max

source_side_air = mcdc.Cell(
    name="Source-side air", region=world_region & ~block_region, fill=source_air
)
sic_block = mcdc.Cell(
    name="SiC block", region=block_region & ~insertion_region, fill=sic
)
detector_cell = mcdc.Cell(name="NE213 active volume", region=active_region, fill=ne213)
light_guide_cell = mcdc.Cell(
    name="Polyethylene light guide", region=light_guide_region, fill=polyethylene
)
clearance_cell = mcdc.Cell(
    name="Detector clearance", region=clearance_region, fill=detector_clearance_air
)
simulation.set_model(
    [source_side_air, sic_block, detector_cell, light_guide_cell, clearance_cell]
)

# ======================================================================================
# Correlated D-T source
# ======================================================================================

# At each of the 19 benchmark polar-cosine nodes, reconstruct a 72-point
# conditional energy PDF from the derived support, mean, and standard deviation.
# MC/DC samples the piecewise-linear angular PDF and uses unit-base interpolation
# between the neighboring conditional energy PDFs.
source_energy_fraction = np.linspace(0.0, 1.0, SOURCE_ENERGY_POINTS)
source_energy_grid_mev = (
    SOURCE_ENERGY_MIN_MEV[:, None]
    + source_energy_fraction * (SOURCE_ENERGY_MAX_MEV - SOURCE_ENERGY_MIN_MEV)[:, None]
)
source_energy_pdf = np.exp(
    -0.5
    * (
        (source_energy_grid_mev - SOURCE_ENERGY_MEAN_MEV[:, None])
        / SOURCE_ENERGY_SDEV_MEV[:, None]
    )
    ** 2
)
source_energy_at_polar_cosine = np.stack(
    [source_energy_grid_mev * 1.0e6, source_energy_pdf / 1.0e6], axis=1
)

source = mcdc.Source(
    name="D-T neutron source",
    position=[0.0, 0.0, 0.0],
    direction=[0.0, 1.0, 0.0],
    polar_cosine=(SOURCE_MU, SOURCE_RELATIVE_YIELD),
    azimuthal=[0.0, 2.0 * np.pi],
    energy_at_polar_cosine=source_energy_at_polar_cosine,
)
simulation.set_sources([source])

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
