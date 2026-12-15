"""Import local reference data for fng-sic."""

import sys
from pathlib import Path

import numpy as np

benchmark = Path(__file__).resolve().parent
sys.path.insert(0, str(benchmark.parents[1]))
from reference import reference_inputs, save_reference, fng_source

inputs = reference_inputs("fng_sic")
text = (inputs / "fngsic-e.md").read_text()
_, intensity, energy, yields, angles = fng_source(text)

# The activation and TLD models approximate each spectrum with a Gaussian.
weights = yields * np.gradient(energy, axis=1)
weights[:, [0, -1]] *= 0.5
mean = np.average(energy, axis=1, weights=weights)
variance = np.average((energy - mean[:, None]) ** 2, axis=1, weights=weights)
save_reference(
    benchmark,
    mu=angles,
    intensity=intensity,
    mean_mev=mean.round(6),
    sdev_mev=np.sqrt(variance).round(6),
    min_mev=energy.min(axis=1),
    max_mev=energy.max(axis=1),
)
