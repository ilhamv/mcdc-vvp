"""Shared verification output checks."""

from pathlib import Path

from configs.util import existing_output


def case_outputs_complete(case_dir, sample_counts, target="cpu"):
    """Return whether every expected sample output exists for a case."""
    case_dir = Path(case_dir)
    # Check every sample for target mismatches before submitting a partial case.
    complete = [
        existing_output(case_dir / f"output_{int(count)}.h5", target)
        for count in sample_counts
    ]
    return all(complete)
