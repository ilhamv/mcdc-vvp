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
        if not (
            suite_dir / "cases" / benchmark / "benchmark_data_reference.npz"
        ).is_file():
            raise FileNotFoundError(
                f"Missing reference data for {benchmark}. Run "
                f"python {suite_dir / 'cases' / benchmark / 'import_reference.py'} "
                "--reference /path/to/sinbad"
            )


def case_directory(suite_dir, benchmark, case):
    """Return the MC/DC run directory for a case."""
    case_dir = Path(suite_dir) / "cases" / benchmark / "cases" / case
    if (case_dir / "mcdc").is_dir():
        return case_dir / "mcdc"
    return case_dir


def output_file(case_dir, N_particle):
    """Return the expected output path for one configured case."""
    return Path(case_dir) / f"output_{N_particle}.h5"


def openmc_statepoints(benchmark_dir):
    """OpenMC runs are independent of the MC/DC launch configuration."""
    return sorted(benchmark_dir.glob("cases/*/openmc_/statepoint.30.h5"))


def benchmark_outputs(benchmark_dir):
    """Pair available MC/DC and OpenMC results by case."""
    parser = argparse.ArgumentParser(
        description=f"Process {benchmark_dir.name} results."
    )
    parser.add_argument(
        "outputs", nargs="*", type=Path, help="MC/DC outputs or OpenMC statepoints"
    )
    parser.add_argument("--results", type=Path, help="Suite comparison directory")
    args = parser.parse_args()

    # The suite supplies the MC/DC files matching task.yaml. When processing
    # a benchmark directly, discover local runs if no files were specified.
    outputs = args.outputs
    cases = RUNNABLE_CASES[benchmark_dir.name]
    if not outputs:
        for case in sorted(cases):
            case_dir = case_directory(
                benchmark_dir.parents[1], benchmark_dir.name, case
            )
            output = case_dir / "output.h5"
            if not output.is_file():
                numbered = list(case_dir.glob("output_*.h5"))
                if not numbered:
                    continue
                if len(numbered) > 1:
                    parser.error(f"Specify which MC/DC output to use in {case_dir}")
                output = numbered[0]
            outputs.append(output)

    mcdc = {}
    openmc = {}
    for output in outputs:
        case = output.absolute().parent.parent.name
        if output.name.startswith("statepoint."):
            openmc[case] = output
        else:
            if len(cases) == 1:
                (case,) = cases
            if case in mcdc:
                parser.error(f"Multiple MC/DC outputs for {case}")
            mcdc[case] = output

    # Direct calls with MC/DC files should still include available OpenMC runs.
    if not openmc:
        openmc = {p.parent.parent.name: p for p in openmc_statepoints(benchmark_dir)}
    if not mcdc and not openmc:
        print(f"No results found for {benchmark_dir.name}.")
    return {
        case: (mcdc.get(case), openmc.get(case))
        for case in sorted(mcdc.keys() | openmc.keys())
    }, args.results
