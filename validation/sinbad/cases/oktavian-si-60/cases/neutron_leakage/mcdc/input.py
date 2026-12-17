"""OKTAVIAN Si-60 neutron leakage. Run `python input.py` here with MC/DC."""

import sys
from pathlib import Path

benchmark = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(benchmark / "mcdc"), str(benchmark)]
from model import build_model

simulation = build_model(gamma=False)

if __name__ == "__main__":
    simulation.run()
