# AIT-Align

**面向微小卫星总装的光学测量与对准系统**  
**Portable optical metrology and alignment for small-satellite AIT**

> **Status: v0.1 design-stage ground support equipment.**  
> Software, synthetic validation, CadQuery mechanical design, electrical block
> diagrams, BOM and firmware source are in this repository.

[GitHub repository](https://github.com/SUNHC-SCAU/AIT-Align-02) · [CAD](mechanical/) · [Electronics](electronics/) · [Software](software/) · [Docs](docs/)

![AIT-Align synthetic demo](results/demo.png)

## What problem does it solve?

Satellite **AIT** (Assembly, Integration, Test) needs repeatable geometric
checks: structure interfaces, payload/antenna alignment, solar-array or
deployable references, and fixture/shim decisions. Large laser trackers and
coordinate-measuring machines are accurate but expensive and not always
portable. AIT teams often need a quicker "is this aligned to the nominal CAD
frame?" check on the bench.

AIT-Align v0.1 is a **ground-support optical metrology head**:

- a rigid 300 mm stereo baseline with two 1280×800 global-shutter USB cameras;
- six 60 mm coded targets on a 600×400 mm plate and a printable marker sheet;
- a 2-axis pan/tilt cradle (2× NEMA17 + TMC2209) for coverage;
- Raspberry Pi 5 for image processing; ESP32-S3 for motion, limit switches,
  BNO085 IMU, LED PWM and safety/trigger I/O;
- a CPU Python pipeline for ArUco detection, stereo triangulation, rigid
  6-DoF alignment, checkerboard calibration and a measurement report.

The next milestone is to build the bench rig and compare it against a reference.

## Validation and build status

### Tested (CPU, synthetic data)

| Check | Result |
|---|---|
| Unit tests | 5 pass: geometry, stereo round-trip, synthetic image pipeline, checkerboard calibration, gimbal protocol |
| Monte Carlo, 300 trials, 0.25 px center noise | mean 3D center error **0.92 mm**, p95 **1.37 mm**; alignment translation mean **0.38 mm**, p95 **0.86 mm**; rotation mean **0.21°**, p95 **0.41°** |
| End-to-end synthetic image pipeline, 6 views | **36/36 markers detected**, 6/6 full-detection views; center error mean **1.03 mm**, p95 **1.94 mm**; alignment translation mean **0.52 mm**; rotation mean **0.25°** |
| Synthetic checkerboard calibration, 30 views | RMS reprojection **0.137 px**; fx error **0.25%**, fy error **0.13%** |
| Demo | six markers, 3D center errors < 0.25 mm, alignment translation **0.06 mm**, rotation **0.02°** |

All of the above are **synthetic**. The image pipeline uses a known synthetic
camera to isolate the geometry; calibration is reported separately. When the
real-validation CLI is fed the estimated K from synthetic calibration, the
absolute translation error versus a nominal target at z=1 m is about **3.1 mm**
— a useful reminder that calibration quality, not just the algorithm, matters.

### Pending

- Physical camera, lens, target plate and pan-tilt build and measurements.
- Baseline, camera intrinsics/extrinsics, target marker placement and
  repeatability.
- Reference comparison (laser tracker/CMM/known artefact) and a lab uncertainty
  budget.
- Cleanroom, EMC, thermal, vacuum and airworthiness qualification.
- Customer interviews and a pilot.
- Firmware review and hardware safety review before power-up; the e-stop is a
  hardware function.
- Custom PCB and production harness.

## Repository map

| Path | Content |
|---|---|
| [`software/aitalign/`](software/aitalign/) | Camera model, ArUco target generation/detection, synthetic renderer, stereo reconstruction, alignment, calibration, benchmark, report, gimbal protocol |
| [`software/scripts/`](software/scripts/) | Real-image calibration helper and stereo-pair measurement CLI |
| [`software/tests/`](software/tests/) | CPU unit and synthetic end-to-end tests |
| [`mechanical/cad/`](mechanical/cad/) | CadQuery source, STEP/STL parts, rig assembly, target plate and marker sheet |
| [`mechanical/drawings/`](mechanical/drawings/) | CAD projections, target layout, printable A4 markers |
| [`electronics/schematic/`](electronics/schematic/) | System architecture and power/protection block diagrams |
| [`hardware/`](hardware/) | BOM, assembly and calibration guidance |
| [`firmware/esp32/`](firmware/esp32/) | PlatformIO/Arduino control, homing, IMU and serial protocol source |
| [`data/synthetic/`](data/synthetic/) | Deterministic synthetic stereo views and metadata |
| [`results/`](results/) | Benchmark summary, plots, demo image and measurement JSON |
| [`docs/`](docs/) | Requirements, system design, mechanical/electrical/software notes, validation and roadmap |

![CAD assembly](mechanical/drawings/rig_assembly.png)

![System architecture](electronics/schematic/system_architecture.png)

## Quick start (CPU only)

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt

PYTHONPATH=software python -m aitalign demo --out results
PYTHONPATH=software python -m aitalign benchmark --out results --save-images
PYTHONPATH=software pytest -q
```

Run the real-image helper after a physical calibration:

```bash
# Calibrate the checkerboard images for one camera
PYTHONPATH=software python software/scripts/calibrate_from_images.py \
  --images data/calibration/left --pattern 9 6 --square-m 0.03 \
  --out data/calibration/left_calibration.json

# Measure a stereo pair (synthetic pair shown; replace with real captures)
PYTHONPATH=software python software/scripts/measure_pair.py \
  --left data/synthetic/images/view_00_left.png \
  --right data/synthetic/images/view_00_right.png \
  --calib results/calibration.json --baseline-m 0.30 \
  --out results/measurement.json --html --synthetic
```

CadQuery and Schemdraw are optional design dependencies:

```bash
pip install -r requirements-cad.txt
python mechanical/cad/build_cad.py
python mechanical/cad/draw_target.py
python electronics/schematic/draw_system.py
```

## Team

- **Sun Haochen (孙浩宸)** — perception/algorithms, software, electronics and
  control architecture, firmware, system integration, validation, documentation.
- **Yin Jiawei (尹嘉玮)** — mechanical design, structure, manufacturing,
  actuation/mechanical integration, and mechanical-adjacent engineering.

This is a two-person project. See [`AUTHORS.md`](AUTHORS.md) for the
contribution split.

## Roadmap

1. **Bench build (next)**: print/machine parts, assemble, current-limit the
   TMC2209s, verify the e-stop, measure the actual baseline and camera poses.
2. **Metrology validation**: calibrate both cameras, compare against a
   reference target/laser tracker, write an uncertainty budget, test
   repeatability and thermal drift.
3. **AIT pilot**: one small-satellite AIT lab/structure; a non-flight article;
   define the nominal target frame and acceptance procedure.
4. **v0.2**: triggered global-shutter capture, per-camera calibration, stereo
   extrinsics, better target illumination, carrier PCB, aluminium/carbon
   baseline, and a proper fixture for the target plate.
5. **Customer discovery**: 10–20 interviews across smallsat AIT labs, payload
   integrators and university CubeSat teams before pricing or manufacturing.

## License and data

All rights reserved; evaluation is permitted. See [`LICENSE`](LICENSE).
Third-party libraries retain their own licenses. The project name is
**AIT-Align**; the GitHub repository is **AIT-Align-02**.
