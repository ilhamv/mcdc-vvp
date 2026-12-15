# SINBAD Validation

Compare MC/DC neutron spectra with measurements from [OKTAVIAN Si-60](oktavian-si-60/README.md) and [FNG/TUD SiC](fng-tud-sic/README.md).
The [SINBAD workflow guide](https://mcdc.readthedocs.io/en/dev/project/vvp/validation/sinbad.html) covers case selection, experimental data, and processing.

## Quick run on a platform

Run the commands from this suite directory on a [configured platform](../../README.md#quick-run-on-a-platform).
Launching here runs only this suite, regardless of the top-level `SUITES` list.

Set `MCDC_LIB` to the directory containing MC/DC’s native nuclear-data library.
Choose the benchmark cases in [task.yaml](task.yaml) and adjust `N_node` and `walltime` (hours) for each case.
Launch the CPU study on Dane.

```bash
python launch.py --platform dane
```

To run on GPUs instead, use `python launch.py --platform tuolumne --target gpu`.
Move existing case outputs aside before switching targets.

After the study finishes, pass the directory containing your licensed SINBAD packages to the processor.
Repeat `--reference` if the packages are in separate directories.

```bash
python process.py --reference /path/to/sinbad
```

Find the comparison plots in `results/<benchmark>/<case>/`.
