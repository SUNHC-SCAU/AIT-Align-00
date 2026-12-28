import numpy as np

from aitalign.alignment import alignment_for_dicts
from aitalign.config import default_rig, default_target, default_target_pose
from aitalign.reconstruction import reconstruct_from_images
from aitalign.render import render_pair


def test_synthetic_stereo_end_to_end():
    rig = default_rig()
    target = default_target()
    R_gt, t_gt = default_target_pose()
    pair = render_pair(rig, target, R_gt, t_gt, seed=5)
    rec, left_det, right_det = reconstruct_from_images(rig, target, pair["left"], pair["right"])
    assert len(left_det) == len(target.marker_ids)
    assert len(right_det) == len(target.marker_ids)
    assert rec.marker_ids == list(target.marker_ids)
    alignment, center_errors = alignment_for_dicts(target, rec.as_dict(), R_gt, t_gt)
    # Detection-centre bias from finite marker pixels is visible in this
    # synthetic end-to-end test.
    assert alignment.translation_error_mm < 2.0
    assert alignment.rotation_error_deg < 0.5
    assert max(center_errors.values()) < 3.0
