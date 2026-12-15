"""Process registered VVP suites and collect their results."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from configs.constant import RESULTS_DIR, ALL_SUITES, REPO_DIR, REFERENCE_SUITES

# ======================================================================================
# Command-line arguments
# ======================================================================================

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--reference",
    action="append",
    type=Path,
    metavar="PATH",
    help="External reference directory. Repeat for additional directories.",
)
args = parser.parse_args()

# ======================================================================================
# Process registered suites and collect their results
# ======================================================================================

RESULTS_DIR.mkdir(parents=True, exist_ok=True)

for suite in ALL_SUITES:
    suite_dir = REPO_DIR / suite
    processor = suite_dir / "process.py"
    suite_results = suite_dir / "results"

    if not suite_dir.is_dir():
        raise FileNotFoundError(f"Suite directory not found: {suite_dir}")

    maestro_runs = list(suite_dir.glob("maestro_run_*"))

    # Generate suite results from the latest Maestro run when one is available.
    if processor.is_file() and maestro_runs:
        print("=" * 80)
        print(f"Processing suite: {suite}")
        print("=" * 80)

        command = [sys.executable, str(processor)]
        if suite in REFERENCE_SUITES:
            if not args.reference:
                parser.error(f"Pass --reference PATH to process {suite}.")
            for path in args.reference:
                command.extend(["--reference", str(path.expanduser().resolve())])

        subprocess.run(
            command,
            cwd=suite_dir,
            check=True,
        )

    # Existing suite results remain collectable without a recorded Maestro run.
    if not suite_results.is_dir():
        print(f"Skip suite without processable results: {suite}")
        continue

    print("=" * 80)
    print(f"Collecting suite: {suite}")
    print("=" * 80)

    destination = RESULTS_DIR / suite
    destination.parent.mkdir(parents=True, exist_ok=True)

    if destination.exists():
        shutil.rmtree(destination)

    shutil.move(str(suite_results), str(destination))


# ======================================================================================
# Summary
# ======================================================================================

print()
print(f"Results: {RESULTS_DIR}")
print("Processing and collection complete.")
