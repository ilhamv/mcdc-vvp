"""Build and launch the MC/DC serial-performance study with Maestro."""

import argparse
import subprocess
import sys
from pathlib import Path

import yaml

# ======================================================================================
# Shared configuration and suite imports
# ======================================================================================

REPO_DIR = Path(__file__).resolve().parents[2]
if str(REPO_DIR) not in sys.path:
    sys.path.insert(0, str(REPO_DIR))

from configs.platform_config import PLATFORMS
from configs.util import (
    resolve_task_resources,
    get_batch_config,
    get_case_walltime,
)
from util import task_modes, case_outputs_complete

# ======================================================================================
# Command-line arguments
# ======================================================================================

parser = argparse.ArgumentParser(
    description="Launch the MC/DC serial-performance suite."
)
parser.add_argument("--platform", choices=PLATFORMS)
parser.add_argument("--target", choices=("cpu",), default="cpu")
parser.add_argument(
    "--walltime",
    type=float,
    default=None,
    help="Override every case-mode job walltime uniformly, in hours.",
)
parser.add_argument("--N_node", type=int, default=None)
args = parser.parse_args()
run_local = args.platform is None
platform = PLATFORMS.get(args.platform)
platform_name = args.platform or "local"


# ======================================================================================
# Paths
# ======================================================================================

suite_dir = Path(__file__).resolve().parent
run_case = suite_dir / "run_case.py"
study_file = suite_dir / f"study_{platform_name}.yaml"


# ======================================================================================
# Suite tasks and batch settings
# ======================================================================================

with (suite_dir / "task.yaml").open() as stream:
    tasks = yaml.safe_load(stream)
if not tasks:
    print("No tasks configured for this suite.")
    raise SystemExit(0)

for modes in tasks.values():
    resolve_task_resources(modes, platform, args.N_node, max_nodes=1)
if not run_local:
    batch = get_batch_config(args.platform)


# ======================================================================================
# Build Maestro study
# ======================================================================================

# Each case and execution mode becomes one independent Maestro step.
steps = []
case_walltimes = {}
skipped_tasks = []
for case_name, task in tasks.items():
    case_dir = suite_dir / "cases" / case_name
    input_file = case_dir / "input.py"
    if not input_file.is_file():
        raise FileNotFoundError(f"Serial-performance input not found: {input_file}")

    for mode in task_modes(task):
        step_name = f"{case_name.replace('-', '_')}_{mode}"
        if case_outputs_complete(case_dir, task, mode, platform_name):
            skipped_tasks.append(step_name)
            print(f"Skip complete case and mode: {case_name}, {mode}")
            continue

        command = f"{sys.executable} {run_case} --name {case_name} --mode {mode}"
        run = {"cmd": command}
        if not run_local:
            walltime = get_case_walltime(task[mode], platform, args.walltime)
            run["cmd"] += f' --platform {args.platform} --launcher "$(LAUNCHER)"'
            case_walltimes[step_name] = walltime
            run.update(nodes=1, procs=1, walltime=walltime, exclusive=True)

        steps.append(
            {
                "name": step_name,
                "description": f"Run serial-performance case: {case_name}, {mode}",
                "run": run,
            }
        )

if not steps:
    print("All configured cases are complete; nothing to launch.")
    raise SystemExit(0)

study = {
    "description": {
        "name": f"maestro_run_{platform_name}",
        "description": "MC/DC serial-performance suite",
    },
    "env": {"variables": {}},
    "study": steps,
}
if not run_local:
    study["batch"] = batch

# ======================================================================================
# Write Maestro study
# ======================================================================================

with study_file.open("w") as stream:
    yaml.dump(study, stream, sort_keys=False)

# ======================================================================================
# Launch Maestro
# ======================================================================================

subprocess.run(["maestro", "run", study_file.name], cwd=suite_dir, check=True)

# ======================================================================================
# Store launch metadata
# ======================================================================================

# Save the effective configuration alongside the generated Maestro run.
maestro_runs = sorted(
    suite_dir.glob(f"maestro_run_{platform_name}_*"),
    key=lambda path: path.stat().st_mtime,
)
if not maestro_runs:
    raise RuntimeError("Maestro did not create a maestro_run_* directory.")
latest_run = maestro_runs[-1]

launch_config = {
    "platform": platform_name,
    "scheduler": "local" if run_local else platform["scheduler"],
    "N_node": 1,
    "N_process": 1,
    "walltime": None if run_local else args.walltime,
    "case_walltimes": case_walltimes,
    "output_layout": 2,
}
with (latest_run / "launch_config.yaml").open("w") as stream:
    yaml.dump(launch_config, stream, sort_keys=False)
with (latest_run / "task.yaml").open("w") as stream:
    yaml.dump(tasks, stream, sort_keys=False)

# ======================================================================================
# Summary
# ======================================================================================

print(f"Platform : {platform_name}")
print("Nodes    : 1")
print("Procs    : 1")
print(f"Python   : {sys.executable}")
print(f"Jobs     : {len(steps)} (one per case and mode)")
print(f"Skipped  : {len(skipped_tasks)}")
print(f"Study    : {study_file}")

if not run_local:
    print(f"Scheduler: {platform['scheduler']}")
    print(f"Account  : {batch['bank']}")
    print(f"Queue    : {batch.get('queue')}")
    print("Exclusive: True")
    print("Walltimes:")
    for case_name, walltime in case_walltimes.items():
        print(f"  {case_name}: {walltime}")
