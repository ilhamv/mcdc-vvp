"""Compare FNG/TUD SiC neutron spectra at P1–P4."""

import sys
from pathlib import Path

import h5py
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
import numpy as np
from scipy.stats import t

# ======================================================================================
# Inputs
# ======================================================================================

benchmark = Path(__file__).resolve().parent
sys.path.insert(0, str(benchmark.parents[1]))
from util import benchmark_outputs

outputs, comparison_dir = benchmark_outputs(benchmark)
depths = (12.70, 27.94, 43.18, 58.42)

with np.load(benchmark / "reference.npz") as data:
    energy_edges = data["edges_mev"]
    fluence = data["fluence"]
    sdev = data["sdev"]

detector_volume = np.pi * 1.91**2 * 3.82
normalization = detector_volume * np.diff(energy_edges)

# ======================================================================================
# Process each detector position
# ======================================================================================

for output_file in outputs:
    position_dir = output_file.absolute().parent.parent
    case = position_dir.name
    index = int(case[1:]) - 1
    print(f"Processing {case.upper()}: {output_file}")
    exp = fluence[index]
    exp_sdev = sdev[index]
    statepoint = position_dir / "openmc_" / "statepoint.30.h5"
    results = {}

    with h5py.File(output_file, "r") as output:
        tally = output["tallies/neutron_detector_flux_energy"]
        edges = tally["grid/energy"][:] * 1.0e-6
        mean = tally["flux/mean"][:].squeeze()
        se = tally["flux/sdev"][:].squeeze()
        batches = int(output["settings/N_batch"][()])
        results["MC/DC"] = (edges, mean, se, batches, "tab:blue", "-")

    # OpenMC stores the sum and sum of squares of the batch tallies.
    if statepoint.is_file():
        with h5py.File(statepoint, "r") as output:
            tally = output["tallies/tally 1"]
            energy_filter = tally["filters"][1]
            edges = output[f"tallies/filters/filter {energy_filter}/bins"][:] * 1.0e-6
            batches = int(tally["n_realizations"][()])
            total, total_sq = tally["results"][:, 0, :].T
            mean = total / batches
            se = np.sqrt(np.maximum(total_sq / batches - mean**2, 0.0) / (batches - 1))
            results["OpenMC"] = (edges, mean, se, batches, "tab:green", ":")

    # Neutron spectrum and calculation-to-experiment ratios

    fig, (ax_spectrum, ax_ratio) = plt.subplots(
        2,
        1,
        figsize=(6, 5.5),
        sharex=True,
        gridspec_kw={"height_ratios": [2.2, 1.0]},
    )

    ax_spectrum.stairs(
        exp,
        energy_edges,
        baseline=None,
        color="tab:red",
        linewidth=1.25,
        label="Experiment (1σ)",
    )
    ax_spectrum.stairs(
        exp + exp_sdev,
        energy_edges,
        baseline=np.maximum(exp - exp_sdev, 0.0),
        fill=True,
        color="tab:red",
        alpha=0.17,
        linewidth=0.0,
    )
    exp_relative_sdev = exp_sdev / exp
    ax_ratio.stairs(
        1.0 + exp_relative_sdev,
        energy_edges,
        baseline=np.maximum(1.0 - exp_relative_sdev, 0.0),
        fill=True,
        color="tab:red",
        alpha=0.17,
        linewidth=0.0,
    )

    ratio_exponent = 1
    summaries = []
    for code, (edges, mean, se, batches, color, style) in results.items():
        if not np.allclose(edges, energy_edges):
            raise ValueError(f"{code}: tally grid does not match the experiment")

        calculated = mean / normalization
        half_width = t.ppf(0.975, batches - 1) * se / normalization
        ratio = calculated / exp
        positive = np.isfinite(ratio) & (ratio > 0.0)
        geometric_mean = np.exp(np.mean(np.log(ratio[positive])))
        rms_relative_se = np.sqrt(np.mean((se[positive] / mean[positive]) ** 2))
        max_log_ratio = np.max(np.abs(np.log2(ratio[positive])))
        ratio_exponent = max(ratio_exponent, int(np.ceil(max_log_ratio)))

        summaries.append(f"{code} {geometric_mean:.3f} ({rms_relative_se:.2%})")
        for ax, values, error in (
            (ax_spectrum, calculated, half_width),
            (ax_ratio, ratio, half_width / exp),
        ):
            ax.stairs(
                values,
                energy_edges,
                baseline=None,
                color=color,
                linestyle=style,
                linewidth=1.25,
                label=f"{code} (95% CI)",
            )
            ax.stairs(
                values + error,
                energy_edges,
                baseline=np.maximum(values - error, 0.0),
                fill=True,
                color=color,
                alpha=0.17,
                linewidth=0.0,
            )

    ax_spectrum.set_ylabel("[MeV$^{-1}$ cm$^{-2}$ source neutron$^{-1}$]")
    ax_spectrum.set_title(f"FNG/TUD SiC — {case.upper()} — {depths[index]:.2f} cm")
    ax_spectrum.legend(loc="upper left", fontsize="x-small")

    ax_ratio.set_title(
        "Geometric mean C/E (RMS rel. SE)    " + "    ".join(summaries), fontsize=8
    )
    ax_ratio.axhline(1.0, color="black", linewidth=0.85)
    ax_ratio.set_yscale("log", base=2)
    ax_ratio.set_ylabel("C/E")
    ax_ratio.set_xlabel("Neutron energy [MeV]")
    ax_ratio.set_ylim(2.0**-ratio_exponent, 2.0**ratio_exponent)
    ax_ratio.set_yticks(2.0 ** np.arange(-ratio_exponent, ratio_exponent + 1))
    ax_ratio.yaxis.set_major_formatter(FormatStrFormatter("%g"))
    ax_ratio.set_xlim(energy_edges[0], energy_edges[-1])

    fig.tight_layout()
    figure = output_file.parent / "neutron_spectrum.png"
    if comparison_dir:
        figure = comparison_dir / f"{benchmark.name}_{case}_neutron_spectrum.png"
    fig.savefig(figure, dpi=300)
    plt.close(fig)
