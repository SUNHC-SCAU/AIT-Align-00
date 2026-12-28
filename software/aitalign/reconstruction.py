"""Stereo and multi-view reconstruction for coded target centers."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

from .config import RigConfig, TargetConfig
from .geometry import (
    camera_projection_from_center,
    project_points,
    triangulate_dlt,
    triangulate_stereo,
)
from .targets import Detection, detect_markers, detection_dict, marker_centers_world


def projection_matrices(rig: RigConfig) -> tuple[np.ndarray, np.ndarray]:
    """World-to-image projection matrices for the two cameras."""

    K = rig.camera.K
    P_left = camera_projection_from_center(K, np.eye(3), rig.left_center)
    P_right = camera_projection_from_center(K, np.eye(3), rig.right_center)
    return P_left, P_right


def match_detections(
    left: list[Detection], right: list[Detection]
) -> tuple[list[int], np.ndarray, np.ndarray]:
    left_map = detection_dict(left)
    right_map = detection_dict(right)
    ids = sorted(set(left_map) & set(right_map))
    if not ids:
        return [], np.empty((0, 2)), np.empty((0, 2))
    pts_left = np.vstack([left_map[i] for i in ids])
    pts_right = np.vstack([right_map[i] for i in ids])
    return ids, pts_left, pts_right


@dataclass
class Reconstruction:
    marker_ids: list[int]
    points_world: np.ndarray
    points_left: np.ndarray
    points_right: np.ndarray

    def as_dict(self) -> dict[int, np.ndarray]:
        return {int(mid): p for mid, p in zip(self.marker_ids, self.points_world)}


def reconstruct_pair(
    rig: RigConfig,
    left_detections: list[Detection],
    right_detections: list[Detection],
) -> Reconstruction:
    """Triangulate matched marker centers in world coordinates."""

    ids, pts_left, pts_right = match_detections(left_detections, right_detections)
    if not ids:
        return Reconstruction([], np.empty((0, 3)), pts_left, pts_right)
    P_left, P_right = projection_matrices(rig)
    pts = triangulate_stereo(P_left, P_right, pts_left, pts_right)
    return Reconstruction(ids, pts, pts_left, pts_right)


def reconstruct_from_images(
    rig: RigConfig, target: TargetConfig, left_image, right_image
) -> tuple[Reconstruction, list[Detection], list[Detection]]:
    left_det = detect_markers(left_image, target.dictionary_name, target.marker_ids)
    right_det = detect_markers(right_image, target.dictionary_name, target.marker_ids)
    left_det = undistort_detections(left_det, rig.camera)
    right_det = undistort_detections(right_det, rig.camera)
    return reconstruct_pair(rig, left_det, right_det), left_det, right_det


def undistort_detections(detections: list[Detection], camera) -> list[Detection]:
    """Apply camera distortion correction before triangulation.

    Detection corners are pixel coordinates in the distorted image. The generic
    projection matrices use an ideal pinhole model, so centers must be mapped
    to ideal pixel coordinates when the calibrated distortion is non-zero.
    """

    if not detections:
        return detections
    dist = np.asarray(camera.dist, dtype=np.float64).reshape(-1)
    if np.allclose(dist, 0.0):
        return detections
    centers = np.array([d.center for d in detections], dtype=np.float64).reshape(-1, 1, 2)
    ideal = cv2.undistortPoints(centers, camera.K, dist, P=camera.K).reshape(-1, 2)
    return [
        Detection(marker_id=d.marker_id, corners=d.corners.copy(), center=ideal[i])
        for i, d in enumerate(detections)
    ]


def reprojection_errors(
    rig: RigConfig, reconstruction: Reconstruction
) -> dict[int, dict[str, float]]:
    """Reprojection residuals for a reconstruction (for diagnostics only)."""

    P_left, P_right = projection_matrices(rig)
    result: dict[int, dict[str, float]] = {}
    for idx, marker_id in enumerate(reconstruction.marker_ids):
        X = np.append(reconstruction.points_world[idx], 1.0)
        proj_left = P_left @ X
        proj_right = P_right @ X
        uv_left = proj_left[:2] / proj_left[2]
        uv_right = proj_right[:2] / proj_right[2]
        result[int(marker_id)] = {
            "left_px": float(np.linalg.norm(uv_left - reconstruction.points_left[idx])),
            "right_px": float(np.linalg.norm(uv_right - reconstruction.points_right[idx])),
        }
    return result


def multi_view_triangulate(
    rig: RigConfig,
    views: list[list[Detection]],
    image_centers: list[np.ndarray] | None = None,
) -> Reconstruction:
    """Triangulate a target from N views with known camera poses.

    This is provided for the planned multi-station mode. `image_centers` must
    contain the world position of each camera; when omitted, the nominal stereo
    rig is used only for two views. It is intentionally explicit: a real
    multi-view system needs pan/tilt pose calibration and hand-eye calibration.
    """

    if image_centers is None:
        if len(views) != 2:
            raise ValueError("image_centers is required for more than two views")
        image_centers = [rig.left_center, rig.right_center]
    maps = [detection_dict(v) for v in views]
    ids = sorted(set.intersection(*(set(m) for m in maps)))
    if not ids:
        return Reconstruction([], np.empty((0, 3)), np.empty((0, 2)), np.empty((0, 2)))
    projections = [
        camera_projection_from_center(rig.camera.K, np.eye(3), np.asarray(center))
        for center in image_centers
    ]
    pts = np.vstack([triangulate_dlt(projections, np.vstack([m[i] for m in maps])) for i in ids])
    return Reconstruction(ids, pts, np.vstack([maps[0][i] for i in ids]), np.vstack([maps[-1][i] for i in ids]))


def nominal_center_map(target: TargetConfig, R_target: np.ndarray, t_target: np.ndarray) -> dict[int, np.ndarray]:
    return marker_centers_world(target, R_target, t_target)


def reproject_centers(rig: RigConfig, centers: dict[int, np.ndarray]) -> dict[int, dict[str, np.ndarray]]:
    out: dict[int, dict[str, np.ndarray]] = {}
    for mid, center in centers.items():
        left = project_points(center.reshape(1, 3), rig.camera.K, np.eye(3), -rig.left_center)[0]
        right = project_points(center.reshape(1, 3), rig.camera.K, np.eye(3), -rig.right_center)[0]
        out[int(mid)] = {"left": left, "right": right}
    return out
