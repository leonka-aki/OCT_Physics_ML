"""Compare phase-dependent peak separation at a surface and a buried reflector."""

import argparse
from cmath import exp
from math import pi
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter

from oct_physics_ml.physics.coherence import complex_coherence
from oct_physics_ml.physics.psf import amplitude_fwhm
from oct_physics_ml.physics.spectrum import read_spectrum


DEPTH_STEP_UM = 0.05
PADDING_SAMPLES = 120
DEFECT_DEPTH_SAMPLES = range(5, 201, 5)
AMPLITUDE_RATIOS = (0.01, 0.02, 0.05, 0.10, 0.20, 0.30, 0.50)
PHASE_COUNT = 16
MIN_DIP = 0.10
LED_WAVELENGTHS_NM = (445, 565, 595)


def find_separated_defect_peak(amplitude, surface, defect, radius):
    """Return the defect peak index if both peaks and their valley meet the criterion."""

    def local_peak(center):
        candidates = [
            i
            for i in range(center - radius, center + radius + 1)
            if amplitude[i - 1] < amplitude[i] >= amplitude[i + 1]
        ]
        return max(candidates, key=amplitude.__getitem__, default=None)

    first = local_peak(surface)
    second = local_peak(defect)
    if first is None or second is None:
        return None

    smaller_peak = min(amplitude[first], amplitude[second])
    if min(amplitude[first : second + 1]) <= (1.0 - MIN_DIP) * smaller_peak:
        return second
    return None


def compare_spectrum(wavelength_nm, power_density, refractive_index):
    max_defect = max(DEFECT_DEPTH_SAMPLES)
    sample_indices = range(-PADDING_SAMPLES, max_defect + PADDING_SAMPLES + 1)
    depth_um = [sample * DEPTH_STEP_UM for sample in sample_indices]
    # One shared PSF evaluated over all surface and shifted defect offsets.
    offsets_um = [
        sample * DEPTH_STEP_UM
        for sample in range(sample_indices.start - max_defect, sample_indices.stop)
    ]
    psf = complex_coherence(
        offsets_um,
        wavelength_nm=wavelength_nm,
        power_density=power_density,
        refractive_index=refractive_index,
    )
    surface = psf[max_defect:]
    surface_amplitude = [abs(value) for value in surface]
    width_um = amplitude_fwhm(depth_um, surface_amplitude)
    phases = [exp(2j * pi * step / PHASE_COUNT) for step in range(PHASE_COUNT)]
    scores = [[] for _ in AMPLITUDE_RATIOS]
    for gap in DEFECT_DEPTH_SAMPLES:
        defect = psf[max_defect - gap : len(psf) - gap]
        expected_defect = PADDING_SAMPLES + gap
        radius = int(min(0.4 * gap, 0.5 * width_um / DEPTH_STEP_UM))
        side_peak = find_separated_defect_peak(
            surface_amplitude, PADDING_SAMPLES, expected_defect, radius
        )
        min_peak_amplitude = 0.0
        if side_peak is not None:
            min_peak_amplitude = 1.2 * max(
                surface_amplitude[expected_defect - radius : expected_defect + radius + 1]
            )

        for ratio, row in zip(AMPLITUDE_RATIOS, scores):
            resolved = 0
            for phase in phases:
                scale = ratio * phase
                amplitude = [abs(a + scale * b) for a, b in zip(surface, defect)]
                peak = find_separated_defect_peak(
                    amplitude, PADDING_SAMPLES, expected_defect, radius
                )
                if peak is not None and amplitude[peak] > min_peak_amplitude:
                    resolved += 1
            row.append(resolved / PHASE_COUNT)

    example_gap = round(3.0 / DEPTH_STEP_UM)
    example_defect = psf[max_defect - example_gap : len(psf) - example_gap]
    example_curves = [
        [abs(a + 0.20 * phase * b) for a, b in zip(surface, example_defect)]
        for phase in (1, 1j, -1, -1j)
    ]
    return scores, depth_um, surface_amplitude, example_curves, width_um


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--index", type=float, default=1.0)
    parser.add_argument(
        "--output", type=Path, default=Path("data/ssd_peak_separation.png")
    )
    args = parser.parse_args()

    figure, axes = plt.subplots(2, 3, figsize=(13.5, 6.8), layout="constrained")
    gaps_um = [gap * DEPTH_STEP_UM for gap in DEFECT_DEPTH_SAMPLES]
    half_bin = (gaps_um[1] - gaps_um[0]) / 2.0
    colors = ("#0072b2", "#d55e00", "#009e73", "#cc79a7")

    for column, led in enumerate(LED_WAVELENGTHS_NM):
        path = args.data_dir / f"spectrum_{led}.csv"
        try:
            wavelength, density = read_spectrum(path)
            scores, depth, surface, curves, width = compare_spectrum(
                wavelength, density, args.index
            )
        except (OSError, ValueError) as error:
            parser.error(f"{path}: {error}")

        scan, heatmap = axes[:, column]
        scan.axvline(0, color="0.75", linewidth=1)
        scan.axvline(3, color="0.75", linewidth=1)
        scan.plot(depth, surface, "--", color="0.30", linewidth=1.0, label="Nur Oberfläche")
        for curve, phase, color in zip(curves, (0, 90, 180, 270), colors):
            scan.plot(depth, curve, color=color, linewidth=1.1, label=f"{phase}°")
        scan.set(xlim=(-2, 7), ylim=(0, 1.15), title=f"{led} nm   |   FWHM {width:.2f} µm")
        scan.set_xlabel("Tiefe relativ zur Oberfläche [µm]")
        scan.grid(alpha=0.25)

        image = heatmap.imshow(
            scores,
            origin="lower",
            aspect="auto",
            interpolation="nearest",
            cmap="viridis",
            vmin=0,
            vmax=1,
            extent=(
                gaps_um[0] - half_bin,
                gaps_um[-1] + half_bin,
                -0.5,
                len(AMPLITUDE_RATIOS) - 0.5,
            ),
        )
        heatmap.set_yticks(range(len(AMPLITUDE_RATIOS)), [f"{r:.0%}" for r in AMPLITUDE_RATIOS])
        heatmap.set_xlabel("Defekttiefe [µm]")
        print(f"{led} nm: single-reflector amplitude FWHM = {width:.4f} um")

    axes[0, 0].set_ylabel("Normierte OCT-Amplitude")
    axes[0, 0].legend(loc="upper right", fontsize=7, ncol=2)
    axes[1, 0].set_ylabel("Echoamplitude Defekt / Oberfläche")
    figure.colorbar(
        image,
        ax=axes[1, :],
        label="Phasen mit separatem Peak",
        format=PercentFormatter(xmax=1),
    )
    figure.suptitle(
        f"Oberfläche und Defekt im A-Scan  |  n = {args.index:g}\n"
        "Oben: Defekt bei 3 µm, 20 % Echoamplitude. Unten: 16 relative Phasen."
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(args.output, dpi=170)
    plt.close(figure)
    print(f"Plot: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
