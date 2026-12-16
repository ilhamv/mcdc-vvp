"""Select complete verification cases and collect their figures."""

import shutil

import numpy as np
import yaml


def completed_cases(suite_dir):
    """A convergence curve needs every configured sample, possibly from several runs."""
    with (suite_dir / "task.yaml").open() as stream:
        tasks = yaml.safe_load(stream)

    completed = {}
    for name, task in tasks.items():
        case_dir = suite_dir / "cases" / name
        if "N_active_min" in task:
            counts = np.rint(
                np.geomspace(task["N_active_min"], task["N_active_max"], task["N_task"])
            ).astype(int)
        else:
            counts = np.logspace(
                task["logN_min"], task["logN_max"], task["N_task"], dtype=int
            )

        outputs = [case_dir / f"output_{count}.h5" for count in counts]
        if not all(path.is_file() for path in outputs):
            print(f"Skip incomplete case: {name}")
            continue
        completed[name] = (task, outputs[-1])

    return completed


def prepare_results(suite_dir):
    """Start a fresh collection only when there are complete cases."""
    results_dir = suite_dir / "results"
    if results_dir.is_dir():
        shutil.rmtree(results_dir)
    results_dir.mkdir()
    shutil.copy2(suite_dir / "task.yaml", results_dir)
    return results_dir


def clear_case_figures(case_dir):
    """Remove figures left by an earlier processing run."""
    for pattern in ("*.png", "*.gif"):
        for figure in case_dir.glob(pattern):
            figure.unlink()


def collect_case_figures(case_dir, destination, patterns=("*.png", "*.gif")):
    """Move generated figures into the suite results directory."""
    destination.mkdir(exist_ok=True)
    for pattern in patterns:
        for figure in case_dir.glob(pattern):
            figure.replace(destination / f"{case_dir.name}_{figure.name}")
