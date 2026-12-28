#!/usr/bin/env python3
"""Measure one real/synthetic stereo pair using a calibration JSON.

Example:
    python software/scripts/measure_pair.py \
        --left frame_left.png --right frame_right.png \
        --calib data/calibration/left_calibration.json \
        --baseline-m 0.30 --out results/measurement.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import numpy as np

from aitalign.alignment import align_to_nominal
from aitalign.config import CameraModel, RigConfig, default_target
from aitalign.reconstruction import reconstruct_from_images
from aitalign.report import MeasurementReport


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--left", type=Path, required=True)
    ap.add_argument("--right", type=Path, required=True)
    ap.add_argument("--calib", type=Path, required=True)
    ap.add_argument("--baseline-m", type=float, default=0.30)
    ap.add_argument("--nominal-z", type=float, default=1.0,
                    help="expected target origin z in the rig frame (m)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--html", action="store_true")
    ap.add_argument("--synthetic", action="store_true",
                    help="label the report as synthetic/benchmark")
    args = ap.parse_args()
    cal = json.loads(args.calib.read_text(encoding="utf-8"))
    image = cv2.imread(str(args.left))
    if image is None:
        raise SystemExit("left image unreadable")
    camera = CameraModel(
        K=np.array(cal["K"], dtype=np.float64),
        dist=np.array(cal["dist"], dtype=np.float64),
        width=int(cal["image_size"][0]),
        height=int(cal["image_size"][1]),
    )
    rig = RigConfig(camera=camera, left_center=np.array([-args.baseline_m / 2, 0, 0]),
                    right_center=np.array([args.baseline_m / 2, 0, 0]))
    target = default_target()
    left = cv2.imread(str(args.left))
    right = cv2.imread(str(args.right))
    rec, left_det, right_det = reconstruct_from_images(rig, target, left, right)
    if len(rec.marker_ids) < 3:
        raise SystemExit(f"only {len(rec.marker_ids)} matched markers; need >=3")
    ids = sorted(rec.marker_ids)
    id_to_index = {marker_id: idx for idx, marker_id in enumerate(target.marker_ids)}
    nominal = np.vstack([target.centers_m[id_to_index[i]] for i in ids])
    alignment = align_to_nominal(
        nominal,
        rec.points_world,
        R_gt=np.eye(3),
        t_gt=np.array([0.0, 0.0, args.nominal_z], dtype=np.float64),
    )
    report = MeasurementReport(
        alignment=alignment,
        reconstruction=rec,
        warnings=[],
        status="synthetic/benchmark" if args.synthetic else "measured",
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    report.save_json(args.out)
    if args.html:
        args.out.with_suffix(".html").write_text(report.to_html(), encoding="utf-8")
    print(f"matched={len(ids)}; translation_error_vs_nominal={alignment.translation_error_mm:.3f} mm; "
          f"residual_rms={alignment.residual_rms_mm:.3f} mm; wrote {args.out}")


if __name__ == "__main__":
    main()
