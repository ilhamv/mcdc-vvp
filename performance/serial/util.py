"""Shared definitions for serial-performance tasks."""

from pathlib import Path
import sys

import numpy as np

# Make shared performance helpers available when launching from this suite.
REPO_DIR = Path(__file__).resolve().parents[2]
if str(REPO_DIR) not in sys.path:
    sys.path.insert(0, str(REPO_DIR))

from performance.metrics import output_complete, tally_score_paths

MODES = ("numba", "python")


# ======================================================================================
# Execution modes and particle counts
# ======================================================================================


def task_modes(task):
    """Return the execution modes enabled for a serial-performance case."""
    modes = tuple(mode for mode in MODES if mode in task)
    if not modes:
        raise ValueError("Each case must define a numba and/or python task block.")
    return modes


def task_particle_counts(task, mode):
    """Return logarithmically spaced particle counts for one execution mode."""
    settings = task[mode]
    return np.logspace(
        settings["logN_min"], settings["logN_max"], settings["N_task"], dtype=int
    )


# ======================================================================================
# Completed case outputs
# ======================================================================================


def case_outputs_complete(case_dir, task, mode, platform):
    """Return whether all configured outputs exist for one case and mode."""
    output_dir = output_directory(case_dir, platform)
    return all(
        output_complete(output_dir / f"{output_name(mode, count)}.h5")
        for count in task_particle_counts(task, mode)
    )


# ======================================================================================
# Output paths
# ======================================================================================


def output_directory(case_dir, platform):
    """Keep each platform's outputs separate within a case."""
    return Path(case_dir) / "outputs" / platform


def output_name(mode, N_particle):
    """Return the case-local output name for one mode and particle count."""
    return f"output_{mode}_{int(N_particle)}"
