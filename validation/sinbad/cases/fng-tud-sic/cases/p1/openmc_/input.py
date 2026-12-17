"""FNG/TUD SiC P1. Run `python input.py` here, then `openmc`."""

import sys
from pathlib import Path

benchmark = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(benchmark / "openmc_"), str(benchmark)]
from model import build_model, export_inputs

model = build_model(depth=12.70)

if __name__ == "__main__":
    export_inputs(model)
