# Performance

Compare transport methods and codes across workloads and node counts.

## Case layout

Each case under `cases/` contains a shared MC/DC model in `model.py` and one `<method>/input.py` per implementation.
The `basic/` method defines the transport techniques that comparison codes should match.

## Quick run

1. In [task.yaml](task.yaml), set one `N_particle_base` per case and list the platforms for each method under `methods`. All runs share the same starting number of particles per batch per node.
2. From this directory, run `python launch.py --platform <platform> --N_node_max 2` for a one- and two-node study on a [configured platform](../README.md#quick-run-on-a-platform).
3. After the jobs finish, run `python process.py`. Find CSV files and plots under `results/<comparison>/`. The scaling summary compares measured points at matching workloads per node.

For a local CPU test, use a small baseline, list only `local` for the desired methods, and run `python launch.py`.

Each method stores its HDF5 outputs in `outputs/<platform>/`. Job workspaces and compilation caches stay under `workspaces/<platform>/` in this suite.
