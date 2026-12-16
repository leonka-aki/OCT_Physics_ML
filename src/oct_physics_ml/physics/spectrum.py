"""Synthetic spectra expressed as power density per nanometre."""

from collections.abc import Sequence
from math import exp, isfinite, log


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
