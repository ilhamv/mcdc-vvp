"""Process registered VVP suites and collect their results."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

# ======================================================================================
# Bootstrap VVP imports
# ======================================================================================

REPO_DIR = Path(__file__).resolve().parent

# Support running this script from any working directory without installing VVP.
if str(REPO_DIR) not in sys.path:
    sys.path.insert(0, str(REPO_DIR))


# ======================================================================================
# Load suite configuration
# ======================================================================================

from configs.util import ALL_SUITES

# ======================================================================================
# Set up results
# ======================================================================================

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--sinbad_root", type=Path, help="Directory containing the SINBAD packages."
)
args = parser.parse_args()

results_dir = REPO_DIR / "results"
results_dir.mkdir(parents=True, exist_ok=True)


# ======================================================================================
# Process registered suites and collect their results
# ======================================================================================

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
        if suite == "validation/sinbad":
            if args.sinbad_root is None:
                parser.error("Pass --sinbad_root PATH to process the SINBAD run.")
            command.append(str(args.sinbad_root.expanduser().resolve()))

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

    destination = results_dir / suite
    destination.parent.mkdir(parents=True, exist_ok=True)

    if destination.exists():
        shutil.rmtree(destination)

    shutil.move(str(suite_results), str(destination))


# ======================================================================================
# Summary
# ======================================================================================

print()
print(f"Results: {results_dir}")
print("Processing and collection complete.")
