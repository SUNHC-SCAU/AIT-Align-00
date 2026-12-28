#!/usr/bin/env python3
"""CadQuery model of the AIT-Align v0.1 bench metrology head.

Coordinate convention
---------------------
* x: stereo baseline (left -> right), right-handed
* y: vertical (positive = down; camera-image y convention)
* z: optical axis (camera -> target)

All dimensions are millimetres. This is a design-stage concept; tolerances,
fastener selection and metrology verification are tracked in the mechanical
README/BOM.
"""

from __future__ import annotations

from pathlib import Path

import cadquery as cq


ROOT = Path(__file__).resolve().parents[2]
CAD_DIR = ROOT / "mechanical" / "cad"
PART_DIR = CAD_DIR / "parts"


def box(x: float, y: float, z: float, center=(0.0, 0.0, 0.0)):
    return cq.Workplane("XY").box(x, y, z).translate(center)


def cut_cylinder(part, radius: float, height: float, center, direction):
    cylinder = cq.Solid.makeCylinder(
        radius, height, cq.Vector(*center), cq.Vector(*direction)
    )
    return part.cut(cq.Workplane().add(cylinder))


def base_plate():
    # Horizontal XZ plate, thickness along vertical y. 608 bearing seat at
    # x=0,z=0, four M4 feet/corner holes, and one 1/4-20 tripod adapter hole.
    part = box(160, 8, 160, (0, -116, 0))
    for x, z in [(-68, -68), (68, -68), (68, 68), (-68, 68)]:
        part = cut_cylinder(part, 2.2, 30, (x, -131, z), (0, 1, 0))
    part = cut_cylinder(part, 11.0, 30, (0, -131, 0), (0, 1, 0))
    part = cut_cylinder(part, 3.2, 30, (45, -131, -45), (0, 1, 0))
    return part


def yaw_plate():
    # Rotating platform above the base; central 8 mm shaft plus four M3 holes.
    part = box(120, 8, 120, (0, -92, 0))
    part = cut_cylinder(part, 4.2, 24, (0, -104, 0), (0, 1, 0))
    for x, z in [(-42, -42), (42, -42), (42, 42), (-42, 42)]:
        part = cut_cylinder(part, 1.8, 24, (x, -104, z), (0, 1, 0))
    return part


def u_yoke():
    # U-shaped tilt cradle. Base is horizontal; arms at z=/-55 carry the x-axis
    # tilt shaft. The camera bar passes between the arms at y=0,z=0.
    part = box(120, 8, 120, (0, -84, 0))
    for z in (-55, 55):
        part = part.union(box(80, 100, 10, (0, -30, z)))
    # 608 bearing bores through both arms along x.
    for z in (-55, 55):
        part = cut_cylinder(part, 11.0, 160, (-80, 0, z), (1, 0, 0))
    return part


def camera_bar():
    # 300 mm baseline, 360 mm overall bar, central tilt hub. Camera optical
    # axes are +z; camera boards sit on the two front plates at x=+/-150.
    part = box(360, 40, 12, (0, 0, 0))
    hub = box(80, 50, 30, (0, 0, 0))
    part = part.union(hub)
    # Tilt shaft bore through the hub along x.
    part = cut_cylinder(part, 4.2, 100, (-50, 0, 0), (1, 0, 0))
    # 4x M3 camera-plate mounting holes at each camera station, through z.
    for x in (-150, 150):
        for y in (-12, 12):
            part = cut_cylinder(part, 1.6, 30, (x, y, -15), (0, 0, 1))
    return part


def camera_plate():
    # 44 x 44 x 4 mm front plate; 16 mm lens aperture; 4x M2.5 board mounts.
    part = box(44, 44, 4, (0, 0, 10))
    part = cut_cylinder(part, 8.0, 12, (0, 0, 6), (0, 0, 1))
    for x in (-14, 14):
        for y in (-14, 14):
            part = cut_cylinder(part, 1.35, 12, (x, y, 6), (0, 0, 1))
    return part


def imu_plate():
    # Small BNO085 carrier above the camera bar (bar top is y=+20).
    part = box(30, 3, 20, (50, 21.5, 0))
    for x in (-10, 10):
        for z in (-7, 7):
            part = cut_cylinder(part, 1.2, 10, (50 + x, 18, z), (0, 1, 0))
    return part


def shaft(length: float, axis: str):
    if axis == "x":
        return cq.Workplane("YZ").circle(4.0).extrude(length).translate((-length / 2, 0, 0))
    if axis == "y":
        return cq.Workplane("XZ").circle(4.0).extrude(length).translate((0, -length / 2, 0))
    if axis == "z":
        return cq.Workplane("XY").circle(4.0).extrude(length).translate((0, 0, -length / 2))
    raise ValueError(axis)


def nema17(axis: str, center: tuple[float, float, float]):
    # Reference envelope only (42.3 x 42.3 x 40); not a metrology datum.
    if axis == "x":
        b = cq.Workplane("XY").box(40, 42.3, 42.3)
    elif axis == "y":
        b = cq.Workplane("XY").box(42.3, 40, 42.3)
    else:
        b = cq.Workplane("XY").box(42.3, 42.3, 40)
    return b.translate(center)


def target_plate():
    # 600 x 400 x 6 mm printed/laser-cut target plate. Marker centers follow
    # software/aitalign/config.py; shallow 62 mm pockets locate 60 mm markers.
    part = box(600, 400, 6, (0, 0, 1000))
    centers = [(-220, -120), (0, -120), (220, -120), (-220, 120), (0, 120), (220, 120)]
    for x, y in centers:
        # Camera-facing surface is z=997; leave a shallow locator recess.
        part = part.cut(box(62, 62, 1.6, (x, y, 997.8)))
    for x, y in [(-280, -180), (280, -180), (280, 180), (-280, 180)]:
        part = cut_cylinder(part, 2.2, 12, (x, y, 994), (0, 0, 1))
    return part


def scale_bar():
    part = box(300, 14, 4, (0, 0, 1000))
    for x in (-130, 130):
        part = part.cut(box(62, 62, 1.6, (x, 0, 997.8)))
    return part


def electronics_tray():
    part = box(160, 110, 35, (0, 0, 17.5))
    inner = box(156, 106, 40, (0, 0, 22))
    part = part.cut(inner)
    for x in (-75, 75):
        for y in (-50, 50):
            part = cut_cylinder(part, 1.8, 10, (x, y, -2), (0, 0, 1))
    return part


def _export(part, name: str):
    PART_DIR.mkdir(parents=True, exist_ok=True)
    cq.exporters.export(part, str(PART_DIR / f"{name}.step"))
    cq.exporters.export(part, str(PART_DIR / f"{name}.stl"))
    cq.exporters.export(part, str(PART_DIR / f"{name}.svg"))


def build():
    CAD_DIR.mkdir(parents=True, exist_ok=True)
    PART_DIR.mkdir(parents=True, exist_ok=True)
    parts = {
        "base_plate": base_plate(),
        "yaw_plate": yaw_plate(),
        "u_yoke": u_yoke(),
        "camera_bar": camera_bar(),
        "camera_plate": camera_plate(),
        "imu_plate": imu_plate(),
        "target_plate": target_plate(),
        "scale_bar": scale_bar(),
        "electronics_tray": electronics_tray(),
    }
    for name, part in parts.items():
        _export(part, name)

    # A left and right copy of the camera plate for inspection/assembly.
    for name, x in [("camera_plate_left", -150), ("camera_plate_right", 150)]:
        part = camera_plate().translate((x, 0, 0))
        _export(part, name)

    rig = cq.Assembly(name="AIT-Align-v0.1-rig")
    rig.add(base_plate(), name="base_plate_160x160x8", color=cq.Color(0.30, 0.32, 0.35))
    rig.add(yaw_plate(), name="yaw_plate_120x120x8", color=cq.Color(0.55, 0.57, 0.60))
    rig.add(u_yoke(), name="u_yoke", color=cq.Color(0.65, 0.67, 0.70))
    rig.add(camera_bar(), name="camera_bar_300mm_baseline", color=cq.Color(0.22, 0.30, 0.38))
    rig.add(camera_plate().translate((-150, 0, 0)), name="camera_plate_left", color=cq.Color(0.15, 0.15, 0.18))
    rig.add(camera_plate().translate((150, 0, 0)), name="camera_plate_right", color=cq.Color(0.15, 0.15, 0.18))
    rig.add(imu_plate(), name="imu_plate", color=cq.Color(0.20, 0.55, 0.35))
    rig.add(nema17("x", (0, 0, 81)), name="nema17_tilt_envelope", color=cq.Color(0.05, 0.05, 0.05))
    rig.add(nema17("y", (0, -140, 0)), name="nema17_yaw_envelope", color=cq.Color(0.05, 0.05, 0.05))
    rig.add(shaft(140, "y").translate((0, -70, 0)), name="yaw_shaft_8mm", color=cq.Color(0.60, 0.60, 0.62))
    rig.add(shaft(160, "x"), name="tilt_shaft_8mm", color=cq.Color(0.60, 0.60, 0.62))
    try:
        rig.save(str(CAD_DIR / "rig_assembly.step"))
    except Exception as exc:  # keep the individual parts useful even if assembly export fails
        (CAD_DIR / "assembly_export_error.txt").write_text(str(exc), encoding="utf-8")
    try:
        compound = rig.toCompound()
        cq.exporters.export(compound, str(CAD_DIR / "rig_assembly.svg"))
    except Exception as exc:
        (CAD_DIR / "assembly_svg_error.txt").write_text(str(exc), encoding="utf-8")
    print(f"Built {len(parts)} part families in {PART_DIR}")


if __name__ == "__main__":
    build()
