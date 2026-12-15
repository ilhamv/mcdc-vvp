"""Shared configuration helpers for the SINBAD validation suite."""

from pathlib import Path

import yaml

SINBAD_PACKAGE_TOKENS = {
    "oktavian-si-60": "oktav_si",
    "fng-tud-sic": "tud_sic",
}

RUNNABLE_CASES = {
    "oktavian-si-60": {"neutron_leakage"},
    "fng-tud-sic": {"p1", "p2", "p3", "p4"},
}


# ======================================================================================
# Suite tasks and SINBAD inputs
# ======================================================================================


def load_tasks(task_file):
    """Read the configured benchmarks and list their runnable cases."""
    with Path(task_file).open() as stream:
        configured = yaml.safe_load(stream)

    # Cleanup also uses this list, so keep it limited to runnable cases.
    tasks = []
    for benchmark, cases in configured.items():
        for case, task in cases.items():
            if case not in RUNNABLE_CASES[benchmark]:
                raise ValueError(f"Case '{benchmark}/{case}' is not runnable.")
            tasks.append((benchmark, case, task))

    return configured, tasks


def resolve_sinbad_inputs(sinbad_root, benchmark):
    """Locate the licensed input directory for a supported benchmark."""
    sinbad_root = Path(sinbad_root).expanduser().resolve()
    if not sinbad_root.is_dir():
        raise FileNotFoundError(f"SINBAD repository not found: {sinbad_root}")

    token = SINBAD_PACKAGE_TOKENS.get(benchmark)
    if token is None:
        raise ValueError(f"No SINBAD package mapping is defined for '{benchmark}'.")

    matches = sorted(sinbad_root.glob(f"*{token}*/00_Report/10_Inputs"))
    if len(matches) != 1:
        raise FileNotFoundError(
            f"Expected one '{token}' package below {sinbad_root}, found {len(matches)}."
        )
    return matches[0]


# ======================================================================================
# Helpers
# ======================================================================================


# Case and output paths
def case_directory(suite_dir, benchmark, case):
    """Return the directory containing one benchmark case."""
    return Path(suite_dir) / benchmark / case


def output_file(case_dir, N_particle):
    """Return the expected output path for one configured case."""
    return Path(case_dir) / f"output_{N_particle}.h5"


# Plotting arguments
def plot_arguments(output, sinbad_inputs):
    """Return the positional arguments used by every runnable case plot."""
    return [str(output), str(sinbad_inputs)]
