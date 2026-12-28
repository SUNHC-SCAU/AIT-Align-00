"""Small, tested geometry helpers used by calibration, rendering and alignment."""

from __future__ import annotations

import math
from typing import Iterable

import numpy as np


def rotation_matrix(rx_deg: float = 0.0, ry_deg: float = 0.0, rz_deg: float = 0.0) -> np.ndarray:
    """R = Rz @ Ry @ Rx, with angles in degrees."""

    rx, ry, rz = np.deg2rad([rx_deg, ry_deg, rz_deg])
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]], dtype=np.float64)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], dtype=np.float64)
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]], dtype=np.float64)
    return Rz @ Ry @ Rx


def apply_pose(points: np.ndarray, R: np.ndarray, t: np.ndarray) -> np.ndarray:
    points = np.asarray(points, dtype=np.float64).reshape(-1, 3)
    return (points @ R.T) + np.asarray(t, dtype=np.float64).reshape(1, 3)


def camera_projection(K: np.ndarray, R: np.ndarray, t: np.ndarray) -> np.ndarray:
    """3x4 projection matrix P = K [R|t]."""

    return np.asarray(K, dtype=np.float64) @ np.hstack(
        [np.asarray(R, dtype=np.float64), np.asarray(t, dtype=np.float64).reshape(3, 1)]
    )


def camera_projection_from_center(K: np.ndarray, R: np.ndarray, center: np.ndarray) -> np.ndarray:
    """Projection matrix for a camera at world `center` with orientation R."""

    R = np.asarray(R, dtype=np.float64)
    center = np.asarray(center, dtype=np.float64).reshape(3)
    return camera_projection(K, R, -R @ center)


def project_points(
    points: np.ndarray,
    K: np.ndarray,
    R: np.ndarray,
    t: np.ndarray,
    eps: float = 1e-12,
) -> np.ndarray:
    """Project Nx3 world points to Nx2 pixels."""

    points = np.asarray(points, dtype=np.float64).reshape(-1, 3)
    P = camera_projection(K, R, t)
    homogeneous = np.hstack([points, np.ones((len(points), 1))])
    projected = homogeneous @ P.T
    z = projected[:, 2:3]
    if np.any(np.abs(z) < eps):
        raise ValueError("Point lies on the camera plane or behind the camera")
    return projected[:, :2] / z


def triangulate_dlt(projections: Iterable[np.ndarray], observations: np.ndarray) -> np.ndarray:
    """Triangulate one 3D point from N camera projections and Nx2 observations."""

    P_list = [np.asarray(P, dtype=np.float64) for P in projections]
    obs = np.asarray(observations, dtype=np.float64).reshape(len(P_list), 2)
    if len(P_list) < 2:
        raise ValueError("At least two views are required")
    rows = []
    for P, (u, v) in zip(P_list, obs):
        rows.append(u * P[2] - P[0])
        rows.append(v * P[2] - P[1])
    A = np.asarray(rows, dtype=np.float64)
    _, _, vt = np.linalg.svd(A)
    X = vt[-1]
    if abs(X[3]) < 1e-12:
        raise ValueError("Degenerate triangulation")
    return X[:3] / X[3]


def triangulate_stereo(
    P_left: np.ndarray,
    P_right: np.ndarray,
    pts_left: np.ndarray,
    pts_right: np.ndarray,
) -> np.ndarray:
    """Triangulate a set of corresponding points; returns Nx3."""

    left = np.asarray(pts_left, dtype=np.float64).reshape(-1, 2)
    right = np.asarray(pts_right, dtype=np.float64).reshape(-1, 2)
    if len(left) != len(right):
        raise ValueError("Correspondence count mismatch")
    return np.vstack([triangulate_dlt([P_left, P_right], np.vstack([l, r])) for l, r in zip(left, right)])


def rigid_transform(src: np.ndarray, dst: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Least-squares rigid transform mapping src -> dst using Kabsch/SVD."""

    src = np.asarray(src, dtype=np.float64).reshape(-1, 3)
    dst = np.asarray(dst, dtype=np.float64).reshape(-1, 3)
    if src.shape != dst.shape or len(src) < 3:
        raise ValueError("Need at least three corresponding 3D points")
    src_mean = src.mean(axis=0)
    dst_mean = dst.mean(axis=0)
    H = (src - src_mean).T @ (dst - dst_mean)
    U, _, Vt = np.linalg.svd(H)
    R = Vt.T @ U.T
    if np.linalg.det(R) < 0:
        Vt[-1, :] *= -1.0
        R = Vt.T @ U.T
    t = dst_mean - R @ src_mean
    return R, t


def rotation_error_deg(R_est: np.ndarray, R_gt: np.ndarray) -> float:
    """Geodesic rotation error in degrees."""

    relative = np.asarray(R_est, dtype=np.float64).T @ np.asarray(R_gt, dtype=np.float64)
    cosine = np.clip((np.trace(relative) - 1.0) / 2.0, -1.0, 1.0)
    return float(np.rad2deg(np.arccos(cosine)))


def rms(values: Iterable[float]) -> float:
    values = np.asarray(list(values), dtype=np.float64)
    return float(np.sqrt(np.mean(values**2))) if len(values) else float("nan")


def percentile_summary(values: Iterable[float]) -> dict[str, float]:
    values = np.asarray(list(values), dtype=np.float64)
    return {
        "n": int(len(values)),
        "mean": float(values.mean()),
        "median": float(np.median(values)),
        "p95": float(np.percentile(values, 95)),
        "max": float(values.max()),
        "rms": rms(values),
    }
