#!/usr/bin/env python3
"""Draw the target-plate layout and a printable A4 ArUco marker sheet."""

from __future__ import annotations

from pathlib import Path

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "mechanical" / "drawings"
MARKER_DIR = ROOT / "mechanical" / "cad" / "markers"


def marker_image(marker_id: int, side_px: int = 700) -> np.ndarray:
    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    return cv2.aruco.generateImageMarker(dictionary, marker_id, side_px)


def target_layout():
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.add_patch(Rectangle((-300, -200), 600, 400, facecolor="#f7f7f2", edgecolor="#333333", lw=1.5))
    centers = [(-220, -120), (0, -120), (220, -120), (-220, 120), (0, 120), (220, 120)]
    for marker_id, (x, y) in enumerate(centers):
        ax.add_patch(Rectangle((x - 31, y - 31), 62, 62, facecolor="#d9e8f2", edgecolor="#2f5f8f", lw=1))
        img = marker_image(marker_id)
        ax.imshow(img, cmap="gray", extent=(x - 30, x + 30, y - 30, y + 30), zorder=2)
        ax.text(x, y - 38, f"ID {marker_id}", ha="center", va="top", fontsize=8, color="#1f4e79")
    for x, y in [(-280, -180), (280, -180), (280, 180), (-280, 180)]:
        ax.plot(x, y, "o", color="#555555", ms=5)
    ax.set_xlim(-330, 330)
    ax.set_ylim(-235, 235)
    ax.set_aspect("equal")
    # Match the camera-image convention: +y is down.
    ax.invert_yaxis()
    ax.set_xlabel("x (mm)")
    ax.set_ylabel("y (mm) — camera-image vertical")
    ax.set_title("AIT-Align target plate — 600 × 400 mm, 6 coded markers\nmarker centers: ±220 / 0 mm; ±120 mm; 60 mm markers", fontsize=11)
    ax.grid(True, alpha=0.2)
    fig.tight_layout()
    fig.savefig(OUT / "target_layout.png", dpi=180)
    fig.savefig(OUT / "target_layout.pdf")
    plt.close(fig)


def marker_sheet():
    # A4 portrait in inches. Marker axes are exactly 60 mm (2.362 in) wide so
    # that printing at 100% gives a 60 mm marker; verify with a ruler anyway.
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.patch.set_facecolor("white")
    marker_in = 60.0 / 25.4
    gap_in = 0.45
    margin_x = (8.27 - (2 * marker_in + gap_in)) / 2.0
    margin_y = (11.69 - (3 * marker_in + 2 * gap_in)) / 2.0
    for marker_id in range(6):
        row, col = divmod(marker_id, 2)
        left = (margin_x + col * (marker_in + gap_in)) / 8.27
        bottom = (margin_y + (2 - row) * (marker_in + gap_in)) / 11.69
        ax = fig.add_axes([left, bottom, marker_in / 8.27, marker_in / 11.69])
        img = marker_image(marker_id)
        ax.imshow(img, cmap="gray", vmin=0, vmax=255)
        ax.set_aspect("equal")
        ax.set_axis_off()
        ax.set_title(f"ID {marker_id}  (60 mm)", fontsize=10, pad=4)
        MARKER_DIR.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(MARKER_DIR / f"marker_{marker_id:02d}.png"), img)
    fig.suptitle("AIT-Align ArUco markers — DICT_4X4_50 — print at 100%", fontsize=14, y=0.97)
    fig.text(0.5, 0.025, "Verify a marker edge is 60 mm with calipers/ruler before assembly.", ha="center", fontsize=9)
    fig.savefig(OUT / "markers_A4.pdf")
    fig.savefig(OUT / "markers_A4.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    target_layout()
    marker_sheet()
    print("wrote target layout and marker sheet")
