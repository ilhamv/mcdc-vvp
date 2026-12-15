"""Run one configured SINBAD validation case."""

import argparse
import shlex
import subprocess
import sys
from pathlib import Path

from util import case_directory, load_tasks, output_file

REPO_DIR = Path(__file__).resolve().parents[2]
if str(REPO_DIR) not in sys.path:
    sys.path.insert(0, str(REPO_DIR))

from configs.constant import TARGETS
from configs.util import existing_output, mcdc_flags

# ======================================================================================
# Command-line arguments
# ======================================================================================

parser = argparse.ArgumentParser(description="Run one MC/DC VVP SINBAD case.")
parser.add_argument("--benchmark", required=True, help="SINBAD benchmark directory.")
parser.add_argument(
    "--case", required=True, help="Case directory within the benchmark."
)
parser.add_argument("--task-file", default="task.yaml")
parser.add_argument(
    "--launcher",
    default="",
    help="Process launch command supplied by Maestro.",
)
parser.add_argument("--target", choices=TARGETS, default="cpu")
args = parser.parse_args()


# ======================================================================================
# Paths
# ======================================================================================

suite_dir = Path(__file__).resolve().parent
task_file = suite_dir / args.task_file
case_dir = case_directory(suite_dir, args.benchmark, args.case)


# ======================================================================================
# Load task definition
# ======================================================================================

configured, _ = load_tasks(task_file)
if args.benchmark not in configured or args.case not in configured[args.benchmark]:
    raise ValueError(
        f"Case '{args.benchmark}/{args.case}' is not listed in {task_file}."
    )
if not (case_dir / "input.py").is_file():
    raise FileNotFoundError(f"Case input not found: {case_dir / 'input.py'}")

task = configured[args.benchmark][args.case]
N_particle = task["N_particle"]


# ======================================================================================
# Check for an existing output
# ======================================================================================

output = f"output_{N_particle}"
expected_output = output_file(case_dir, N_particle)

if existing_output(expected_output, args.target):
    print(f"Skip existing output: {args.benchmark}/{args.case}, N={N_particle}")
    raise SystemExit(0)


# ======================================================================================
# Run case
# ======================================================================================

command = [
    *shlex.split(args.launcher),
    sys.executable,
    "input.py",
    *mcdc_flags(args.target),
    f"--N_particle={N_particle}",
    f"--output={output}",
    "--no-progress_bar",
]

print("=" * 80)
print(f"Benchmark           : {args.benchmark}")
print(f"Case                : {args.case}")
print(f"Particles per batch : {N_particle}")
print(f"Python              : {sys.executable}")
print(f"Command             : {shlex.join(command)}")
print("=" * 80)

subprocess.run(command, cwd=case_dir, check=True)
