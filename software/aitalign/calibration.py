"""Checkerboard intrinsic calibration (synthetic validation + real-image path)."""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

from .config import CameraModel, default_camera
from .geometry import project_points, rotation_matrix


def checkerboard_texture(squares_x: int = 9, squares_y: int = 6, square_px: int = 90, border_squares: int = 1) -> np.ndarray:
    """Return a grayscale checkerboard with a white quiet border.

    The inner corner count is (squares_x-1, squares_y-1).
    """

    total_x = squares_x + 2 * border_squares
    total_y = squares_y + 2 * border_squares
    texture = np.full((total_y * square_px, total_x * square_px), 255, dtype=np.uint8)
    for j in range(squares_y):
        for i in range(squares_x):
            if (i + j) % 2 == 0:
                x0 = (i + border_squares) * square_px
                y0 = (j + border_squares) * square_px
                texture[y0 : y0 + square_px, x0 : x0 + square_px] = 0
    return texture


def render_checkerboard_view(
    camera: CameraModel,
    texture: np.ndarray,
    R_board: np.ndarray,
    t_board: np.ndarray,
    squares_x: int = 9,
    squares_y: int = 6,
    border_squares: int = 1,
    square_m: float = 0.03,
    seed: int = 0,
) -> tuple[np.ndarray, np.ndarray | None]:
    """Render a checkerboard in front of the camera; return image and board gray."""

    width, height = camera.width, camera.height
    total_x = squares_x + 2 * border_squares
    total_y = squares_y + 2 * border_squares
    half_w = total_x * square_m / 2.0
    half_h = total_y * square_m / 2.0
    corners_local = np.array(
        [[-half_w, -half_h, 0], [half_w, -half_h, 0], [half_w, half_h, 0], [-half_w, half_h, 0]],
        dtype=np.float64,
    )
    corners_world = (corners_local @ R_board.T) + np.asarray(t_board).reshape(1, 3)
    corners_px = project_points(corners_world, camera.K, np.eye(3), np.zeros(3))

    # Warp texture to the projected board. Cameras are at the origin in this
    # calibration renderer, so t=-C is zero.
    h, w = texture.shape[:2]
    src = np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
    H = cv2.getPerspectiveTransform(src, np.float32(corners_px))
    warped = cv2.warpPerspective(texture, H, (width, height), flags=cv2.INTER_LINEAR)
    mask = cv2.warpPerspective(np.full((h, w), 255, dtype=np.uint8), H, (width, height), flags=cv2.INTER_NEAREST)
    image = np.full((height, width), 35, dtype=np.uint8)
    image[mask > 0] = warped[mask > 0]
    if seed:
        rng = np.random.default_rng(seed)
        image = np.clip(image.astype(np.float32) + rng.normal(0, 1.5, image.shape), 0, 255).astype(np.uint8)
    return cv2.cvtColor(image, cv2.COLOR_GRAY2BGR), image


def calibrate_intrinsics(
    images: list[np.ndarray],
    pattern_size: tuple[int, int] = (8, 5),
    square_m: float = 0.03,
    image_size: tuple[int, int] | None = None,
) -> dict:
    """Calibrate one camera from checkerboard images using Zhang's method."""

    objp = np.zeros((pattern_size[0] * pattern_size[1], 3), np.float64)
    objp[:, :2] = np.mgrid[0 : pattern_size[0], 0 : pattern_size[1]].T.reshape(-1, 2) * square_m
    objpoints: list[np.ndarray] = []
    imgpoints: list[np.ndarray] = []
    used = 0
    for img in images:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
        ok, corners = cv2.findChessboardCorners(
            gray,
            pattern_size,
            None,
            flags=cv2.CALIB_CB_ADAPTIVE_THRESH + cv2.CALIB_CB_NORMALIZE_IMAGE,
        )
        if not ok:
            continue
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.001)
        corners = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), criteria)
        objpoints.append(objp.copy())
        imgpoints.append(corners.reshape(-1, 2))
        used += 1
    if used < 3:
        raise RuntimeError(f"Only {used} checkerboard views detected; need at least 3")
    if image_size is None:
        image_size = (images[0].shape[1], images[0].shape[0])
    rms, K, dist, rvecs, tvecs = cv2.calibrateCamera(
        objpoints, imgpoints, image_size, None, None
    )
    return {
        "used_views": used,
        "rms_reprojection_px": float(rms),
        "K": K,
        "dist": dist.reshape(-1),
        "rvecs": rvecs,
        "tvecs": tvecs,
        "image_size": image_size,
        "pattern_size": pattern_size,
        "square_m": square_m,
    }


def synthetic_calibration_benchmark(
    n_views: int = 30,
    seed: int = 20261227,
    squares_x: int = 9,
    squares_y: int = 6,
    square_m: float = 0.03,
) -> tuple[dict, dict]:
    """Create synthetic checkerboards and compare calibrated K to ground truth."""

    camera = default_camera()
    texture = checkerboard_texture(squares_x=squares_x, squares_y=squares_y)
    rng = np.random.default_rng(seed)
    images: list[np.ndarray] = []
    poses: list[dict] = []
    for i in range(n_views):
        if i == 0:
            rx = ry = rz = 0.0
            tx = ty = 0.0
        else:
            rx, ry, rz = rng.uniform([-22, -22, -22], [22, 22, 22])
            tx, ty = rng.uniform([-0.09, -0.09], [0.09, 0.09])
        R_board = rotation_matrix(rx, ry, rz)
        t_board = np.array([tx, ty, 1.0], dtype=np.float64)
        img, _ = render_checkerboard_view(
            camera,
            texture,
            R_board,
            t_board,
            squares_x=squares_x,
            squares_y=squares_y,
            square_m=square_m,
            seed=seed + i,
        )
        images.append(img)
        poses.append({"R": R_board.tolist(), "t": t_board.tolist()})
    result = calibrate_intrinsics(
        images,
        pattern_size=(squares_x - 1, squares_y - 1),
        square_m=square_m,
        image_size=(camera.width, camera.height),
    )
    result["ground_truth_K"] = camera.K
    result["fx_rel_error_pct"] = float(abs(result["K"][0, 0] - camera.K[0, 0]) / camera.K[0, 0] * 100)
    result["fy_rel_error_pct"] = float(abs(result["K"][1, 1] - camera.K[1, 1]) / camera.K[1, 1] * 100)
    result["poses"] = poses
    return result, {"images": images, "camera": camera}


def save_calibration(result: dict, path: Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "used_views": result["used_views"],
        "rms_reprojection_px": result["rms_reprojection_px"],
        "K": result["K"].tolist(),
        "dist": np.asarray(result["dist"]).reshape(-1).tolist(),
        "image_size": list(result["image_size"]),
        "pattern_size": list(result["pattern_size"]),
        "square_m": result["square_m"],
        "fx_rel_error_pct": result.get("fx_rel_error_pct"),
        "fy_rel_error_pct": result.get("fy_rel_error_pct"),
    }
    import json

    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
