"""Check the sampled peak position and amplitude FWHM of one reflector."""

from oct_physics_ml.simulation.simulate_ascan import simulate_ascan


def half_max_crossing(
    depth_um: list[float],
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


def main() -> int:
    depth_step_um = 0.1
    reflector_depth_um = 50.03  # Between grid points to exercise sampling error.
    expected_fwhm_um = 4.0
    depth_um = [index * depth_step_um for index in range(1001)]

    amplitude = simulate_ascan(
        depth_um,
        reflector_depth_um=reflector_depth_um,
        axial_fwhm_um=expected_fwhm_um,
    )
    peak_index = max(range(len(amplitude)), key=amplitude.__getitem__)
    measured_peak_um = depth_um[peak_index]
    left_um = half_max_crossing(depth_um, amplitude, peak_index, direction=-1)
    right_um = half_max_crossing(depth_um, amplitude, peak_index, direction=1)
    measured_fwhm_um = right_um - left_um

    peak_error_um = abs(measured_peak_um - reflector_depth_um)
    fwhm_error_um = abs(measured_fwhm_um - expected_fwhm_um)
    peak_tolerance_um = depth_step_um / 2.0
    fwhm_tolerance_um = expected_fwhm_um * 0.01
    passed = peak_error_um <= peak_tolerance_um and fwhm_error_um <= fwhm_tolerance_um

    print(f"Peak depth:    {measured_peak_um:.4f} um (expected {reflector_depth_um:.4f} um)")
    print(f"Amplitude FWHM: {measured_fwhm_um:.4f} um (expected {expected_fwhm_um:.4f} um)")
    print(f"Peak error:     {peak_error_um:.4f} um (tolerance {peak_tolerance_um:.4f} um)")
    print(f"FWHM error:     {fwhm_error_um:.4f} um (tolerance {fwhm_tolerance_um:.4f} um)")
    print("PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
