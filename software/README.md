# Software — AIT-Align v0.1

CPU-only Python package for calibration, synthetic rendering, ArUco detection,
stereo triangulation, rigid alignment, reporting and the host-side gimbal
protocol.

## Install / run

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=software pytest -q
PYTHONPATH=software python -m aitalign demo --out results
PYTHONPATH=software python -m aitalign benchmark --out results --save-images
```

## Modules

| Module | Role |
|---|---|
| `config.py` | Camera/rig/target configuration; 300 mm baseline, 1280×800 synthetic camera |
| `geometry.py` | Projection, DLT triangulation, Kabsch, rotation error, summaries |
| `targets.py` | ArUco generation/detection; projective diagonal-intersection marker center |
| `render.py` | Synthetic stereo images and deterministic target poses |
| `calibration.py` | Checkerboard texture/render, `cv2.calibrateCamera`, synthetic calibration benchmark |
| `reconstruction.py` | Stereo matching, triangulation, optional distortion undistortion |
| `alignment.py` | Nominal-to-measured rigid fit and residual/translation/rotation errors |
| `report.py` | JSON/HTML measurement report |
| `control.py` | JSON-lines gimbal protocol and deterministic simulator; optional pyserial wrapper |
| `benchmark.py` | 300-trial Monte Carlo + end-to-end synthetic image benchmark |
| `demo.py` | One-pair demo figure/measurement |
| `cli.py` | `demo`, `benchmark`, `calibrate` |

## Current numerical results

See [`../results/benchmark_summary.json`](../results/benchmark_summary.json).
Headline synthetic results:

- Monte Carlo: center mean 0.92 mm, p95 1.37 mm; alignment translation mean
  0.38 mm, p95 0.86 mm; rotation mean 0.21°, p95 0.41°.
- Image pipeline: 36/36 markers, 6/6 full-detection views; center mean 1.03 mm,
  p95 1.94 mm; alignment translation mean 0.52 mm; rotation mean 0.25°.
- Calibration: 30 views, RMS 0.137 px; fx/fy errors 0.25%/0.13%.

These numbers are synthetic. A hardware CLI test that uses the estimated K
instead of ground-truth K gives an absolute translation bias of ~3.1 mm at
1 m. **Calibration quality is a first-order hardware issue.**

## Known limitations

- v0.1 assumes matched cameras/one intrinsics model; a real build should
  calibrate each camera and store separate K/dist and stereo extrinsics.
- Synthetic rendering uses a pinhole model with zero distortion; real images
  require the `calibrate_from_images.py` path and undistortion.
- No learned detector/refinement; no temporal filtering; no bundle adjustment
  across pan-tilt stations yet.
- No real camera stream or hardware capture loop; scripts take image files.
- CPU benchmark is deterministic; no GPU is required.
