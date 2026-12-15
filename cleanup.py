"""Remove generated outputs and processed results from all registered VVP suites."""

import shutil
import subprocess
import sys

from configs.constant import ALL_SUITES, REPO_DIR, RESULTS_DIR

# ======================================================================================
# Clean registered suites
# ======================================================================================

for suite in ALL_SUITES:
    suite_dir = REPO_DIR / suite
    cleaner = suite_dir / "cleanup.py"

    if not suite_dir.is_dir():
        raise FileNotFoundError(f"Suite directory not found: {suite_dir}")

    if not cleaner.is_file():
        print(f"Skip suite without cleanup.py: {suite}")
        continue

    print("=" * 80)
    print(f"Cleaning suite: {suite}")
    print("=" * 80)

    subprocess.run(
        [sys.executable, str(cleaner)],
        cwd=suite_dir,
        check=True,
    )


# ======================================================================================
# Remove collected results
# ======================================================================================

if RESULTS_DIR.is_dir():
    shutil.rmtree(RESULTS_DIR)


# ======================================================================================
# Summary
# ======================================================================================

print()
print("Cleanup complete.")
