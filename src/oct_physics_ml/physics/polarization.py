"""Round-trip Jones propagation and projection of an H-illuminated reflector."""

from cmath import exp
from collections.abc import Sequence
from math import cos, isfinite, pi, radians, sin

from oct_physics_ml.physics.coherence import complex_coherence
from oct_physics_ml.physics.spectrum import normalized_spectral_weights


def round_trip_eigenmode_echoes(
    scan_depth_um: Sequence[float],
    reflector_depth_um: Sequence[float],
    *,
    wavelength_nm: Sequence[float],
    power_density: Sequence[float],
    ordinary_index: float,
    extraordinary_index: float,
    carrier_wavelength_nm: float,
) -> tuple[list[complex], list[complex]]:
    """Evaluate the two eigenmode echoes at paired scan and reflector depths.

    The scan coordinate uses the mean index to convert reference delay to
    geometric depth. The layer is reciprocal and lossless, with constant
    ordinary and extraordinary indices and an identical reflector in both modes.
    """
    _validate_depth_pairs(scan_depth_um, reflector_depth_um)
    if any(not isfinite(index) or index <= 0 for index in (ordinary_index, extraordinary_index)):
        raise ValueError("Both mode indices must be finite and positive.")
    if not isfinite(carrier_wavelength_nm) or carrier_wavelength_nm <= 0:
        raise ValueError("The carrier wavelength must be finite and positive.")

    display_index = (ordinary_index + extraordinary_index) / 2.0
    carrier_round_trip = 4000.0 * pi / carrier_wavelength_nm

    def mode_echo(index: float) -> list[complex]:
        offsets_um = [
            scan - (index / display_index) * depth
            for scan, depth in zip(scan_depth_um, reflector_depth_um)
        ]
        envelope = complex_coherence(
            offsets_um,
            wavelength_nm=wavelength_nm,
            power_density=power_density,
            refractive_index=display_index,
            carrier_wavelength_nm=carrier_wavelength_nm,
        )
        return [
            field * exp(-1j * carrier_round_trip * index * depth)
            for field, depth in zip(envelope, reflector_depth_um)
        ]

    return mode_echo(ordinary_index), mode_echo(extraordinary_index)


def project_h_input(
    ordinary: complex, extraordinary: complex, axis_deg: float
) -> tuple[complex, complex]:
    """Project a returning field onto H and V for unit H-polarized illumination.

    The angle is measured from H to the extraordinary eigenaxis.
    """
    theta = radians(axis_deg)
    c, s = cos(theta), sin(theta)
    horizontal = c * c * extraordinary + s * s * ordinary
    vertical = c * s * (extraordinary - ordinary)
    return horizontal, vertical


def dispersive_eigenmode_echoes(
    scan_depth_um: Sequence[float],
    reflector_depth_um: Sequence[float],
    *,
    wavelength_nm: Sequence[float],
    power_density: Sequence[float],
    ordinary_index: Sequence[float],
    extraordinary_index: Sequence[float],
    display_index: float,
    carrier_wavelength_nm: float,
) -> tuple[list[complex], list[complex]]:
    """Integrate both round-trip fields with a common demodulated reference."""
    _validate_depth_pairs(scan_depth_um, reflector_depth_um)
    weights = normalized_spectral_weights(wavelength_nm, power_density)
    if not isfinite(display_index) or display_index <= 0:
        raise ValueError("The display index must be finite and positive.")
    if not isfinite(carrier_wavelength_nm) or carrier_wavelength_nm <= 0:
        raise ValueError("The carrier wavelength must be finite and positive.")

    round_trip_k = [4000.0 * pi / wavelength for wavelength in wavelength_nm]
    carrier = 4000.0 * pi / carrier_wavelength_nm
    reference_phase = [display_index * (k - carrier) for k in round_trip_k]

    def mode_echo(index: Sequence[float]) -> list[complex]:
        if len(index) != len(wavelength_nm) or any(
            not isfinite(value) or value <= 0 for value in index
        ):
            raise ValueError("Provide one finite positive mode index per wavelength.")
        spectrum = [
            (weight, phase, k * n)
            for weight, phase, k, n in zip(weights, reference_phase, round_trip_k, index)
            if weight > 0
        ]
        return [
            sum(weight * exp(1j * (reference * scan - sample * depth))
                for weight, reference, sample in spectrum)
            for scan, depth in zip(scan_depth_um, reflector_depth_um)
        ]

    return mode_echo(ordinary_index), mode_echo(extraordinary_index)


def _validate_depth_pairs(
    scan_depth_um: Sequence[float], reflector_depth_um: Sequence[float]
) -> None:
    if len(scan_depth_um) != len(reflector_depth_um):
        raise ValueError("Provide a reflector depth for each scan position.")
    if any(not isfinite(depth) or depth < 0 for depth in reflector_depth_um):
        raise ValueError("Reflector depths must be finite and nonnegative.")
    if any(not isfinite(scan) for scan in scan_depth_um):
        raise ValueError("Scan depths must be finite.")
