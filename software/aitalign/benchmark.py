"""CPU benchmarks and synthetic-data validation for AIT-Align."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .alignment import alignment_for_dicts
from .calibration import (
    save_calibration,
    synthetic_calibration_benchmark,
)
from .config import REPO_ROOT, TargetConfig, default_rig, default_target
from .geometry import percentile_summary, project_points, rotation_matrix, rms
from .reconstruction import reconstruct_from_images, reconstruct_pair
from .render import render_pair
from .targets import Detection, marker_centers_world


def _random_target_pose(rng: np.random.Generator, large: bool = False) -> tuple[np.ndarray, np.ndarray]:
    if large:
        rx, ry, rz = rng.uniform([-8, -8, -6], [8, 8, 6])
        tx, ty, dz = rng.uniform([-0.025, -0.02, -0.04], [0.025, 0.02, 0.04])
    else:
        rx, ry, rz = rng.uniform([-4, -4, -4], [4, 4, 4])
        tx, ty, dz = rng.uniform([-0.02, -0.015, -0.03], [0.02, 0.015, 0.03])
    return rotation_matrix(rx, ry, rz), np.array([tx, ty, 1.0 + dz], dtype=np.float64)


def _project_centers(rig, centers: dict[int, np.ndarray], camera_center: np.ndarray):
    ids = sorted(centers)
    points = np.vstack([centers[i] for i in ids])
    uv = project_points(points, rig.camera.K, np.eye(3), -np.asarray(camera_center))
    return ids, uv


def _reconstruct_observed(rig, ids, uv_left, uv_right) -> dict[int, np.ndarray]:
    P_left = rig.camera.K @ np.hstack([np.eye(3), (-rig.left_center).reshape(3, 1)])
    P_right = rig.camera.K @ np.hstack([np.eye(3), (-rig.right_center).reshape(3, 1)])
    from .geometry import triangulate_stereo

    points = triangulate_stereo(P_left, P_right, uv_left, uv_right)
    return {int(mid): p for mid, p in zip(ids, points)}


def run_pose_noise_benchmark(
    n_trials: int = 300,
    noise_px: float = 0.25,
    seed: int = 20261227,
) -> tuple[list[dict], dict]:
    """Monte Carlo on projected marker centers: isolates triangulation + alignment."""

    rng = np.random.default_rng(seed)
    rig = default_rig()
    target = default_target()
    rows: list[dict] = []
    for trial in range(n_trials):
        R_gt, t_gt = _random_target_pose(rng, large=False)
        centers_gt = marker_centers_world(target, R_gt, t_gt)
        ids, uv_left_gt = _project_centers(rig, centers_gt, rig.left_center)
        _, uv_right_gt = _project_centers(rig, centers_gt, rig.right_center)
        uv_left = uv_left_gt + rng.normal(0, noise_px, uv_left_gt.shape)
        uv_right = uv_right_gt + rng.normal(0, noise_px, uv_right_gt.shape)
        measured = _reconstruct_observed(rig, ids, uv_left, uv_right)
        alignment, center_errors = alignment_for_dicts(target, measured, R_gt, t_gt)
        rows.append(
            {
                "trial": trial,
                "mean_center_error_mm": float(np.mean(list(center_errors.values()))),
                "max_center_error_mm": float(np.max(list(center_errors.values()))),
                "alignment_translation_mm": alignment.translation_error_mm,
                "alignment_rotation_deg": alignment.rotation_error_deg,
                "alignment_residual_rms_mm": alignment.residual_rms_mm,
            }
        )
    summary = {
        "noise_px": noise_px,
        "trials": n_trials,
        "center_error_mm": percentile_summary(r["mean_center_error_mm"] for r in rows),
        "max_center_error_mm": percentile_summary(r["max_center_error_mm"] for r in rows),
        "alignment_translation_mm": percentile_summary(r["alignment_translation_mm"] for r in rows),
        "alignment_rotation_deg": percentile_summary(r["alignment_rotation_deg"] for r in rows),
    }
    return rows, summary


def run_image_benchmark(
    n_views: int = 6,
    seed: int = 20261227,
    noise: bool = True,
) -> tuple[list[dict], dict]:
    """End-to-end synthetic images -> ArUco detection -> stereo -> 6-DoF alignment."""

    rng = np.random.default_rng(seed)
    rig = default_rig()
    target = default_target()
    rows: list[dict] = []
    for view in range(n_views):
        R_gt, t_gt = _random_target_pose(rng, large=True) if view else (np.eye(3), np.array([0.0, 0.0, 1.0]))
        pair = render_pair(rig, target, R_gt, t_gt, seed=seed + 100 * view, add_noise=noise)
        rec, left_det, right_det = reconstruct_from_images(rig, target, pair["left"], pair["right"])
        detected = len(rec.marker_ids)
        if detected < 3:
            rows.append(
                {
                    "view": view,
                    "detected": detected,
                    "mean_center_error_mm": float("nan"),
                    "alignment_translation_mm": float("nan"),
                    "alignment_rotation_deg": float("nan"),
                }
            )
            continue
        alignment, center_errors = alignment_for_dicts(target, rec.as_dict(), R_gt, t_gt)
        rows.append(
            {
                "view": view,
                "detected": detected,
                "mean_center_error_mm": float(np.mean(list(center_errors.values()))),
                "max_center_error_mm": float(np.max(list(center_errors.values()))),
                "alignment_translation_mm": alignment.translation_error_mm,
                "alignment_rotation_deg": alignment.rotation_error_deg,
                "alignment_residual_rms_mm": alignment.residual_rms_mm,
            }
        )
    valid = [r for r in rows if np.isfinite(r["mean_center_error_mm"])]
    summary = {
        "views": n_views,
        "detected_markers_total": int(sum(r["detected"] for r in rows)),
        "expected_markers_total": int(n_views * len(target.marker_ids)),
        "full_detection_views": int(sum(r["detected"] == len(target.marker_ids) for r in rows)),
        "center_error_mm": percentile_summary(r["mean_center_error_mm"] for r in valid),
        "alignment_translation_mm": percentile_summary(r["alignment_translation_mm"] for r in valid),
        "alignment_rotation_deg": percentile_summary(r["alignment_rotation_deg"] for r in valid),
    }
    return rows, summary


def _write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fields = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def _plot_hist(values: list[float], path: Path, xlabel: str, title: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(values, bins=30, color="#2f6f9f", alpha=0.85, edgecolor="white")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("count")
    ax.set_title(title)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def run_all(out_dir: Path | None = None, save_images: bool = False) -> dict:
    out_dir = Path(out_dir or (REPO_ROOT / "results"))
    out_dir.mkdir(parents=True, exist_ok=True)
    pose_rows, pose_summary = run_pose_noise_benchmark()
    image_rows, image_summary = run_image_benchmark()
    calib_result, _ = synthetic_calibration_benchmark()
    _write_csv(out_dir / "pose_noise_runs.csv", pose_rows)
    _write_csv(out_dir / "image_runs.csv", image_rows)
    save_calibration(
        {
            **calib_result,
            "ground_truth_K": calib_result["ground_truth_K"].tolist(),
        },
        out_dir / "calibration.json",
    )
    summary = {
        "pose_noise": pose_summary,
        "image_pipeline": image_summary,
        "calibration": {
            "used_views": calib_result["used_views"],
            "rms_reprojection_px": calib_result["rms_reprojection_px"],
            "fx_rel_error_pct": calib_result["fx_rel_error_pct"],
            "fy_rel_error_pct": calib_result["fy_rel_error_pct"],
        },
        "hardware_status": "synthetic benchmark",
    }
    (out_dir / "benchmark_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    _plot_hist(
        [r["mean_center_error_mm"] for r in pose_rows],
        out_dir / "plots" / "pose_center_error_hist.png",
        "mean 3D center error (mm)",
        "Monte Carlo: triangulation center error",
    )
    _plot_hist(
        [r["alignment_translation_mm"] for r in pose_rows],
        out_dir / "plots" / "pose_translation_hist.png",
        "alignment translation error (mm)",
        "Monte Carlo: relative alignment translation",
    )
    _plot_hist(
        [r["alignment_rotation_deg"] for r in pose_rows],
        out_dir / "plots" / "pose_rotation_hist.png",
        "alignment rotation error (deg)",
        "Monte Carlo: relative alignment rotation",
    )
    if save_images:
        from .render import render_dataset

        render_dataset(out_dir / "synthetic_views")
    return summary
