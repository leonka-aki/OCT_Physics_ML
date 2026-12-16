"""Compare axial polarization and group delay for ideal sapphire c- and a-cuts."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter

from oct_physics_ml.physics.polarization import dispersive_eigenmode_echoes, project_h_input
from oct_physics_ml.physics.sapphire import (
    MAX_WAVELENGTH_NM,
    MIN_WAVELENGTH_NM,
    group_indices,
    phase_indices,
)
from oct_physics_ml.physics.spectrum import read_spectrum


CARRIER_NM = 565.0
AZIMUTH_DEG = 45.0
EXAMPLE_DEPTH_UM = 100.0
COLORS = {0: "#555555", 45: "#d55e00", 90: "#0072b2"}


def spectrum_for_material(path):
    wavelength, density = read_spectrum(path)
    samples = [
        (w, p) for w, p in zip(wavelength, density)
        if MIN_WAVELENGTH_NM <= w <= MAX_WAVELENGTH_NM
    ]
    if len(samples) < 2:
        raise ValueError("The spectrum needs at least two samples within 200–5000 nm.")
    removed = len(wavelength) - len(samples)
    if removed:
        print(f"Excluded {removed} sample(s) outside the Sellmeier fit range.")
    return zip(*samples)


def estimate_peak(grid, amplitude):
    """Estimate a peak with parabolic interpolation around the raster maximum."""
    peak = max(range(len(amplitude)), key=amplitude.__getitem__)
    if peak == 0 or peak == len(grid) - 1:
        raise ValueError("The echo peak is at the edge of the scan window.")
    left, center, right = amplitude[peak - 1 : peak + 2]
    fraction = 0.5 * (left - right) / (left - 2 * center + right)
    return grid[peak] + fraction * (grid[peak + 1] - grid[peak])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spectrum-csv", type=Path, default=Path("data/spectrum_565.csv"))
    parser.add_argument("--output", type=Path, default=Path("data/sapphire_cut_dispersion.png"))
    args = parser.parse_args()
    try:
        wavelength, density = spectrum_for_material(args.spectrum_csv)
        n_group_c = group_indices(CARRIER_NM, 0)
        n_group_a = group_indices(CARRIER_NM, 90)
        display_index = sum(n_group_a) / 2.0
        depth = [sample * 0.25 for sample in range(241)]
        figure, axes = plt.subplots(2, 2, figsize=(11.5, 7.5), layout="constrained")
        for angle, label in ((0, "c-Cut (0°)"), (45, "Schräger Schnitt (45°)"), (90, "a-Cut (90°)")):
            ordinary, extraordinary = zip(*(phase_indices(w, angle) for w in wavelength))
            model = {
                "wavelength_nm": wavelength,
                "power_density": density,
                "ordinary_index": ordinary,
                "extraordinary_index": extraordinary,
                "display_index": display_index,
                "carrier_wavelength_nm": CARRIER_NM,
            }
            o, e = dispersive_eigenmode_echoes(depth, depth, **model)
            channels = [project_h_input(first, second, AZIMUTH_DEG) for first, second in zip(o, e)]
            fraction = [
                abs(v) ** 2 / (abs(h) ** 2 + abs(v) ** 2)
                if abs(h) ** 2 + abs(v) ** 2 > 1e-12 else float("nan")
                for h, v in channels
            ]
            axes[0, 0].plot(depth, fraction, color=COLORS[angle], label=label)

            if angle == 45:
                continue

            depth_samples = (0, 20, 40, 60, 80, 100)
            group_o, group_e = n_group_c if angle == 0 else n_group_a
            predicted = [d * abs(group_o - group_e) / display_index for d in depth_samples]
            measured = []
            for d in depth_samples:
                grid = [d + sample * 0.02 for sample in range(-100, 101)]
                echo_o, echo_e = dispersive_eigenmode_echoes(grid, [d] * len(grid), **model)
                amplitude_o, amplitude_e = [abs(v) for v in echo_o], [abs(v) for v in echo_e]
                peak_o = estimate_peak(grid, amplitude_o)
                peak_e = estimate_peak(grid, amplitude_e)
                measured.append(abs(peak_o - peak_e))

            axes[0, 1].plot(depth_samples, predicted, color=COLORS[angle], label=label)
            axes[0, 1].scatter(depth_samples, measured, color=COLORS[angle], marker="o", s=18)
            axis = axes[1, 0 if angle == 0 else 1]
            axis.plot(grid, amplitude_o, color="#0072b2", label="Ordentlicher Modus")
            axis.plot(grid, amplitude_e, "--", color="#d55e00", label="Außerordentlicher Modus")
            axis.axvline(EXAMPLE_DEPTH_UM, color="0.7", linewidth=1)
            axis.set(
                title=f"{label} · Reflektor bei {EXAMPLE_DEPTH_UM:g} µm",
                xlabel="Scanposition [µm]", ylabel="Normierte Modenamplitude",
                ylim=(0, 1.06),
            )
            axis.legend(loc="upper left", fontsize=8)
            print(
                f"{label} at {EXAMPLE_DEPTH_UM:g} um: eigenmode peak separation "
                f"{measured[-1]:.4f} um (group-index estimate {predicted[-1]:.4f} um)"
            )

        axes[0, 0].set(
            title="Kreuzsignal bei 45° Azimut",
            xlabel="Reflektortiefe [µm]", ylabel="V-Anteil am Echo",
            ylim=(0, 1.05),
        )
        axes[0, 0].yaxis.set_major_formatter(PercentFormatter(xmax=1))
        axes[0, 1].set(
            title="Modenabstand · Linie: Gruppenindex · Punkte: A-Scan",
            xlabel="Reflektortiefe [µm]", ylabel="Abstand der Modenpeaks [µm]",
            ylim=(0, None),
        )
        for axis in axes[0]:
            axis.legend(loc="upper left", fontsize=8)
        for axis in axes.flat:
            axis.grid(alpha=0.25)
        figure.suptitle("Saphir-Schnitt und Dispersion im idealisierten OCT-Modell")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(args.output, dpi=170)
        plt.close(figure)
        print(f"Plot: {args.output}")
    except (OSError, ValueError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
