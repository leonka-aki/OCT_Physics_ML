"""Synthetic spectra expressed as power density per nanometre."""

import csv
from collections.abc import Sequence
from math import exp, isfinite, log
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
