"""Simulate the reconstructed OCT amplitude of one ideal reflector."""

from collections.abc import Sequence
from math import isfinite

from oct_physics_ml.physics.psf import gaussian_axial_psf


def simulate_ascan(
    depth_um: Sequence[float],
    *,
    reflector_depth_um: float,
    axial_fwhm_um: float,
) -> list[float]:
    """Sample a unit-amplitude reflector on an increasing geometric depth axis."""
    if not isfinite(reflector_depth_um) or reflector_depth_um < 0:
        raise ValueError("The reflector depth must be finite and nonnegative.")
    if len(depth_um) < 2:
        raise ValueError("The depth axis needs at least two samples.")
    if any(not isfinite(depth) for depth in depth_um):
        raise ValueError("The depth axis must contain finite values.")
    if any(left >= right for left, right in zip(depth_um, depth_um[1:])):
        raise ValueError("The depth axis must be strictly increasing.")

    return [
        gaussian_axial_psf(depth - reflector_depth_um, axial_fwhm_um)
        for depth in depth_um
    ]
