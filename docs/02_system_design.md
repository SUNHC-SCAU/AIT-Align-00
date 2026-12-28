# 02 — System design

## Architecture

```
        target plate (6 × 60 mm coded markers, nominal target frame)
                         │
        ┌────────────────┴────────────────┐
        │                                 │
  left camera  (x=-150 mm)          right camera (x=+150 mm)
        │                                 │
        └──────────── USB 3 ──────────────┘
                         │
                  Raspberry Pi 5
              capture / detection / fit / report
                         │ USB serial (JSON lines, 115200)
                         │
                  ESP32-S3 controller
              │        │        │        │
         TMC2209×2   limits   BNO085   LED/trigger
              │
         NEMA17×2 (yaw about y, tilt about x)
```

The 12 V power tree and safety branch are shown in
[`../electronics/schematic/system_architecture.png`](../electronics/schematic/system_architecture.png).

## Coordinate frames

World/rig frame:

- `x`: baseline, left → right;
- `y`: vertical, positive down;
- `z`: optical axis, camera → target;
- target nominal center at `(0, 0, 1.0 m)` in the simulation;
- cameras at `(-0.15, 0, 0)` and `(+0.15, 0, 0)`, identity rotation.

The CAD uses the same `x/y/z` convention. The optical center in the physical
assembly must be measured; the nominal CAD origin is not a calibrated optical
datum.

## Measurement pipeline

1. **Capture** left/right images of the target.
2. **Detect** ArUco markers (`DICT_4X4_50`, six IDs); estimate each center from
   the intersection of the quadrilateral's diagonals.
3. **Calibrate/undistort** (for real cameras) using the checkerboard K/dist;
   the synthetic benchmark uses known K and zero distortion.
4. **Match** marker IDs across the stereo pair.
5. **Triangulate** each matched center with DLT from the two projection
   matrices.
6. **Fit** the rigid transform `measured ≈ R · nominal + t` by Kabsch/SVD.
7. **Report** per-marker residual, translation/rotation relative to the
   nominal target pose, and warnings.

## Why stereo photogrammetry?

- A 300 mm baseline gives enough parallax at ~1 m for sub-millimeter-class
  triangulation in a controlled synthetic setup.
- ArUco targets provide stable IDs and corner geometry at low cost.
- The hardware is portable, unlike a large CMM/laser-tracker installation.
- It can be extended with more views and a metrology-grade reference later.

A documented uncertainty budget and reference comparison are prerequisites for
metrology-grade use.

## Key design decisions

| Decision | Rationale | Cost/limitation |
|---|---|---|
| Two cameras + coded targets | Simple, portable, low-cost; enough for static AIT checks | No dynamic/vibration measurement in v0.1 |
| 300 mm baseline | Good parallax at ~1 m; fits a bench/head | Depth error grows with range; baseline must be stable |
| 60 mm targets | Robust ArUco detection at 1280×800 | Target plate is comparatively large |
| Pan/tilt with NEMA17 | Covers target field/viewpoints | Adds motors/backlash; not needed for a single fixed view |
| Pi 5 + ESP32-S3 split | Pi handles CV; ESP32 handles deterministic I/O | Two processors need a stable serial protocol |
| Hardware e-stop on motor rail | Stops motion while preserving Pi/camera logs | Requires independent electrical review |
| No custom PCB in v0.1 | Faster bench bring-up | Breakouts/perfboard; v0.2 carrier PCB needed |

## Interfaces

- **Camera**: UVC USB 3, two 1280×800 global-shutter OV9281 modules; v0.1
  software capture; v0.2 hardware trigger.
- **Motion**: ESP32 GPIO STEP/DIR/EN to TMC2209; two limit switches; e-stop
  sense.
- **IMU**: BNO085 I²C; orientation is logged, not yet used as a metrology
  datum.
- **Host link**: JSON lines over USB CDC at 115200; commands `home`, `move`,
  `status`, `trigger`, `led`, `estop`, `clear_estop`.
- **Power**: 12 V/8 A, 5 V/5 A buck, 12 V motor branch via e-stop.

## Modes

| Mode | Behaviour |
|---|---|
| HOME | Home both axes to negative limits; fail if timeout/e-stop |
| MOVE | Queue pan/tilt targets with soft limits ±45° / ±30° |
| CAPTURE | Trigger/capture; in v0.1 trigger is spare; static UVC capture |
| MEASURE | Detect, triangulate, fit, report |
| SAFE | E-stop latches motor driver disable; clear only after hardware safe |

## Error budget

Synthetic evidence:

- Monte Carlo at 0.25 px center noise: 0.92 mm mean center error; 0.38 mm
  alignment translation; 0.21° rotation.
- Synthetic image pipeline: 1.03 mm mean center error; 0.52 mm alignment
  translation; 0.25° rotation.
- Calibration: 30 views, 0.137 px RMS; fx/fy errors 0.25%/0.13%.

Important missing terms:

- per-camera principal-point error and stereo extrinsics;
- actual baseline/lens-center measurement;
- marker-to-CAD placement error and target-plate flatness;
- mechanical thermal drift, bearing clearance and motor backlash;
- illumination/glare and camera noise in the real setup;
- vibration/synchronization if the target is not static.

Using the synthetic calibrated K instead of ground-truth K gives an absolute
translation bias of ~3.1 mm at 1 m in the CLI check. A formal uncertainty budget
and reference comparison are required before customer use.

## Safety boundary

- Ground-support prototype only; no personnel inside motion envelope; keep
  fingers clear of the pan/tilt mechanism.
- Hardware e-stop, bench-supply current limit, TMC2209 current setting and
  guards are required.
- No laser, ionizing radiation or high voltage in v0.1.
- The Pi may remain powered after the e-stop for logging; this is intentional.
- Ground bench use only; flight use requires an approved procedure and
  qualified staff.
