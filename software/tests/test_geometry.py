import numpy as np

from aitalign.config import default_rig
from aitalign.geometry import (
    camera_projection_from_center,
    project_points,
    rigid_transform,
    rotation_error_deg,
    rotation_matrix,
    triangulate_stereo,
)


def test_projection_and_stereo_triangulation_roundtrip():
    rig = default_rig()
    points = np.array([[0.1, -0.05, 1.0], [-0.2, 0.1, 0.95], [0.0, 0.0, 1.1]])
    P_left = camera_projection_from_center(rig.camera.K, np.eye(3), rig.left_center)
    P_right = camera_projection_from_center(rig.camera.K, np.eye(3), rig.right_center)
    left = project_points(points, rig.camera.K, np.eye(3), -rig.left_center)
    right = project_points(points, rig.camera.K, np.eye(3), -rig.right_center)
    recon = triangulate_stereo(P_left, P_right, left, right)
    np.testing.assert_allclose(recon, points, atol=1e-9)


def test_kabsch_recovers_rigid_transform_and_rotation_error():
    rng = np.random.default_rng(3)
    src = rng.normal(size=(8, 3))
    R_true = rotation_matrix(12, -8, 25)
    t_true = np.array([0.2, -0.1, 1.0])
    dst = src @ R_true.T + t_true
    R_est, t_est = rigid_transform(src, dst)
    np.testing.assert_allclose(R_est, R_true, atol=1e-10)
    np.testing.assert_allclose(t_est, t_true, atol=1e-10)
    assert rotation_error_deg(R_est, R_true) < 1e-7
