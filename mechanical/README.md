# Mechanical design — AIT-Align v0.1

![CAD assembly](drawings/rig_assembly.png)

Design-stage concept for a portable stereo metrology head. All dimensions are
millimetres.

## Coordinate convention

- `x`: stereo baseline, left → right.
- `y`: vertical, positive down (matches the camera-image convention).
- `z`: optical axis, camera → target.
- The two camera centers are nominally at `x = -150 mm` and `x = +150 mm`
  (300 mm baseline), `y = 0`, `z = 0`.
- Yaw rotates around the vertical `y` axis; tilt rotates around the `x` axis.

## Main parts

| Part | Nominal size | Material / process | Purpose |
|---|---|---|---|
| `base_plate` | 160 × 160 × 8 | 6061 aluminium (or 3D-print prototype) | Base, 608 bearing seat, tripod adapter |
| `yaw_plate` | 120 × 120 × 8 | aluminium or PETG | Rotating platform above base |
| `u_yoke` | 120 × 120 × 8 base; arms 80 × 100 × 10 | PETG prototype / machined aluminium | Tilt cradle; 2× 608 bearing bores |
| `camera_bar` | 360 × 40 × 12; hub 80 × 50 × 30 | PETG prototype / aluminium | 300 mm camera baseline and tilt hub |
| `camera_plate` ×2 | 44 × 44 × 4; 16 mm lens bore | PETG prototype / aluminium | Camera board mount at x=±150 |
| `imu_plate` | 30 × 20 × 3 | PETG | BNO085 mounting above camera bar |
| `shaft` ×2 | 8 mm diameter | ground steel | Yaw (y) and tilt (x) axes |
| `nema17` ×2 | 42.3 mm face, 40 mm body | reference envelope | Pan and tilt drives |
| `target_plate` | 600 × 400 × 6 | acrylic / printed panel | Six 60 mm coded targets and scale reference |
| `scale_bar` | 300 × 14 × 4 | acrylic / printed | Optional scale check |
| `electronics_tray` | 160 × 110 × 35 | PETG (concept) | Bench electronics tray, not a sealed enclosure |

The CAD source is [`cad/build_cad.py`](cad/build_cad.py); STEP/STL/SVG outputs are
under [`cad/parts/`](cad/parts/) and the rig assembly is
[`cad/rig_assembly.step`](cad/rig_assembly.step). The target plate is exported
separately and is not placed at the far end of the rig in the rig assembly.

## Target plate

- 600 × 400 mm plate; 6 × 60 mm ArUco markers, `DICT_4X4_50`.
- Nominal marker centers: `(±220, ±120)` mm and `(0, ±120)` mm.
- Camera-facing surface is drawn with shallow 62 mm locator pockets.
- The printable A4 marker sheet is [`drawings/markers_A4.pdf`](drawings/markers_A4.pdf);
  print at 100% and verify a marker edge is 60 mm before use.
- The marker layout is [`drawings/target_layout.png`](drawings/target_layout.png).

The target plate is larger than a typical desktop 3D printer. Laser-cut acrylic
or a printed panel is preferred for v0.1; if 3D printed, segment and join with a
flatness check.

## Assembly sequence (when fabricated)

1. **Print/machine and inspect.** PETG prototype: 0.2 mm layers, ≥4 walls, ≥35%
   infill. Check bearing bores; ream/drill only as needed.
2. **Bearings and shafts.** Press the 608 bearings into the base and yoke.
   Check the 8 mm shafts run freely; measure actual baseline with calipers.
3. **Tilt cradle.** Install the camera bar between the yoke arms; check roll
   and tilt clearance. Motor and camera cables must not bind.
4. **Camera plates.** Mount camera boards; verify the lens aperture and board
   hole pattern against the actual camera module before final fastening.
5. **Motors.** Mount NEMA17 drives; verify direction and current limit on a
   bench supply before connecting the 12 V motor rail.
6. **Target.** Print the marker sheet at 100%; verify 60 mm; attach markers to
   the plate; check marker centers and plate flatness.
7. **Baseline record.** Save measured baseline, camera lens heights and target
   distances in `data/calibration/`; do not rely on the nominal 300 mm only.

## Known limitations and risks

- 3D-printed PETG is a prototype choice; thermal/humidity drift will limit
  repeatability. v0.2 should use aluminium/carbon-fibre baseline and a
  temperature-stable target plate.
- Direct-drive NEMA17 axes may have backlash and cogging; v0.1 uses low speed
  and static views. A belt reduction/encoder is a v0.2 option.
- The camera board hole pattern, lens FOV and optical center must be verified
  against the purchased module; the CAD plate is a concept.
- No cable management, hard stops, IP sealing, drop test, EMC or thermal test yet.
- The red e-stop is a hardware safety function; the firmware readback is only
  supplementary.
- Mass/centre-of-gravity have not been measured; use a tripod rated above the
  assembled head and target.

## Files

- [`cad/build_cad.py`](cad/build_cad.py) — parametric CadQuery model;
- [`cad/rig_assembly.step`](cad/rig_assembly.step) — assembly STEP;
- [`cad/parts/`](cad/parts/) — individual STEP/STL/SVG;
- [`drawings/`](drawings/) — projections, target layout and printable markers;
- [`../hardware/BOM.csv`](../hardware/BOM.csv) — line-item budget.
