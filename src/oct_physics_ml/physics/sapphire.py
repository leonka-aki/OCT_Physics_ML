"""Sellmeier phase and group indices of synthetic sapphire at 20 °C."""

from math import cos, isfinite, radians, sin, sqrt


MIN_WAVELENGTH_NM = 200.0
MAX_WAVELENGTH_NM = 5000.0

# Malitson and Dodge (1972), wavelength and resonance constants in µm.
_ORDINARY = ((1.4313493, 0.0726631), (0.65054713, 0.1193242), (5.3414021, 18.028251))
_EXTRAORDINARY = ((1.5039759, 0.0740288), (0.55069141, 0.1216529), (6.5927379, 20.072248))


def phase_indices(wavelength_nm: float, axis_to_beam_deg: float) -> tuple[float, float]:
    """Return ordinary and effective extraordinary phase indices for a plane wave."""
    if not isfinite(wavelength_nm) or not MIN_WAVELENGTH_NM <= wavelength_nm <= MAX_WAVELENGTH_NM:
        raise ValueError("The sapphire Sellmeier fits cover wavelengths from 200 to 5000 nm.")
    if not isfinite(axis_to_beam_deg) or not 0 <= axis_to_beam_deg <= 90:
        raise ValueError("The angle between the optic axis and wavevector must be in [0, 90] degrees.")

    ordinary = _sellmeier(wavelength_nm / 1000.0, _ORDINARY)
    extraordinary = _sellmeier(wavelength_nm / 1000.0, _EXTRAORDINARY)
    angle = radians(axis_to_beam_deg)
    effective = 1.0 / sqrt((cos(angle) / ordinary) ** 2 + (sin(angle) / extraordinary) ** 2)
    return ordinary, effective


def group_indices(wavelength_nm: float, axis_to_beam_deg: float) -> tuple[float, float]:
    """Return group indices from the local wavelength derivatives of the phase indices."""
    step_nm = 0.01
    center = phase_indices(wavelength_nm, axis_to_beam_deg)
    left_nm = max(MIN_WAVELENGTH_NM, wavelength_nm - step_nm)
    right_nm = min(MAX_WAVELENGTH_NM, wavelength_nm + step_nm)
    low = phase_indices(left_nm, axis_to_beam_deg)
    high = phase_indices(right_nm, axis_to_beam_deg)
    return tuple(
        index - wavelength_nm * (right - left) / (right_nm - left_nm)
        for index, left, right in zip(center, low, high)
    )


def _sellmeier(wavelength_um: float, coefficients) -> float:
    squared = wavelength_um ** 2
    return sqrt(1.0 + sum(b * squared / (squared - c ** 2) for b, c in coefficients))
