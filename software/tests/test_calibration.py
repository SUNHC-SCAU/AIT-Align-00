from aitalign.calibration import synthetic_calibration_benchmark


def test_synthetic_checkerboard_calibration():
    result, _ = synthetic_calibration_benchmark(n_views=10, seed=11)
    assert result["used_views"] >= 8
    assert result["rms_reprojection_px"] < 0.5
    assert result["fx_rel_error_pct"] < 3.0
    assert result["fy_rel_error_pct"] < 3.0
