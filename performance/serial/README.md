# Serial Performance

This suite measures Python and Numba performance with one CPU process per job.
See the [serial performance guide](https://mcdc.readthedocs.io/en/dev/project/vvp/performance/serial.html) for scheduled runs and the [performance metrics](https://mcdc.readthedocs.io/en/dev/project/vvp/performance/index.html) for interpreting the plots.

## Quick local example

Run the commands from this suite directory with your [MC/DC environment](../../README.md#quick-local-example) active.
Launching here runs only this suite, regardless of the top-level `SUITES` list.

To compare both modes at 10 and 100 particles per batch, set [task.yaml](task.yaml) to the following.

```yaml
kobayashi-detector:
  python:
    logN_min: 1
    logN_max: 2
    N_task: 2
  numba:
    logN_min: 1
    logN_max: 2
    N_task: 2
```

Launch the local study.

```bash
python launch.py
```

When both modes finish, run `python process.py` and open `results/local/kobayashi-detector/` for `records.csv` and the metric plots.

## Quick run on a platform

On a [configured platform](../../README.md#quick-run-on-a-platform), add `walltime` (hours) to each mode in `task.yaml`, for example `walltime: 0.5`.
Serial performance supports only `--target cpu`, the default.

```bash
python launch.py --platform dane
```

After both jobs finish, run `python process.py` and open `results/dane/kobayashi-detector/`.
