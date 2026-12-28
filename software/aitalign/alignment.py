"""Rigid alignment of a measured target to its nominal target frame."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .config import TargetConfig
from .geometry import rigid_transform, rotation_error_deg, rms


@dataclass
class AlignmentResult:
    R: np.ndarray
    t: np.ndarray
    translation_error_mm: float
    rotation_error_deg: float
    residual_rms_mm: float
    per_marker_residual_mm: dict[int, float] = field(default_factory=dict)


def align_to_nominal(
    nominal_local: np.ndarray,
    measured_world: np.ndarray,
    *,
    R_gt: np.ndarray | None = None,
    t_gt: np.ndarray | None = None,
) -> AlignmentResult:
    """Fit nominal target points to measurements and report 6-DoF errors.

    `nominal_local` and `measured_world` must be corresponding Nx3 arrays.
    If ground truth is given, translation/rotation errors are absolute errors;
    otherwise errors are reported relative to nominal zero pose.
    """

    nominal_local = np.asarray(nominal_local, dtype=np.float64).reshape(-1, 3)
    measured_world = np.asarray(measured_world, dtype=np.float64).reshape(-1, 3)
    R, t = rigid_transform(nominal_local, measured_world)
    residuals = measured_world - ((nominal_local @ R.T) + t)
    per_marker = {i: float(np.linalg.norm(r) * 1000.0) for i, r in enumerate(residuals)}
    if R_gt is None:
        R_gt = np.eye(3, dtype=np.float64)
    if t_gt is None:
        t_gt = np.zeros(3, dtype=np.float64)
    trans_err = float(np.linalg.norm(t - np.asarray(t_gt).reshape(3)) * 1000.0)
    rot_err = rotation_error_deg(R, np.asarray(R_gt))
    return AlignmentResult(
        R=R,
        t=t,
        translation_error_mm=trans_err,
        rotation_error_deg=rot_err,
        residual_rms_mm=rms(per_marker.values()),
        per_marker_residual_mm=per_marker,
    )


def measure_center_errors(
    measured: dict[int, np.ndarray],
    ground_truth: dict[int, np.ndarray],
) -> dict[int, float]:
    ids = sorted(set(measured) & set(ground_truth))
    return {i: float(np.linalg.norm(measured[i] - ground_truth[i]) * 1000.0) for i in ids}


def alignment_for_dicts(
    target: TargetConfig,
    measured: dict[int, np.ndarray],
    R_gt: np.ndarray,
    t_gt: np.ndarray,
) -> tuple[AlignmentResult, dict[int, float]]:
    ids = sorted(measured)
    # IDs are 0..N-1 in the v0.1 layout; this mapping is made explicit.
    id_to_index = {marker_id: idx for idx, marker_id in enumerate(target.marker_ids)}
    nominal = np.vstack([target.centers_m[id_to_index[i]] for i in ids])
    measured_array = np.vstack([measured[i] for i in ids])
    result = align_to_nominal(nominal, measured_array, R_gt=R_gt, t_gt=t_gt)
    from .reconstruction import nominal_center_map

    gt = nominal_center_map(target, R_gt, t_gt)
    center_errors = measure_center_errors(measured, gt)
    return result, center_errors
