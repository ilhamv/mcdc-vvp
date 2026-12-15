"""Run one multigroup fixed-source code-to-code case over its particle-count study."""

import argparse
import shlex
import subprocess
import sys
from pathlib import Path

import yaml

from util import particle_counts

REPO_DIR = Path(__file__).resolve().parents[4]
if str(REPO_DIR) not in sys.path:
    sys.path.insert(0, str(REPO_DIR))

from configs.constant import TARGETS
from configs.util import existing_output, mcdc_flags

# ======================================================================================
# Command-line arguments
# ======================================================================================

parser = argparse.ArgumentParser(
    description="Run one MC/DC VVP multigroup fixed-source code-to-code case."
)
parser.add_argument("--name", required=True, help="Verification case name.")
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
case_dir = suite_dir / "cases" / args.name
task_file = suite_dir / args.task_file

if not case_dir.is_dir():
    raise FileNotFoundError(f"Case directory not found: {case_dir}")


# ======================================================================================
# Load task definition
# ======================================================================================

with task_file.open("r") as f:
    tasks = yaml.safe_load(f)

if args.name not in tasks:
    raise ValueError(f"Case '{args.name}' is not listed in {task_file}")

task = tasks[args.name]


# ======================================================================================
# Run particle-count tasks
# ======================================================================================

for N_particle in particle_counts(
    task["logN_min"],
    task["logN_max"],
    task["N_task"],
):
    N_particle = int(N_particle)

    output = f"output_{N_particle}"
    output_file = case_dir / f"{output}.h5"

    if existing_output(output_file, args.target):
        print(f"Skip existing output: {args.name}, N={N_particle}")
        continue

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
    print(f"Case                : {args.name}")
    print(f"Particles per batch : {N_particle}")
    print(f"Python              : {sys.executable}")
    print(f"Command             : {shlex.join(command)}")
    print("=" * 80)

    subprocess.run(
        command,
        cwd=case_dir,
        check=True,
    )
