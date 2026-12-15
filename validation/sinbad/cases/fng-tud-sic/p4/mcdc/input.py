"""FNG/TUD SiC P4. Run `python input.py` here with MC/DC."""

import sys
from pathlib import Path

benchmark = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(benchmark / "mcdc"), str(benchmark)]
from model import build_model

simulation = build_model(label="P4", depth=58.42)

if __name__ == "__main__":
    simulation.run()
