"""Process registered VVP suites and collect their results."""

import argparse
import shutil
import subprocess
import sys

from configs.constant import RESULTS_DIR, ALL_SUITES, REPO_DIR

argparse.ArgumentParser(description=__doc__).parse_args()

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

    # SINBAD also processes OpenMC results without a matching MC/DC run.
    cases = suite_dir / "cases"
    if processor.is_file() and (
        any(cases.rglob("output_*.h5"))
        or (suite == "validation/sinbad" and any(cases.rglob("statepoint.30.h5")))
    ):
        print("=" * 80)
        print(f"Processing suite: {suite}")
        print("=" * 80)

        subprocess.run([sys.executable, str(processor)], cwd=suite_dir, check=True)

    # Also collect results processed directly in a suite.
    if not suite_results.is_dir():
        print(f"Skip suite without processable results: {suite}")
        continue

    # Older SINBAD runs stored figures in separate benchmark directories.
    if suite == "validation/sinbad":
        comparison = suite_results / "comparison"
        if not any(comparison.glob("*.png")):
            print(f"Skip suite without comparison plots: {suite}")
            continue

    print("=" * 80)
    print(f"Collecting suite: {suite}")
    print("=" * 80)

    destination = RESULTS_DIR / suite
    destination.parent.mkdir(parents=True, exist_ok=True)

    if destination.exists():
        shutil.rmtree(destination)

    if suite == "validation/sinbad":
        destination.mkdir()
        shutil.move(str(comparison), str(destination))
        task_file = suite_results / "task.yaml"
        if task_file.is_file():
            shutil.move(str(task_file), str(destination))
        if not any(suite_results.iterdir()):
            suite_results.rmdir()
    else:
        shutil.move(str(suite_results), str(destination))


# ======================================================================================
# Summary
# ======================================================================================

print()
print(f"Results: {RESULTS_DIR}")
print("Processing and collection complete.")
