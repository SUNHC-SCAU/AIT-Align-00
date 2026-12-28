"""Synthetic renderer used to exercise detection and reconstruction without hardware."""

from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np

from .config import RigConfig, TargetConfig, default_rig, default_target, default_target_pose
from .geometry import apply_pose, project_points
from .targets import marker_corners_world, marker_centers_world, marker_image


def _background(width: int, height: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    base = 28.0 + 35.0 * (xx / max(width - 1, 1)) + 25.0 * (yy / max(height - 1, 1))
    image = np.zeros((height, width, 3), dtype=np.float32)
    image[..., 0] = base + 4
    image[..., 1] = base + 12
    image[..., 2] = base + 18
    # Structured, non-semantic texture; markers remain the measured features.
    for _ in range(18):
        center = (int(rng.integers(0, width)), int(rng.integers(0, height)))
        axes = (int(rng.integers(30, width // 4)), int(rng.integers(20, height // 5)))
        angle = float(rng.uniform(0, 180))
        value = int(rng.integers(35, 85))
        cv2.ellipse(image, center, axes, angle, 0, 360, (value, value + 4, value + 8), -1)
    # A subtle panel outline for visual context.
    cv2.rectangle(image, (width // 4, height // 4), (3 * width // 4, 3 * height // 4), (90, 95, 100), 2)
    noise = rng.normal(0.0, 2.5, size=image.shape)
    return np.clip(image + noise, 0, 255).astype(np.uint8)


def render_view(camera, center, target, R_target, t_target, **kwargs):
    width, height = camera.width, camera.height
    seed = kwargs.pop("seed", 0)
    marker_px = kwargs.pop("marker_px", 180)
    add_noise = kwargs.pop("add_noise", True)
    blur_sigma = kwargs.pop("blur_sigma", 0.5)
    image = _background(width, height, seed=seed)
    corner_map = marker_corners_world(target, R_target, t_target)
    center_map = marker_centers_world(target, R_target, t_target)
    projected_centers: dict[int, np.ndarray] = {}
    projected_corners: dict[int, np.ndarray] = {}
    draw_order = sorted(
        [(float(np.mean(corners[:, 2])), mid) for mid, corners in corner_map.items()], reverse=True
    )
    for _, marker_id in draw_order:
        corners = corner_map[marker_id]
        try:
            projected = project_points(corners, camera.K, np.eye(3), -np.asarray(center))
        except ValueError:
            continue
        projected_corners[marker_id] = projected
        projected_centers[marker_id] = project_points(
            center_map[marker_id].reshape(1, 3), camera.K, np.eye(3), -np.asarray(center)
        )[0]
        if (
            np.any(projected < 0)
            or np.any(projected[:, 0] >= width)
            or np.any(projected[:, 1] >= height)
        ):
            continue
        texture = marker_image(target.dictionary_name, marker_id, marker_px)
        side = texture.shape[0]
        src = np.float32([[0, 0], [side - 1, 0], [side - 1, side - 1], [0, side - 1]])
        dst = np.float32(projected)
        H = cv2.getPerspectiveTransform(src, dst)
        warped = cv2.warpPerspective(texture, H, (width, height), flags=cv2.INTER_LINEAR)
        mask = cv2.warpPerspective(
            np.full((side, side), 255, dtype=np.uint8), H, (width, height), flags=cv2.INTER_NEAREST
        )
        image[mask > 0] = cv2.cvtColor(warped, cv2.COLOR_GRAY2BGR)[mask > 0]
    if blur_sigma > 0:
        image = cv2.GaussianBlur(image, (0, 0), blur_sigma)
    if add_noise:
        rng = np.random.default_rng(seed + 1000)
        image = np.clip(image.astype(np.float32) + rng.normal(0.0, 2.0, image.shape), 0, 255).astype(np.uint8)
    return image, projected_centers, projected_corners


def render_pair(
    rig: RigConfig,
    target: TargetConfig,
    R_target: np.ndarray,
    t_target: np.ndarray,
    *,
    seed: int = 0,
    marker_px: int = 180,
    add_noise: bool = True,
    blur_sigma: float = 0.5,
):
    left_img, left_centers, left_corners = render_view(
        rig.camera, rig.left_center, target, R_target, t_target, seed=seed, marker_px=marker_px,
        add_noise=add_noise, blur_sigma=blur_sigma,
    )
    right_img, right_centers, right_corners = render_view(
        rig.camera, rig.right_center, target, R_target, t_target, seed=seed + 1, marker_px=marker_px,
        add_noise=add_noise, blur_sigma=blur_sigma,
    )
    return {
        "left": left_img,
        "right": right_img,
        "left_centers": left_centers,
        "right_centers": right_centers,
        "left_corners": left_corners,
        "right_corners": right_corners,
    }


def render_dataset(
    out_dir: Path,
    rig: RigConfig | None = None,
    target: TargetConfig | None = None,
    n_views: int = 6,
    seed: int = 20261227,
) -> dict:
    """Render a small deterministic dataset and write images plus metadata."""

    rig = rig or default_rig()
    target = target or default_target()
    out_dir = Path(out_dir)
    (out_dir / "images").mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    metadata = {
        "camera": {
            "K": rig.camera.K.tolist(),
            "dist": rig.camera.dist.tolist(),
            "width": rig.camera.width,
            "height": rig.camera.height,
        },
        "rig": {
            "baseline_m": rig.baseline_m,
            "left_center": rig.left_center.tolist(),
            "right_center": rig.right_center.tolist(),
        },
        "target": {
            "dictionary": target.dictionary_name,
            "marker_size_m": target.marker_size_m,
            "ids": list(target.marker_ids),
            "centers_m": target.centers_m.tolist(),
        },
        "views": [],
    }
    for i in range(n_views):
        if i == 0:
            R_gt, t_gt = default_target_pose()
        else:
            R_gt = np.eye(3)
            t_gt = np.array(
                [rng.uniform(-0.018, 0.018), rng.uniform(-0.015, 0.015), 1.0 + rng.uniform(-0.03, 0.03)],
                dtype=np.float64,
            )
        pair = render_pair(rig, target, R_gt, t_gt, seed=seed + i * 11)
        stem = f"view_{i:02d}"
        cv2.imwrite(str(out_dir / "images" / f"{stem}_left.png"), pair["left"])
        cv2.imwrite(str(out_dir / "images" / f"{stem}_right.png"), pair["right"])
        metadata["views"].append(
            {
                "stem": stem,
                "R_gt": R_gt.tolist(),
                "t_gt": t_gt.tolist(),
                "centers_world_gt": {
                    str(mid): center.tolist()
                    for mid, center in marker_centers_world(target, R_gt, t_gt).items()
                },
                "projected_centers_left": {str(k): v.tolist() for k, v in pair["left_centers"].items()},
                "projected_centers_right": {str(k): v.tolist() for k, v in pair["right_centers"].items()},
            }
        )
    (out_dir / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata
