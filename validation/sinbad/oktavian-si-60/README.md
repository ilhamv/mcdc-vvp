# OKTAVIAN Si-60

The [SINBAD suite](../README.md) compares the simulated neutron leakage spectrum with OKTAVIAN Si-60 measurements. The gamma leakage model is still in development.

The [benchmark documentation](https://mcdc.readthedocs.io/en/dev/project/vvp/validation/oktavian_si60.html) contains the experiment, geometry figures, computational assumptions, uncertainties, limitations, and references.

## Inputs and supported outputs

- `neutron_leakage/` calculates the neutron-spectrum observable and is enabled in the suite's task configuration.
- `gamma_leakage/` defines the gamma experiment model, but its input stops explicitly because coupled photon production/transport is required.
  Its plotter displays experimental data only.

The neutron comparison uses published bins from 3.0288 to 13.574 MeV.
Use the supplied tally grid and normalization when processing; see Sphinx for the range justification and model approximations.

## Use and processing

Follow the [suite quick run](../README.md#quick-run-on-a-platform) to launch and process the configured cases.
For direct plotting, run from `neutron_leakage/`:

```bash
python plot.py output_1000000000.h5 /path/to/package/00_Report/10_Inputs
```

The example uses the default particle count in [task.yaml](../task.yaml).
The package input directory must contain `oksi-exp.md`.
In `gamma_leakage/`, `python plot.py /path/to/package/00_Report/10_Inputs` plots the experimental photon spectrum without a simulated comparison.

The neutron plot is saved as `neutron_leakage.png` in the working directory.
