"""Check the sampled peak position and amplitude FWHM of one reflector."""

from oct_physics_ml.physics.psf import amplitude_fwhm
from oct_physics_ml.simulation.simulate_ascan import simulate_ascan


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
    measured_fwhm_um = amplitude_fwhm(depth_um, amplitude)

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
