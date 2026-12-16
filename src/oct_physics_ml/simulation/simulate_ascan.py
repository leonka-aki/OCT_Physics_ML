"""Simulate the reconstructed OCT amplitude of one ideal reflector."""

from collections.abc import Sequence
from math import isfinite

from oct_physics_ml.physics.coherence import coherence_envelope
from oct_physics_ml.physics.psf import gaussian_axial_psf


def simulate_ascan(
    depth_um: Sequence[float],
    *,
    reflector_depth_um: float,
    axial_fwhm_um: float,
) -> list[float]:
    """Sample a unit-amplitude reflector on an increasing geometric depth axis."""
    _validate_geometry(depth_um, reflector_depth_um)

    return [
        gaussian_axial_psf(depth - reflector_depth_um, axial_fwhm_um)
        for depth in depth_um
    ]


def simulate_spectral_ascan(
    depth_um: Sequence[float],
    *,
    reflector_depth_um: float,
    wavelength_nm: Sequence[float],
    power_density: Sequence[float],
    refractive_index: float = 1.0,
) -> list[float]:
    """Sample a single-reflector A-scan with a spectrum-derived amplitude PSF."""
    _validate_geometry(depth_um, reflector_depth_um)
    return coherence_envelope(
        [depth - reflector_depth_um for depth in depth_um],
        wavelength_nm=wavelength_nm,
        power_density=power_density,
        refractive_index=refractive_index,
    )


def _validate_geometry(depth_um: Sequence[float], reflector_depth_um: float) -> None:
    if not isfinite(reflector_depth_um) or reflector_depth_um < 0:
        raise ValueError("The reflector depth must be finite and nonnegative.")
    if len(depth_um) < 2:
        raise ValueError("The depth axis needs at least two samples.")
    if any(not isfinite(depth) for depth in depth_um):
        raise ValueError("The depth axis must contain finite values.")
    if any(left >= right for left, right in zip(depth_um, depth_um[1:])):
        raise ValueError("The depth axis must be strictly increasing.")

