"""Import local reference data for rfnc-photon-compounds."""

import re
import sys
from pathlib import Path

import numpy as np

benchmark = Path(__file__).resolve().parent
sys.path.insert(0, str(benchmark.parents[1]))
from reference import reference_inputs, save_reference

inputs = reference_inputs("rfnc_ph2")
text = (inputs / "rfnc_g2-a.md").read_text()
uncertainty = re.search(
    r"Sum of the above mentioned uncertainties\s+is\s+([\d.]+)%", text
)
save_reference(
    benchmark,
    spectra=np.loadtxt(inputs / "tab2res.txt", skiprows=6),
    relative_uncertainty=float(uncertainty[1]) / 100,
)
