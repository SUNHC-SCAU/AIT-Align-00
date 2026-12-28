"""Small JSON and HTML measurement report objects."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .alignment import AlignmentResult
from .reconstruction import Reconstruction


@dataclass
class MeasurementReport:
    alignment: AlignmentResult
    reconstruction: Reconstruction
    warnings: list[str]
    status: str | None = None

    def to_dict(self) -> dict:
        return {
            "alignment": {
                "R": self.alignment.R.tolist(),
                "t_m": self.alignment.t.tolist(),
                "translation_error_mm": self.alignment.translation_error_mm,
                "rotation_error_deg": self.alignment.rotation_error_deg,
                "residual_rms_mm": self.alignment.residual_rms_mm,
                "per_marker_residual_mm": {
                    str(k): v for k, v in self.alignment.per_marker_residual_mm.items()
                },
            },
            "markers": {
                str(mid): {
                    "xyz_m": xyz.tolist(),
                    "uv_left_px": uv_left.tolist(),
                    "uv_right_px": uv_right.tolist(),
                }
                for mid, xyz, uv_left, uv_right in zip(
                    self.reconstruction.marker_ids,
                    self.reconstruction.points_world,
                    self.reconstruction.points_left,
                    self.reconstruction.points_right,
                )
            },
            "warnings": self.warnings,
            "status": self.status
            or ("synthetic/benchmark" if any("synthetic" in w.lower() for w in self.warnings) else "measured"),
        }

    def save_json(self, path: Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")

    def to_html(self) -> str:
        payload = self.to_dict()
        rows = "".join(
            f"<tr><td>{mid}</td><td>{info['xyz_m'][0]:.5f}</td><td>{info['xyz_m'][1]:.5f}</td>"
            f"<td>{info['xyz_m'][2]:.5f}</td></tr>"
            for mid, info in payload["markers"].items()
        )
        return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>AIT-Align measurement</title>
<style>body{{font-family:system-ui,sans-serif;margin:2rem;max-width:900px}}
table{{border-collapse:collapse}}td,th{{border:1px solid #ccc;padding:.35rem .6rem}}</style></head>
<body><h1>AIT-Align measurement report</h1>
<p>status: {payload['status']}</p>
<p>translation error: {payload['alignment']['translation_error_mm']:.3f} mm; rotation error: {payload['alignment']['rotation_error_deg']:.3f} deg; residual RMS: {payload['alignment']['residual_rms_mm']:.3f} mm</p>
<h2>Warning</h2><p>{'; '.join(payload['warnings']) or 'none'}</p>
<h2>Markers</h2><table><tr><th>id</th><th>x (m)</th><th>y (m)</th><th>z (m)</th></tr>{rows}</table>
</body></html>"""
