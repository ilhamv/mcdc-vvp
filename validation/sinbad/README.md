# SINBAD Validation

This suite compares MC/DC predictions with experimental measurements from the SINBAD radiation shielding benchmarks.
The [SINBAD documentation](https://mcdc.readthedocs.io/en/dev/project/vvp/validation/sinbad.html) lists the included benchmarks, describes the experimental data, and explains the modeling and benchmarking decisions.
It also discusses recent findings, including discrepancies between MC/DC predictions and measurements.

## Import reference data

From this suite directory, run each selected benchmark’s importer once per checkout.
All cases and codes for that benchmark share the imported data.

```bash
benchmark=fng-tud-sic  # Example benchmark directory under cases/
python "cases/$benchmark/import_reference.py" --reference /path/to/sinbad
```

Point `--reference` at your unpacked SINBAD collection or the individual package directory.
Each importer writes a Git-ignored `reference.npz` in its benchmark directory. Rerun it when the reference data change.

## Quick local example

Run the commands from this suite directory with your [MC/DC environment](../../README.md#quick-local-example) active.
Launching here runs only this suite, regardless of the top-level `SUITES` list.
Set `MCDC_LIB` to the directory containing MC/DC’s native nuclear-data library.

For a small workflow test, set [task.yaml](task.yaml) to run only the FNG/TUD SiC P1 case with 100,000 particles per batch.

```yaml
fng-tud-sic:
  p1:
    N_particle: 100_000
```

Launch the study locally with one CPU process.
The launcher runs MC/DC in the case’s `mcdc/` subdirectory when present, or in the case directory otherwise.

```bash
python launch.py
```

After the study finishes, run `python process.py` from this suite directory.
It processes the benchmarks and cases in the saved Maestro study and writes comparison plots to `results/comparison/`.

You can also run `python process.py` from the repository root to process and collect all registered suites.
Find the SINBAD plots in `results/validation/sinbad/comparison/` and the saved launch and task files in `results/validation/sinbad/`.

## OpenMC comparison run

For cases with an `openmc_/` subdirectory, run OpenMC separately from the MC/DC workflow.
The example below uses OpenMC 0.16.0 with its development files, CMake 3.22 or newer, a C++17 compiler, and `OPENMC_CROSS_SECTIONS` set to your library’s `cross_sections.xml`.

```bash
cd cases/fng-tud-sic/p1/openmc_
python input.py
openmc
```

Run OpenMC before processing the study.
The benchmark processor includes the matching OpenMC results automatically when available.

## Quick run on a platform

To run the same example on a [configured platform](../../README.md#quick-run-on-a-platform), add `N_node` and `walltime` (hours) under `p1` in `task.yaml`.
For example, request one node and 30 minutes with `N_node: 1` and `walltime: 0.5`.

```bash
python launch.py --platform dane
```

To run on GPUs instead, use `python launch.py --platform tuolumne --target gpu`.
The launcher skips completed cases. Move existing case outputs aside before rerunning on a different platform or target.

Process the study as above.
