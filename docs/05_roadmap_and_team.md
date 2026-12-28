# 05 — Roadmap, team and next milestones

## Team

- **Sun Haochen (孙浩宸)** — perception and algorithms, software, electronics
  and control architecture, firmware, system integration, validation and
  documentation.
- **Yin Jiawei (尹嘉玮)** — mechanical design, structure, manufacturing,
  actuation/mechanical integration, and mechanical-adjacent engineering.

This v0.1 is a **two-person** project. See [`../AUTHORS.md`](../AUTHORS.md)
for the contribution split.

## Current status

Complete in repository:

- CPU software pipeline and tests;
- synthetic stereo dataset and benchmark;
- CadQuery mechanical design and STEP/STL/part drawings;
- target layout and printable markers;
- power/control block diagrams, BOM and firmware source;
- documentation.

Pending:

- Physical cameras/rig and hardware measurements.
- Real-camera calibration and stereo extrinsics.
- Reference comparison and uncertainty budget.
- Customer interviews and pilot.
- Flight/space and cleanroom qualification.
- Custom PCB, enclosure certification and mass production.

## 30-day plan

1. Purchase/borrow the v0.1 BOM items; print or aluminium-machine the mechanical
   parts.
2. Assemble with a current-limited bench supply; verify limit switches,
   e-stop, homing direction and motor current before attaching cameras.
3. Measure actual baseline, camera lens centers and target distance.
4. Calibrate each camera separately; capture a real target pair; update the
   host configuration for per-camera intrinsics.
5. Book one AIT/space lab visit or call; ask for a non-flight pilot.

## 90-day plan

1. Finish a calibrated bench measurement with repeatability data.
2. Compare against a known-length artefact or reference metrology system.
3. Write a GUM-style uncertainty budget and a simple acceptance procedure.
4. Run 10–20 customer interviews; define a pilot price/service.
5. Build v0.2: triggered capture, per-camera calibration, carrier PCB,
   aluminium/carbon baseline and target fixture.

## 6–12 month options

- one paid pilot with a smallsat AIT lab;
- a second measurement station / multi-view reconstruction;
- a star-tracker/optical-payload feasibility study, only with a space-quality
  advisor.

## Team gaps to fill

- **Aerospace/AIT quality advisor** — process, standards, reference metrology,
  customer introductions;
- **controls/electronics reviewer** — safety, PCB, harness, EMC;
- **customer/BD partner** — AIT labs and space suppliers;
- optional metrology specialist for laser-tracker/CMM comparison.
