# FNG/TUD SiC Spectra

The [SINBAD suite](../README.md) compares neutron spectra measured at four detector depths in silicon carbide with MC/DC predictions.

The [benchmark documentation](https://mcdc.readthedocs.io/en/dev/project/vvp/validation/fng_tud_sic.html) contains the experiment, geometry figures, computational assumptions, uncertainties, limitations, and references.

## Inputs and supported outputs

`p1/`, `p2/`, `p3/`, and `p4/` are separate detector-depth inputs enabled in the suite's task configuration.
Each supplies `input.py` and `plot.py`.
The neutron comparison uses published bins from 0.999 to 15.22 MeV.
The simultaneously measured photon observable requires coupled photon production and transport.

## Use and processing

Follow the [suite quick run](../README.md#quick-run-on-a-platform) to launch and process the configured cases.
To plot a selected neutron output, run from its `p1/`--`p4/` directory:

```bash
python plot.py output_1000000000.h5 /path/to/package/00_Report/10_Inputs
```

The example uses the default particle count in [task.yaml](../task.yaml).
The package input directory must contain `tudsic-e.md`.
Retain the supplied tally bins and normalization so they match the experimental tables.

Each case plot is saved as `neutron_spectrum.png` in the working directory.
