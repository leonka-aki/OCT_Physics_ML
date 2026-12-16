"""Axial point-spread functions for reconstructed OCT amplitude."""

from collections.abc import Sequence
from math import exp, isfinite, log


def gaussian_axial_psf(offset_um: float, fwhm_um: float) -> float:
    """Return the unit-peak amplitude at an offset on the geometric depth axis."""
    if not isfinite(fwhm_um) or fwhm_um <= 0:
        raise ValueError("The axial amplitude FWHM must be finite and positive.")
    if not isfinite(offset_um):
        raise ValueError("The axial offset must be finite.")

    scaled_offset = offset_um / fwhm_um
    return exp(-4.0 * log(2.0) * scaled_offset * scaled_offset)


def amplitude_fwhm(depth_um: Sequence[float], amplitude: Sequence[float]) -> float:
    """Measure the width around the largest peak on an increasing depth axis."""
    if len(depth_um) != len(amplitude) or len(depth_um) < 3:
        raise ValueError("FWHM requires matching depth and amplitude arrays with at least three samples.")
    peak_index = max(range(len(amplitude)), key=amplitude.__getitem__)
    if amplitude[peak_index] <= 0:
        raise ValueError("FWHM requires a positive peak amplitude.")

    left_um = _half_max_crossing(depth_um, amplitude, peak_index, direction=-1)
    right_um = _half_max_crossing(depth_um, amplitude, peak_index, direction=1)
    return right_um - left_um


def _half_max_crossing(
    depth_um: Sequence[float],
    amplitude: list[float],
    peak_index: int,
    direction: int,
) -> float:
    """Interpolate the half-maximum crossing on one side of the sampled peak."""
    half_max = amplitude[peak_index] / 2.0
    inner_index = peak_index
    outer_index = inner_index + direction
    while 0 <= outer_index < len(amplitude):
        if amplitude[outer_index] <= half_max:
            fraction = (half_max - amplitude[inner_index]) / (
                amplitude[outer_index] - amplitude[inner_index]
            )
            return depth_um[inner_index] + fraction * (
                depth_um[outer_index] - depth_um[inner_index]
            )
        inner_index = outer_index
        outer_index += direction

    raise ValueError("The depth axis does not cover both half-maximum crossings.")
