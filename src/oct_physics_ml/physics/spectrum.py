"""Synthetic spectra expressed as power density per nanometre."""

import csv
from collections.abc import Sequence
from math import exp, fsum, isfinite, log
from pathlib import Path


def gaussian_power_density(
    wavelength_nm: Sequence[float], *, center_nm: float, fwhm_nm: float
) -> list[float]:
    """Sample a unit-peak Gaussian on a wavelength axis."""
    if not isfinite(center_nm) or center_nm <= 0:
        raise ValueError("The center wavelength must be finite and positive.")
    if not isfinite(fwhm_nm) or fwhm_nm <= 0:
        raise ValueError("The spectral FWHM must be finite and positive.")

    return [
        exp(-4.0 * log(2.0) * ((wavelength - center_nm) / fwhm_nm) ** 2)
        for wavelength in wavelength_nm
    ]


def read_spectrum(path: Path) -> tuple[list[float], list[float]]:
    """Load wavelengths in nm and linear spectral power density from a CSV."""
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


def normalized_spectral_weights(
    wavelength_nm: Sequence[float], power_density: Sequence[float]
) -> list[float]:
    """Return normalized trapezoidal weights for a power density per nm."""
    if len(wavelength_nm) != len(power_density) or len(wavelength_nm) < 2:
        raise ValueError("Provide at least two matching wavelength and density samples.")
    if any(not isfinite(value) or value <= 0 for value in wavelength_nm):
        raise ValueError("Wavelengths must be finite and positive.")
    if any(not isfinite(value) or value < 0 for value in power_density):
        raise ValueError("Power density must be finite and nonnegative.")
    intervals_nm = [right - left for left, right in zip(wavelength_nm, wavelength_nm[1:])]
    if any(interval <= 0 for interval in intervals_nm):
        raise ValueError("Wavelengths must be strictly increasing.")

    # Each wavelength sample contributes to its adjacent trapezoids.
    left_widths = [0.0, *intervals_nm]
    right_widths = [*intervals_nm, 0.0]
    weights = [
        density * (left + right) / 2.0
        for density, left, right in zip(power_density, left_widths, right_widths)
    ]
    total_power = fsum(weights)
    if total_power <= 0:
        raise ValueError("The integrated spectral power must be positive.")

    return [weight / total_power for weight in weights]
