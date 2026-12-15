"""Import local reference data for oktavian-si-60."""

import re
import sys
from pathlib import Path

import numpy as np

benchmark = Path(__file__).resolve().parent
sys.path.insert(0, str(benchmark.parents[1]))
from reference import reference_inputs, save_reference, table, numeric_rows

inputs = reference_inputs("oktav_si")
source = (inputs / "SI63dn.i").read_text()
cards = {}
for line in re.sub(r"&\s*\n", " ", source).splitlines():
    fields = line.split()
    if fields and fields[0] in ("si2", "sp2", "ds3"):
        cards[fields[0]] = fields[1:]

text = (inputs / "oksi-exp.md").read_text()
neutron = table(text, "Measured neutron leakage spectrum")
gamma = table(text, "Measured gamma-ray leakage spectrum from a Si sphere of 60 cm")
spectrum = np.loadtxt(numeric_rows(neutron))[::-1]
save_reference(
    benchmark,
    mu=np.array(cards["si2"][1:], dtype=float),
    intensity=np.array(cards["sp2"], dtype=float),
    energy_mev=np.array(cards["ds3"], dtype=float),
    # Use lower boundaries where adjacent bins disagree in the last digit.
    edges_mev=np.append(spectrum[:, 0], spectrum[-1, 1]),
    neutron=spectrum,
    gamma=np.loadtxt(numeric_rows(gamma)),
)
