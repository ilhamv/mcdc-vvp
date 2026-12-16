"""Process complete cases in the multigroup code-to-code fixed-source verification suite."""

import argparse
import subprocess
import sys
from pathlib import Path

suite_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(suite_dir.parents[3]))

from verification.util import (
    completed_cases,
    prepare_results,
    clear_case_figures,
    collect_case_figures,
)
from util import require_reference_files

argparse.ArgumentParser(description=__doc__).parse_args()

completed = completed_cases(suite_dir)
if not completed:
    print("No complete verification cases found.")
    raise SystemExit(0)

references = {}
for case_name, (task, _) in completed.items():
    case_dir = suite_dir / "cases" / case_name
    references[case_name] = require_reference_files(case_dir, task["N_task"])[-1]

results_dir = prepare_results(suite_dir)
convergence_dir = results_dir / "convergence"
comparison_dir = results_dir / "comparison"
reference_dir = results_dir / "reference"

# ======================================================================================
# Process cases and collect their figures
# ======================================================================================

for case_name, (task, output) in completed.items():
    case_dir = suite_dir / "cases" / case_name
    process_script = case_dir / "process.py"
    print(f"Processing {case_name}")
    clear_case_figures(case_dir)

    # Generate and collect convergence figures over the particle-count study.
    subprocess.run(
        [
            sys.executable,
            str(process_script),
            str(task["logN_min"]),
            str(task["logN_max"]),
            str(task["N_task"]),
        ],
        cwd=case_dir,
        check=True,
    )
    collect_case_figures(
        case_dir,
        convergence_dir,
        ("convergence_*.png",),
    )
    collect_case_figures(
        case_dir,
        reference_dir,
        ("reference_*.png", "reference_*.gif"),
    )

    # Compare the participating codes at the largest shared sample size.
    reference_output = references[case_name]
    plot_script = case_dir / "plot.py"
    subprocess.run(
        [
            sys.executable,
            str(plot_script),
            str(output),
            str(reference_output),
            str(output),
            str(reference_output),
        ],
        cwd=case_dir,
        check=True,
    )
    collect_case_figures(
        case_dir,
        comparison_dir,
        ("comparison.gif", "difference.gif", "comparison.png", "difference.png"),
    )


print(f"Processed {len(completed)} cases into {results_dir}")
