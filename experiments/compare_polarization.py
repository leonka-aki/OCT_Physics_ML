"""Compare H/V echoes from an ideal reflector beneath a birefringent surface."""

import argparse
from math import isclose, pi, sin
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter

from oct_physics_ml.physics.polarization import project_h_input, round_trip_eigenmode_echoes
from oct_physics_ml.physics.spectrum import read_spectrum


CARRIER_NM = 565.0
ORDINARY_INDEX = 1.769488
EXTRAORDINARY_INDEX = 1.761386
DEFECT_AMPLITUDE = 0.20


def validate_model():
    """Check isotropy, aligned eigenaxes and a quasi-monochromatic reference."""
    depth_um = 7.0
    spectrum = {
        "wavelength_nm": [CARRIER_NM - 0.0001, CARRIER_NM + 0.0001],
        "power_density": [1.0, 1.0],
        "carrier_wavelength_nm": CARRIER_NM,
        "ordinary_index": ORDINARY_INDEX,
    }
    ordinary, extraordinary = round_trip_eigenmode_echoes(
        [depth_um], [depth_um], extraordinary_index=ORDINARY_INDEX, **spectrum
    )
    if abs(project_h_input(ordinary[0], extraordinary[0], 45.0)[1]) > 1e-12:
        raise ValueError("Isotropic control produced a V echo.")

    ordinary, extraordinary = round_trip_eigenmode_echoes(
        [depth_um], [depth_um], extraordinary_index=EXTRAORDINARY_INDEX, **spectrum
    )
    if abs(project_h_input(ordinary[0], extraordinary[0], 0.0)[1]) > 1e-12:
        raise ValueError("Aligned-axis control produced a V echo.")

    h, v = project_h_input(ordinary[0], extraordinary[0], 45.0)
    expected_v = sin(2000.0 * pi * depth_um * (ORDINARY_INDEX - EXTRAORDINARY_INDEX) / CARRIER_NM) ** 2
    if not isclose(abs(v) ** 2, expected_v, abs_tol=1e-9):
        raise ValueError("The V fraction differs from the monochromatic Jones solution.")
    if not isclose(abs(h) ** 2 + abs(v) ** 2, 1.0, abs_tol=1e-9):
        raise ValueError("The monochromatic round trip should conserve power.")


def v_fraction(ordinary, extraordinary, angle_deg):
    h, v = project_h_input(ordinary, extraordinary, angle_deg)
    h_power, v_power = abs(h) ** 2, abs(v) ** 2
    total_power = h_power + v_power
    return v_power / total_power if total_power > 1e-12 else float("nan")


def plot_experiment(model, output):
    depths = [index * 0.2 for index in range(301)]
    angles = list(range(91))
    ordinary, extraordinary = round_trip_eigenmode_echoes(depths, depths, **model)
    fractions = [
        [v_fraction(o, e, angle) for o, e in zip(ordinary, extraordinary)]
        for angle in angles
    ]

    figure = plt.figure(figsize=(11.5, 7.5), layout="constrained")
    grid = figure.add_gridspec(2, 2, height_ratios=(1.15, 1))
    map_axis = figure.add_subplot(grid[0, :])
    image = map_axis.imshow(
        fractions,
        origin="lower",
        aspect="auto",
        interpolation="nearest",
        extent=(-0.1, 60.1, -0.5, 90.5),
        cmap="cividis",
        vmin=0,
        vmax=1,
    )
    map_axis.set(
        xlim=(0, 60),
        ylim=(0, 90),
        yticks=(0, 15, 30, 45, 60, 75, 90),
        xlabel="Reflektortiefe [µm]",
        ylabel="Winkel der Eigenachse zu H [°]",
    )
    figure.colorbar(
        image, ax=map_axis, label="V-Leistungsanteil am Echo",
        format=PercentFormatter(xmax=1)
    )
    examples_um = (3.0, 17.4)
    for column, depth in enumerate(examples_um):
        scan = [i * 0.025 for i in range(-80, round((depth + 3.0) / 0.025) + 1)]
        surface, _ = round_trip_eigenmode_echoes(scan, [0.0] * len(scan), **model)
        ordinary_echo, extraordinary_echo = round_trip_eigenmode_echoes(
            scan, [depth] * len(scan), **model
        )
        defect = [project_h_input(o, e, 45.0) for o, e in zip(ordinary_echo, extraordinary_echo)]
        horizontal = [abs(s + DEFECT_AMPLITUDE * h) for s, (h, _) in zip(surface, defect)]
        vertical = [abs(DEFECT_AMPLITUDE * v) for _, v in defect]

        axis = figure.add_subplot(grid[1, column])
        axis.axvline(0, color="0.75", linewidth=1)
        axis.axvline(depth, color="0.75", linewidth=1)
        axis.plot(scan, horizontal, color="#0072b2", label="H")
        axis.plot(scan, vertical, color="#d55e00", label="V")
        axis.set(
            xlabel="Scanposition relativ zur Oberfläche [µm]",
            ylabel="Normierte OCT-Amplitude",
            ylim=(0, 1.06),
            title=f"Reflektor bei {depth:g} µm · Eigenachse bei 45°",
        )
        axis.grid(alpha=0.25)
        axis.legend()

        index = round(depth / 0.2)
        print(f"V power fraction at {depth:g} um and 45 degrees: {fractions[45][index]:.2%}")

    figure.suptitle(
        "Kreuzsignal eines idealen Reflektors in doppelbrechendem Saphir\n"
        "H-Beleuchtung · 20 % Reflektoramplitude relativ zur Oberfläche"
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output, dpi=170)
    plt.close(figure)
    print(f"Plot: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spectrum-csv", type=Path, default=Path("data/spectrum_565.csv"))
    parser.add_argument("--n-ordinary", type=float, default=ORDINARY_INDEX)
    parser.add_argument("--n-extraordinary", type=float, default=EXTRAORDINARY_INDEX)
    parser.add_argument("--output", type=Path, default=Path("data/polarization_reflector.png"))
    args = parser.parse_args()
    try:
        validate_model()
        print("Isotropic and aligned-axis controls, monochromatic Jones solution: PASS")
        wavelength_nm, power_density = read_spectrum(args.spectrum_csv)
        plot_experiment(
            {
                "wavelength_nm": wavelength_nm,
                "power_density": power_density,
                "ordinary_index": args.n_ordinary,
                "extraordinary_index": args.n_extraordinary,
                "carrier_wavelength_nm": CARRIER_NM,
            },
            args.output,
        )
    except (OSError, ValueError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
