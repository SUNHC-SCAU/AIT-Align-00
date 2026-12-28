"""Explicit, reproducible configuration for the AIT-Align v0.1 bench rig."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np


REPO_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class CameraModel:
    """Pinhole camera model (OpenCV convention: +x right, +y down, +z forward)."""

    K: np.ndarray
    dist: np.ndarray
    width: int
    height: int

    @property
    def fx(self) -> float:
        return float(self.K[0, 0])

    @property
    def fy(self) -> float:
        return float(self.K[1, 1])


@dataclass(frozen=True)
class RigConfig:
    """Stereo baseline rig; cameras look along +z with identity rotation."""

    camera: CameraModel
    left_center: np.ndarray
    right_center: np.ndarray

    @property
    def baseline_m(self) -> float:
        return float(np.linalg.norm(self.right_center - self.left_center))

    def camera_centers(self) -> tuple[np.ndarray, np.ndarray]:
        return self.left_center, self.right_center


@dataclass(frozen=True)
class TargetConfig:
    """A coded target plate. Marker centers are in the target local frame (m)."""

    dictionary_name: str = "DICT_4X4_50"
    marker_size_m: float = 0.060
    marker_ids: tuple[int, ...] = (0, 1, 2, 3, 4, 5)
    centers_m: np.ndarray = field(
        default_factory=lambda: np.array(
            [
                (-0.22, -0.12, 0.0),
                (0.00, -0.12, 0.0),
                (0.22, -0.12, 0.0),
                (-0.22, 0.12, 0.0),
                (0.00, 0.12, 0.0),
                (0.22, 0.12, 0.0),
            ],
            dtype=np.float64,
        )
    )


def default_camera(width: int = 1280, height: int = 800, focal_px: float = 1100.0) -> CameraModel:
    """Synthetic camera used by the CPU benchmark.

    It is intentionally specified rather than pulled from a webcam, so every
    validation run is deterministic and independent of local hardware.
    """

    K = np.array(
        [[focal_px, 0.0, width / 2.0], [0.0, focal_px, height / 2.0], [0.0, 0.0, 1.0]],
        dtype=np.float64,
    )
    dist = np.zeros(5, dtype=np.float64)
    return CameraModel(K=K, dist=dist, width=width, height=height)


def default_rig() -> RigConfig:
    """300 mm stereo baseline, both cameras pointing at the target plate."""

    return RigConfig(
        camera=default_camera(),
        left_center=np.array([-0.15, 0.0, 0.0], dtype=np.float64),
        right_center=np.array([0.15, 0.0, 0.0], dtype=np.float64),
    )


def default_target() -> TargetConfig:
    return TargetConfig()


def default_target_pose() -> tuple[np.ndarray, np.ndarray]:
    """Nominal target pose: target origin is 1.0 m in front of the rig."""

    return np.eye(3, dtype=np.float64), np.array([0.0, 0.0, 1.0], dtype=np.float64)
