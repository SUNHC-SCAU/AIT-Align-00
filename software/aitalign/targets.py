"""Coded optical targets: marker generation, target geometry, and detection."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

from .config import TargetConfig
from .geometry import apply_pose


@dataclass(frozen=True)
class Detection:
    marker_id: int
    corners: np.ndarray  # 4x2 pixels, TL -> TR -> BR -> BL
    center: np.ndarray  # 2 pixels


def projected_quad_center(corners: np.ndarray) -> np.ndarray:
    """Center of a projected square: intersection of its two diagonals.

    The arithmetic mean of the four image corners is biased under perspective;
    the projective image of the square center is the diagonal intersection.
    """

    pts = np.asarray(corners, dtype=np.float64).reshape(4, 2)
    p0, p1, p2, p3 = [np.array([x, y, 1.0]) for x, y in pts]
    line_a = np.cross(p0, p2)
    line_b = np.cross(p1, p3)
    center_h = np.cross(line_a, line_b)
    if abs(center_h[2]) < 1e-12:
        return pts.mean(axis=0)
    return center_h[:2] / center_h[2]


def get_dictionary(name: str = "DICT_4X4_50"):
    if not hasattr(cv2.aruco, name):
        raise ValueError(f"Unknown ArUco dictionary: {name}")
    return cv2.aruco.getPredefinedDictionary(getattr(cv2.aruco, name))


def marker_image(dictionary_name: str, marker_id: int, side_px: int = 180) -> np.ndarray:
    """Generate a single ArUco marker, grayscale, including its quiet border."""

    dictionary = get_dictionary(dictionary_name)
    image = cv2.aruco.generateImageMarker(dictionary, int(marker_id), int(side_px))
    if image is None:
        raise RuntimeError("OpenCV did not generate a marker image")
    return image


def marker_corners_local(marker_size_m: float) -> np.ndarray:
    s = marker_size_m / 2.0
    return np.array(
        [[-s, -s, 0.0], [s, -s, 0.0], [s, s, 0.0], [-s, s, 0.0]],
        dtype=np.float64,
    )


def marker_corners_world(
    target: TargetConfig, R_target: np.ndarray, t_target: np.ndarray
) -> dict[int, np.ndarray]:
    local_corners = marker_corners_local(target.marker_size_m)
    result: dict[int, np.ndarray] = {}
    for marker_id, center in zip(target.marker_ids, target.centers_m):
        corners = local_corners + np.asarray(center, dtype=np.float64).reshape(1, 3)
        result[int(marker_id)] = apply_pose(corners, R_target, t_target)
    return result


def marker_centers_world(
    target: TargetConfig, R_target: np.ndarray, t_target: np.ndarray
) -> dict[int, np.ndarray]:
    centers = apply_pose(target.centers_m, R_target, t_target)
    return {int(mid): c for mid, c in zip(target.marker_ids, centers)}


def detect_markers(
    image: np.ndarray,
    dictionary_name: str = "DICT_4X4_50",
    allowed_ids: tuple[int, ...] | None = None,
) -> list[Detection]:
    """Detect ArUco markers and return marker centers with subpixel refinement."""

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if image.ndim == 3 else image
    params = cv2.aruco.DetectorParameters()
    params.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
    params.adaptiveThreshWinSizeMax = 53
    detector = cv2.aruco.ArucoDetector(get_dictionary(dictionary_name), params)
    corners, ids, _ = detector.detectMarkers(gray)
    if ids is None or len(ids) == 0:
        return []
    result: list[Detection] = []
    for c, ident in zip(corners, ids.reshape(-1)):
        marker_id = int(ident)
        if allowed_ids is not None and marker_id not in allowed_ids:
            continue
        pts = np.asarray(c, dtype=np.float64).reshape(4, 2)
        result.append(Detection(marker_id=marker_id, corners=pts, center=projected_quad_center(pts)))
    result.sort(key=lambda d: d.marker_id)
    return result


def draw_detections(image: np.ndarray, detections: list[Detection]) -> np.ndarray:
    out = image.copy()
    for det in detections:
        pts = np.round(det.corners).astype(np.int32).reshape(-1, 1, 2)
        cv2.polylines(out, [pts], True, (0, 220, 0), 2)
        center = tuple(np.round(det.center).astype(int))
        cv2.circle(out, center, 4, (0, 0, 255), -1)
        cv2.putText(
            out,
            str(det.marker_id),
            (center[0] + 8, center[1] - 8),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 220, 0),
            2,
            cv2.LINE_AA,
        )
    return out


def detection_dict(detections: list[Detection]) -> dict[int, np.ndarray]:
    return {d.marker_id: d.center.copy() for d in detections}
