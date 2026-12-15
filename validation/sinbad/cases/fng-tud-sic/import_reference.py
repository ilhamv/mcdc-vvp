"""Import local reference data for fng-tud-sic."""

import re
import sys
from pathlib import Path

import numpy as np

benchmark = Path(__file__).resolve().parent
sys.path.insert(0, str(benchmark.parents[1]))
from reference import reference_inputs, save_reference, fng_source, table, numeric_rows

inputs = reference_inputs("tud_sic")
text = (inputs / "tudsic-e.md").read_text()
mu, intensity, energy, yields, _ = fng_source(text)

rows = numeric_rows(table(text, "Spectral neutron fluence"))
spectrum = np.loadtxt(rows[1:])
edges = np.append(float(rows[0]), spectrum[:, 0])
# Recover the missing bin boundary at the repeated edge.
for i in np.flatnonzero(np.diff(edges) == 0):
    edges[i + 1] = (edges[i] + edges[i + 2]) / 2
fluence = spectrum[:, 1:].T

uncertainty = table(text, "Uncertainties of the measured neutron fluences")
rows = [
    line.split() for line in uncertainty.splitlines() if re.match(r"\s*[\d>]", line)
]
limits = [float(row[2]) for row in rows[:-1]]
relative = np.array([row[-4:] for row in rows], dtype=float)
midpoints = (edges[:-1] + edges[1:]) / 2
indices = np.searchsorted(limits, midpoints, side="right")

save_reference(
    benchmark,
    mu=mu,
    intensity=intensity,
    energy_mev=energy,
    yields=yields,
    edges_mev=edges,
    fluence=fluence,
    sdev=fluence * relative[indices].T,
)
