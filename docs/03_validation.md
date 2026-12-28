# 03 — Validation and evidence

All validation below uses CPU and synthetic data.

## Environment

- Python 3.12; NumPy 2.x; SciPy; OpenCV 5.1 (contrib headless); Matplotlib;
  pytest.
- CadQuery 2.8, Schemdraw/Matplotlib for design assets (not needed at runtime).
- CPU-only; no GPU required.

## Software tests

```bash
PYTHONPATH=software pytest -q
```

Result: **5 passed**

- geometry projection/triangulation round-trip;
- Kabsch/SVD rigid transform and rotation error;
- synthetic stereo image → detection → reconstruction;
- synthetic checkerboard calibration;
- simulated gimbal protocol/soft limits/e-stop.

## Monte Carlo benchmark

300 random target poses, 0.25 px Gaussian center noise, known synthetic camera.

| Metric | mean | median | p95 |
|---|---:|---:|---:|
| 3D marker-center error (mm) | 0.917 | 0.919 | 1.367 |
| alignment translation error (mm) | 0.384 | 0.313 | 0.861 |
| alignment rotation error (deg) | 0.210 | 0.192 | 0.405 |

This isolates triangulation + rigid alignment; it does **not** include image
detection, calibration uncertainty or hardware effects.

## End-to-end synthetic image pipeline

6 synthetic stereo views at 1280×800 with random target perturbations, image
noise, blur and ArUco detection.

| Metric | Result |
|---|---|
| markers detected / expected | **36 / 36** |
| views with all 6 markers | **6 / 6** |
| mean 3D center error | **1.028 mm** |
| median / p95 center error | 0.979 / 1.944 mm |
| mean alignment translation | **0.525 mm** |
| mean alignment rotation | **0.248°** |
| p95 rotation | 0.483° |

The demo is one representative fixed-seed stereo pair:

- 6/6 markers detected;
- alignment translation error **0.064 mm**, rotation **0.023°**;
- maximum per-marker center error **0.217 mm**.

## Calibration

30 synthetic checkerboard views (9×6 squares, 30 mm squares, 1280×800):

- all 30 views used;
- RMS reprojection error **0.137 px**;
- fx relative error **0.245%**, fy relative error **0.130%**.

The estimated principal point remains a few pixels away from ground truth.
When that estimated K is used in the hardware-facing measurement CLI, absolute
translation vs a nominal target at z=1 m is biased by ~3.1 mm. That is a
calibration/uncertainty limitation.

## Pending validation

- Physical camera/rig measurements.
- Per-camera extrinsics and stereo calibration on hardware.
- Target-plate flatness and marker-placement measurement.
- Thermal drift, vibration, repeatability and warm-up tests.
- Comparison to a laser tracker, CMM or certified artefact.
- Customer pilot and flight/space qualification.

## Physical validation plan (next)

1. Build the bench rig; measure the actual baseline, lens heights and target
   distance with calipers/metrology; record in `data/calibration/`.
2. Calibrate left and right cameras separately with 20–30 checkerboard views; estimate
   K/dist for each and stereo extrinsics; update the harness to per-camera
   models.
3. Measure a known-length scale bar and the six target centers repeatedly
   (e.g. 20 repetitions); record mean, standard deviation and thermal drift.
4. Compare against a reference (laser tracker/CMM/known artefact) at a few
   poses; write a GUM-style uncertainty budget.
5. Run a non-flight article pilot with an AIT lab; incorporate their checklist
   and acceptance/rejection criteria.
6. Only after these steps: publish customer-facing accuracy figures.

## Reproduce

```bash
PYTHONPATH=software python -m aitalign demo --out results
PYTHONPATH=software python -m aitalign benchmark --out results --save-images
PYTHONPATH=software pytest -q
```

See [`../results/benchmark_summary.json`](../results/benchmark_summary.json)
and [`../results/image_runs.csv`](../results/image_runs.csv).
