"""Helpers for importing local SINBAD reference data."""

import argparse
import re
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np


def reference_inputs(token):
    """Find the benchmark under a SINBAD collection or in a single package."""
    parser = argparse.ArgumentParser(description="Import local SINBAD reference data.")
    parser.add_argument(
        "--reference",
        type=Path,
        required=True,
        metavar="PATH",
        help="Directory containing unpacked SINBAD packages or the benchmark package itself.",
    )
    root = parser.parse_args().reference.expanduser().resolve()
    inputs = root / "00_Report" / "10_Inputs"
    if inputs.is_dir():
        return inputs

    matches = list(root.glob(f"*{token}*/00_Report/10_Inputs"))
    if len(matches) != 1:
        raise FileNotFoundError(
            f"Expected one {token} package in {root}, found {len(matches)}."
        )
    return matches[0]


def save_reference(benchmark, **data):
    """Replace the previous import only after the new file is complete."""
    destination = benchmark / "benchmark_data_reference.npz"
    with TemporaryDirectory(dir=benchmark) as temp:
        output = Path(temp) / destination.name
        np.savez(output, **data)
        output.chmod(0o600)
        output.replace(destination)
    print(f"Imported {destination}")


def fng_source(text):
    angular = table(text, "Angular dependence of the source intensity")
    mu, intensity = np.loadtxt(numeric_rows(angular)).T

    # Each group of columns gives energy and yield pairs for successive directions.
    distribution = table(text, "Angular dependence of the source energy distribution")
    groups = re.split(r"(?m)^COS\(THETA\)=(?=[-\d])", distribution)[1:]
    pairs = np.hstack(
        [np.loadtxt(numeric_rows(group.split("\n", 1)[1])) for group in groups]
    )
    angles = [float(x) for x in re.findall(r"COS\(THETA\)=([-\d.]+)", distribution)]
    if not np.allclose(mu, angles, atol=5.1e-5, rtol=0):
        raise ValueError("Inconsistent FNG source directions.")

    # Use increasing direction cosines, preserving the order of each spectrum.
    return (
        mu[::-1],
        intensity[::-1],
        pairs[:, ::2].T[::-1],
        pairs[:, 1::2].T[::-1],
        np.array(angles[::-1]),
    )


def table(text, title):
    return text.split(title, 1)[1].split("```", 2)[1]


def numeric_rows(text):
    return [line for line in text.splitlines() if re.match(r"\s*-?\d", line)]
