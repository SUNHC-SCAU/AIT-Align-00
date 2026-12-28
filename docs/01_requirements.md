# 01 — Problem, users and v0.1 requirements

## What AIT means here

**AIT = Assembly, Integration, Test.** AIT is the ground phase in which
spacecraft structures, payloads, harnesses and mechanisms are integrated and
checked before environmental testing and launch. AIT engineers need to answer
questions such as:

- Do the payload, antenna, solar-array or deployable reference points match the
  nominal CAD frame?
- What is the relative translation/rotation error and per-point residual?
- Is a shim, adjustment or rework required, and can the decision be recorded in
  a reproducible report?

## Users and buyers (working hypotheses)

Primary users:

- small-satellite AIT/lab technicians and engineers;
- payload integrators;
- university CubeSat teams;
- smallsat manufacturers' ground-test teams.

Potential buyers:

- smallsat AIT labs / manufacturers;
- ground-test service providers;
- universities and research labs;
- later, aerospace suppliers with alignment and metrology requirements.

The v0.1 project is a ground-support metrology tool. Customer discovery is the
next phase; see [`04_business_and_customers.md`](04_business_and_customers.md).

## User jobs

1. **Align a structure/payload**: measure target centers in a lab frame; fit a
   rigid transform to nominal target coordinates; report translation/rotation.
2. **Check repeatability**: repeat the same measurement after remounting or
   adjusting a fixture.
3. **Record evidence**: save images, marker IDs, 3D points, fit residuals,
   calibration information and warnings.
4. **Diagnose calibration/drift**: separate a real alignment error from a
   calibration, target-placement or thermal-drift error.

## v0.1 functional requirements

| ID | Requirement | Status |
|---|---|---|
| R1 | Detect six coded 60 mm targets on a 600×400 mm plate | Implemented in synthetic images |
| R2 | Use a nominal 300 mm stereo baseline | CAD + config; actual baseline unmeasured |
| R3 | Work at a nominal target distance of 0.8–1.2 m | Designed for 1 m; simulation at 1 m |
| R4 | Reconstruct 3D marker centers | Implemented; synthetic tests |
| R5 | Fit a rigid 6-DoF target alignment and residuals | Implemented; synthetic tests |
| R6 | Calibrate intrinsics from checkerboard images | Implemented; synthetic validation |
| R7 | Save JSON and HTML measurement report | Implemented; JSON/HTML examples |
| R8 | Provide manual control of pan/tilt and safety I/O | Firmware source + simulator; no hardware test |
| R9 | Provide a hardware e-stop for the motor rail | Designed; not built/tested |
| R10 | Run on CPU without a GPU | Implemented; CPU benchmarks |

## Target performance (v0.1 design targets)

- 3D marker-center error at ~1 m: **target mean ≤1.5 mm** (synthetic image
  pipeline currently gives mean ~1.03 mm);
- rigid-alignment translation error: **target ≤1 mm** (synthetic image
  pipeline mean ~0.52 mm);
- rigid-alignment rotation error: **target ≤0.5°** (synthetic image pipeline
  mean ~0.25°).

These are design targets. A real acceptance test requires a reference
artefact/tracker and a documented uncertainty budget.

## Non-goals for v0.1

- no flight hardware, no star tracker, no satellite attitude control;
- no rocket or spacecraft design;
- no cleanroom, thermal-vacuum, vibration, EMI/EMC or airworthiness campaign;
- no laser-tracker/CMM-equivalent accuracy target;
- no automatic payload machining or torqueing;
- no custom PCB, injection-moulded housing or mass production;

## Assumptions

- target is static during a measurement;
- markers are visible, well-lit and correctly oriented;
- two cameras are matched and calibrated; v0.1 initially assumes a shared
  camera model, which is a known limitation;
- a trained operator closes the loop and checks the result;
- no high-vibration or safety-critical operation in the first bench test.

## Risks

| Risk | Why it matters | Mitigation |
|---|---|---|
| Calibration/principal-point bias | A few pixels can mean millimeters at 1 m | 30-view checkerboard, per-camera calibration, reference validation |
| 3D-printed thermal drift | Baseline changes with temperature | Aluminium/carbon v0.2, regular calibration, record temperature |
| Target placement | Marker centers are not the CAD interface | Laser-cut/printed target with measurement, scale bar, flatness check |
| Camera synchronization | Static targets tolerate software capture; vibration does not | v0.2 hardware trigger; static targets only in v0.1 |
| Customer access | This is a B2B ground-support market | Advisor + AIT lab interviews before pricing |
| Safety | Pinch points and motor torque | Hardware e-stop, current limit, guards; bench use only |
