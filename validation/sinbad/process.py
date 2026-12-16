"""Process a completed SINBAD validation Maestro study."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

from util import load_tasks, require_reference, case_directory, output_file

# ======================================================================================
# Command-line arguments
# ======================================================================================

parser = argparse.ArgumentParser(description="Process the MC/DC VVP SINBAD suite.")
parser.add_argument(
    "maestro_run",
    nargs="?",
    default=None,
    help="Maestro run directory; defaults to the latest maestro_run_*.",
)
args = parser.parse_args()


# ======================================================================================
# Select the Maestro run
# ======================================================================================

suite_dir = Path(__file__).resolve().parent

if args.maestro_run is None:
    maestro_runs = sorted(
        suite_dir.glob("maestro_run_*"), key=lambda path: path.stat().st_mtime
    )
    if not maestro_runs:
        raise FileNotFoundError("No maestro_run_* directory found.")
    maestro_run = maestro_runs[-1]
else:
    maestro_run = Path(args.maestro_run).expanduser()
    if not maestro_run.is_absolute():
        maestro_run = suite_dir / maestro_run

launch_config_file = maestro_run / "launch_config.yaml"
task_file = maestro_run / "task.yaml"

if not launch_config_file.is_file():
    raise FileNotFoundError(f"Launch config not found: {launch_config_file}")
if not task_file.is_file():
    raise FileNotFoundError(f"Task config not found: {task_file}")


# ======================================================================================
# Load the saved configuration and prepare results
# ======================================================================================

with launch_config_file.open("r") as file:
    launch_config = yaml.safe_load(file)

configured, tasks = load_tasks(task_file)
require_reference(suite_dir, configured)

results_dir = suite_dir / "results"
if results_dir.is_dir():
    shutil.rmtree(results_dir)
comparison_dir = results_dir / "comparison"
comparison_dir.mkdir(parents=True)

shutil.copy2(launch_config_file, results_dir / "launch_config.yaml")
shutil.copy2(task_file, results_dir / "task.yaml")


# ======================================================================================
# Process cases and collect their figures
# ======================================================================================

for benchmark, cases in configured.items():
    benchmark_dir = suite_dir / "cases" / benchmark
    processor = benchmark_dir / "process.py"

    # Use the saved particle counts, even if the current task.yaml has changed.
    outputs = []
    for case, task in cases.items():
        case_dir = case_directory(suite_dir, benchmark, case)
        outputs.append(output_file(case_dir, task["N_particle"]))

    print(f"Processing {benchmark}", flush=True)
    subprocess.run(
        [sys.executable, processor, *outputs, "--results", comparison_dir],
        cwd=benchmark_dir,
        check=True,
    )


# ======================================================================================
# Summary
# ======================================================================================

print()
print(f"Maestro run: {maestro_run}")
print(f"Platform   : {launch_config['platform']}")
print(f"Nodes      : {launch_config['N_node'] or launch_config['case_nodes']}")
print(f"Processes  : {launch_config['N_process'] or launch_config['case_processes']}")
print(f"Cases      : {len(tasks)}")
print(f"Results    : {results_dir}")
print("Processing complete.")
