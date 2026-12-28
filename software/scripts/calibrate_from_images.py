#!/usr/bin/env python3
"""Calibrate one camera from real checkerboard images.

Example:
    python software/scripts/calibrate_from_images.py \
        --images data/calibration/left --pattern 9 6 --square-m 0.03 \
        --out data/calibration/left_calibration.json
"""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2

from aitalign.calibration import calibrate_intrinsics, save_calibration


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", type=Path, required=True)
    ap.add_argument("--pattern", nargs=2, type=int, default=[9, 6],
                    help="number of squares (columns rows), not inner corners")
    ap.add_argument("--square-m", type=float, default=0.03)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    files = sorted(
        p for p in args.images.iterdir()
        if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}
    )
    images = [cv2.imread(str(p)) for p in files]
    images = [im for im in images if im is not None]
    if not images:
        raise SystemExit("no readable images")
    result = calibrate_intrinsics(
        images,
        pattern_size=(args.pattern[0] - 1, args.pattern[1] - 1),
        square_m=args.square_m,
        image_size=(images[0].shape[1], images[0].shape[0]),
    )
    save_calibration(result, args.out)
    print(f"{args.out}: used={result['used_views']} rms={result['rms_reprojection_px']:.3f}px")


if __name__ == "__main__":
    main()
