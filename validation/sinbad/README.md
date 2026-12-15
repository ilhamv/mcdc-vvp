# SINBAD Validation

This suite compares MC/DC predictions with experimental measurements from the SINBAD radiation shielding benchmarks.
The [SINBAD documentation](https://mcdc.readthedocs.io/en/dev/project/vvp/validation/sinbad.html) lists the included benchmarks, describes the experimental data, and explains the modeling and benchmarking decisions.
It also discusses recent findings, including discrepancies between MC/DC predictions and measurements.

## Quick local example

Run the commands from this suite directory with your [MC/DC environment](../../README.md#quick-local-example) active.
Set `MCDC_LIB` to the directory containing MC/DC’s native nuclear-data library.

For a small workflow test, set [task.yaml](task.yaml) to run only the FNG/TUD SiC P1 case with 100,000 particles per batch.

```yaml
fng-tud-sic:
  p1:
    N_particle: 100_000
```

Launch the study locally with one CPU process.

```bash
python launch.py
```

After the study finishes, pass the directory containing your licensed SINBAD packages to the processor.

```bash
python process.py --reference /path/to/sinbad
```

Find the comparison plot in `results/fng-tud-sic/p1/neutron_spectrum.png`.

## Quick run on a platform

To run the same example on a [configured platform](../../README.md#quick-run-on-a-platform), add `N_node` and `walltime` (hours) under `p1` in `task.yaml`.
For example, request one node and 30 minutes with `N_node: 1` and `walltime: 0.5`.

```bash
python launch.py --platform dane
```

To run on GPUs instead, use `python launch.py --platform tuolumne --target gpu`.
The launcher skips completed cases. Move existing case outputs aside before rerunning on a different platform or target.

Process the study as above. Repeat `--reference` if the packages are in separate directories.
