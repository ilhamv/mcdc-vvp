"""Process available MC/DC and OpenMC results for SINBAD benchmarks."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from util import (
    RUNNABLE_CASES,
    load_tasks,
    require_reference,
    case_directory,
    output_file,
    openmc_statepoints,
)

argparse.ArgumentParser(description=__doc__).parse_args()

# ======================================================================================
# Select completed cases
# ======================================================================================

suite_dir = Path(__file__).resolve().parent
task_file = suite_dir / "task.yaml"
_, tasks = load_tasks(task_file)
completed = {}
for benchmark, case, task in tasks:
    case_dir = case_directory(suite_dir, benchmark, case)
    output = output_file(case_dir, task["N_particle"])
    if not output.is_file():
        print(f"Skip missing output: {output}")
        continue
    completed.setdefault(benchmark, []).append(output)

# Include standalone OpenMC cases even when MC/DC cannot run them yet.
for benchmark in RUNNABLE_CASES:
    statepoints = openmc_statepoints(suite_dir / "cases" / benchmark)
    if statepoints:
        completed.setdefault(benchmark, []).extend(statepoints)

if not completed:
    print("No SINBAD outputs found.")
    raise SystemExit(0)

require_reference(suite_dir, completed)

# ======================================================================================
# Process each benchmark and collect comparison figures
# ======================================================================================

results_dir = suite_dir / "results"
if results_dir.is_dir():
    shutil.rmtree(results_dir)
comparison_dir = results_dir / "comparison"
comparison_dir.mkdir(parents=True)
shutil.copy2(task_file, results_dir)

for benchmark, outputs in completed.items():
    benchmark_dir = suite_dir / "cases" / benchmark
    processor = benchmark_dir / "process.py"
    print(f"Processing {benchmark}", flush=True)
    subprocess.run(
        [sys.executable, processor, *outputs, "--results", comparison_dir],
        cwd=benchmark_dir,
        check=True,
    )


print(f"Processed {len(list(comparison_dir.glob('*.png')))} cases into {results_dir}")
