"""Shared configuration helpers for the SINBAD validation suite."""

import argparse
from pathlib import Path

import yaml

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


def require_reference(suite_dir, benchmarks):
    """Check for imported data before submitting jobs or replacing results."""
    for benchmark in benchmarks:
        if not (suite_dir / "cases" / benchmark / "reference.npz").is_file():
            raise FileNotFoundError(
                f"Missing reference data for {benchmark}. Run "
                f"python {suite_dir / 'cases' / benchmark / 'import_reference.py'} "
                "--reference /path/to/sinbad"
            )


def case_directory(suite_dir, benchmark, case):
    """Return the MC/DC run directory for a case."""
    case_dir = Path(suite_dir) / "cases" / benchmark / case
    if (case_dir / "mcdc").is_dir():
        return case_dir / "mcdc"
    return case_dir


def output_file(case_dir, N_particle):
    """Return the expected output path for one configured case."""
    return Path(case_dir) / f"output_{N_particle}.h5"


def benchmark_outputs(benchmark_dir):
    """Select the suite's saved outputs or discover local runs for one benchmark."""
    parser = argparse.ArgumentParser(
        description=f"Process {benchmark_dir.name} results."
    )
    parser.add_argument("outputs", nargs="*", type=Path, help="MC/DC output files")
    parser.add_argument("--results", type=Path, help="Suite comparison directory")
    args = parser.parse_args()

    if args.outputs:
        return args.outputs, args.results

    outputs = []
    for case in sorted(RUNNABLE_CASES[benchmark_dir.name]):
        case_dir = case_directory(benchmark_dir.parents[1], benchmark_dir.name, case)
        output = case_dir / "output.h5"
        if not output.is_file():
            numbered = list(case_dir.glob("output_*.h5"))
            if not numbered:
                print(f"Skipping {case}: no MC/DC output")
                continue
            if len(numbered) > 1:
                parser.error(f"Specify which MC/DC output to use in {case_dir}")
            output = numbered[0]
        outputs.append(output)

    if not outputs:
        raise SystemExit(f"No MC/DC outputs found for {benchmark_dir.name}.")
    return outputs, args.results
