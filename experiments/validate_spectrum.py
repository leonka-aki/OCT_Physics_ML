"""Validate the spectral A-scan and report FWHM for a synthetic or CSV spectrum."""

import argparse
import csv
from math import ceil, exp, isfinite, log, pi, sqrt
from pathlib import Path

from oct_physics_ml.physics.psf import amplitude_fwhm
from oct_physics_ml.physics.spectrum import gaussian_power_density
from oct_physics_ml.simulation.simulate_ascan import simulate_spectral_ascan


def validate_analytic_reference() -> bool:
    # Gaussian in vacuum angular wavenumber, converted to density per nm.
    center_k = 2000.0 * pi / 565.0
    sigma_k = 0.6
    index = 1.5
    k = [center_k + sample * sigma_k / 100 for sample in range(600, -601, -1)]
    wavelength_nm = [2000.0 * pi / value for value in k]
    density = [
        exp(-0.5 * ((value - center_k) / sigma_k) ** 2) * value / wavelength
        for value, wavelength in zip(k, wavelength_nm)
    ]
    depth_um = [sample * 0.02 for sample in range(401)]
    amplitude = simulate_spectral_ascan(
        depth_um,
        reflector_depth_um=4.0,
        wavelength_nm=wavelength_nm,
        power_density=density,
        refractive_index=index,
    )
    errors = [
        abs(value - exp(-2.0 * (index * sigma_k * (depth - 4.0)) ** 2))
        for depth, value in zip(depth_um, amplitude)
    ]
    measured_um = amplitude_fwhm(depth_um, amplitude)
    expected_um = sqrt(2.0 * log(2.0)) / (index * sigma_k)
    passed = max(errors) < 1e-5 and abs(measured_um - expected_um) < 0.001
    print(f"Analytic Gaussian: {measured_um:.4f} um (expected {expected_um:.4f} um)")
    print(f"Maximum envelope error: {max(errors):.2e}")
    print("PASS" if passed else "FAIL")
    return passed


def read_spectrum(path: Path) -> tuple[list[float], list[float]]:
    with path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if not {"wavelength_nm", "power_density"}.issubset(reader.fieldnames or ()):
            raise ValueError("CSV requires wavelength_nm and power_density column headers.")
        wavelength_nm = []
        density = []
        for row in reader:
            try:
                wavelength_nm.append(float(row["wavelength_nm"]))
                density.append(float(row["power_density"]))
            except (TypeError, ValueError) as error:
                raise ValueError(f"Invalid spectrum data on CSV line {reader.line_num}.") from error
    return wavelength_nm, density


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spectrum-csv", type=Path, help="CSV with wavelength_nm,power_density")
    parser.add_argument("--index", type=float, default=1.0, help="Constant refractive index")
    parser.add_argument("--half-span-um", type=float, default=10.0, help="Depth span on either side of the reflector")
    args = parser.parse_args()
    if not isfinite(args.half_span_um) or args.half_span_um <= 0:
        parser.error("--half-span-um must be finite and positive.")

    if not validate_analytic_reference():
        return 1

    try:
        if args.spectrum_csv is None:
            wavelength_nm = list(range(300, 831))
            density = gaussian_power_density(wavelength_nm, center_nm=565.0, fwhm_nm=105.0)
            label = "Synthetic wavelength Gaussian (565 nm, 105 nm FWHM)"
        else:
            wavelength_nm, density = read_spectrum(args.spectrum_csv)
            label = f"Spectrum from {args.spectrum_csv}"

        step_um = 0.02
        half_samples = ceil(args.half_span_um / step_um)
        depth_um = [sample * step_um for sample in range(2 * half_samples + 1)]
        amplitude = simulate_spectral_ascan(
            depth_um,
            reflector_depth_um=half_samples * step_um,
            wavelength_nm=wavelength_nm,
            power_density=density,
            refractive_index=args.index,
        )
        width_um = amplitude_fwhm(depth_um, amplitude)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(f"{label}: amplitude FWHM = {width_um:.4f} um (n = {args.index:g})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
