"""Axial point-spread functions for reconstructed OCT amplitude."""

from math import exp, isfinite, log


def gaussian_axial_psf(offset_um: float, fwhm_um: float) -> float:
    """Return the unit-peak amplitude at an offset on the geometric depth axis."""
    if not isfinite(fwhm_um) or fwhm_um <= 0:
        raise ValueError("The axial amplitude FWHM must be finite and positive.")
    if not isfinite(offset_um):
        raise ValueError("The axial offset must be finite.")

    scaled_offset = offset_um / fwhm_um
    return exp(-4.0 * log(2.0) * scaled_offset * scaled_offset)
