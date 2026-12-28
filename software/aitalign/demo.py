"""Generate a human-readable synthetic demo figure and measurement JSON."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import cv2

from .alignment import alignment_for_dicts
from .config import REPO_ROOT, default_rig, default_target, default_target_pose
from .reconstruction import reconstruct_from_images
from .render import render_pair
from .targets import Detection, draw_detections, marker_centers_world


def run_demo(out_dir: Path | None = None) -> dict:
    out_dir = Path(out_dir or (REPO_ROOT / "results"))
    out_dir.mkdir(parents=True, exist_ok=True)
    rig = default_rig()
    target = default_target()
    R_gt, t_gt = np.eye(3), np.array([0.0, 0.0, 1.0])
    pair = render_pair(rig, target, R_gt, t_gt, seed=20261227)
    rec, left_det, right_det = reconstruct_from_images(rig, target, pair["left"], pair["right"])
    alignment, center_errors = alignment_for_dicts(target, rec.as_dict(), R_gt, t_gt)
    cv2.imwrite(str(out_dir / "demo_left.png"), draw_detections(pair["left"], left_det))
    cv2.imwrite(str(out_dir / "demo_right.png"), draw_detections(pair["right"], right_det))
    np.save(out_dir / "demo_points_world.npy", rec.points_world)

    fig = plt.figure(figsize=(12, 8))
    ax1 = fig.add_subplot(2, 2, 1)
    ax1.imshow(cv2.cvtColor(pair["left"], cv2.COLOR_BGR2RGB))
    ax1.set_title("Left camera: synthetic image")
    ax1.axis("off")
    ax2 = fig.add_subplot(2, 2, 2)
    ax2.imshow(cv2.cvtColor(pair["right"], cv2.COLOR_BGR2RGB))
    ax2.set_title("Right camera: synthetic image")
    ax2.axis("off")
    ax3 = fig.add_subplot(2, 2, 3, projection="3d")
    gt = marker_centers_world(target, R_gt, t_gt)
    gt_points = np.vstack([gt[i] for i in rec.marker_ids])
    ax3.scatter(gt_points[:, 0], gt_points[:, 1], gt_points[:, 2], label="ground truth", s=50)
    ax3.scatter(rec.points_world[:, 0], rec.points_world[:, 1], rec.points_world[:, 2], label="measured", s=25)
    ax3.set_title("Target marker centers (m)")
    ax3.set_xlabel("x")
    ax3.set_ylabel("y")
    ax3.set_zlabel("z")
    ax3.legend()
    ax4 = fig.add_subplot(2, 2, 4)
    ax4.bar([str(i) for i in rec.marker_ids], [center_errors[i] for i in rec.marker_ids], color="#2f6f9f")
    ax4.set_title("3D center error per marker (mm)")
    ax4.set_xlabel("marker id")
    ax4.set_ylabel("mm")
    ax4.grid(axis="y", alpha=0.2)
    fig.suptitle("AIT-Align v0.1 synthetic demo", fontsize=16)
    fig.tight_layout()
    fig.savefig(out_dir / "demo.png", dpi=160)
    plt.close(fig)
    payload = {
        "status": "synthetic demo",
        "ground_truth": {"R": R_gt.tolist(), "t": t_gt.tolist()},
        "alignment": {
            "translation_error_mm": alignment.translation_error_mm,
            "rotation_error_deg": alignment.rotation_error_deg,
            "residual_rms_mm": alignment.residual_rms_mm,
        },
        "center_error_mm": {str(k): v for k, v in center_errors.items()},
        "marker_ids": rec.marker_ids,
        "points_world": rec.points_world.tolist(),
    }
    (out_dir / "demo_measurement.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload
