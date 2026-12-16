"""Round-trip Jones propagation and projection of an H-illuminated reflector."""

from cmath import exp
from collections.abc import Sequence
from math import cos, isfinite, pi, radians, sin

from oct_physics_ml.physics.coherence import complex_coherence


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
    if len(scan_depth_um) != len(reflector_depth_um):
        raise ValueError("Provide a reflector depth for each scan position.")
    if any(not isfinite(depth) or depth < 0 for depth in reflector_depth_um):
        raise ValueError("Reflector depths must be finite and nonnegative.")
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
