"""Compute the normalized OCT amplitude envelope from a sampled spectrum."""

from cmath import exp
from collections.abc import Sequence
from math import fsum, isfinite, pi


def coherence_envelope(
    offset_um: Sequence[float],
    *,
    wavelength_nm: Sequence[float],
    power_density: Sequence[float],
    refractive_index: float = 1.0,
) -> list[float]:
    """Return the magnitude of the normalized complex coherence function."""
    return [
        abs(value)
        for value in complex_coherence(
            offset_um,
            wavelength_nm=wavelength_nm,
            power_density=power_density,
            refractive_index=refractive_index,
        )
    ]


def complex_coherence(
    offset_um: Sequence[float],
    *,
    wavelength_nm: Sequence[float],
    power_density: Sequence[float],
    refractive_index: float = 1.0,
    carrier_wavelength_nm: float | None = None,
) -> list[complex]:
    """Integrate power density per nm on an increasing wavelength axis.

    Offsets are geometric single-pass distances relative to the reflector.
    The medium is modeled with a constant refractive index. The returned signal
    uses a common carrier reference, so reflector phases refer to their peaks.
    """
    if len(wavelength_nm) != len(power_density) or len(wavelength_nm) < 2:
        raise ValueError("Provide at least two matching wavelength and density samples.")
    if any(not isfinite(value) or value <= 0 for value in wavelength_nm):
        raise ValueError("Wavelengths must be finite and positive.")
    if any(not isfinite(value) or value < 0 for value in power_density):
        raise ValueError("Power density must be finite and nonnegative.")
    if not isfinite(refractive_index) or refractive_index <= 0:
        raise ValueError("The refractive index must be finite and positive.")
    if any(not isfinite(offset) for offset in offset_um):
        raise ValueError("Depth offsets must be finite.")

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

    # Subtracting a common carrier wavenumber only changes the complex phase.
    wavenumber_rad_per_um = [2000.0 * pi / wavelength for wavelength in wavelength_nm]
    if carrier_wavelength_nm is None:
        carrier_wavelength_nm = wavelength_nm[len(wavelength_nm) // 2]
    if not isfinite(carrier_wavelength_nm) or carrier_wavelength_nm <= 0:
        raise ValueError("The carrier wavelength must be finite and positive.")
    carrier = 2000.0 * pi / carrier_wavelength_nm
    phase_per_um = [
        2.0 * refractive_index * (wavenumber - carrier)
        for wavenumber in wavenumber_rad_per_um
    ]
    spectrum = list(zip(phase_per_um, (weight / total_power for weight in weights)))
    return [
        sum(weight * exp(1j * phase * offset) for phase, weight in spectrum)
        for offset in offset_um
    ]
