# Parallel Performance

This suite measures how Numba performance changes with workload and node count on CPU and GPU platforms.
See the [parallel performance guide](https://mcdc.readthedocs.io/en/dev/project/vvp/performance/parallel.html) for platform-specific baselines, cross-platform comparisons, and scaling plots.

## Quick run on a platform

Run the commands from this suite directory on a [configured platform](../../README.md#quick-run-on-a-platform).
Launching here runs only this suite, regardless of the top-level `SUITES` list.

Preview a one- and two-node CPU study on Dane using the baseline and walltimes in [task.yaml](task.yaml).

```bash
python launch.py --platform dane --N_node_max 2 --dry_run
```

Each node count runs five workloads at 1, 2, 4, 8, and 16 times the baseline particles per node.
Remove `--dry_run` to submit the jobs.
For a GPU study, use `python launch.py --platform tuolumne --target gpu --N_node_max 2`.
CPU and GPU runs on the same platform write separate files, such as `output_tuolumne_cpu_n001_m01.h5` and `output_tuolumne_gpu_n001_m01.h5`.

After the jobs finish, run `python process.py` to compare available outputs matching `task.yaml` across platforms and targets.
Find `records.csv` and the scaling plots in `results/kobayashi-detector/`.

## Local preview

Run `python launch.py --dry_run` to preview the five single-node workloads.
Without `--platform`, each task uses one CPU process and retains its configured particle count.
