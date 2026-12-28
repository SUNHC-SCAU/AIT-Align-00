"""Command line interface for AIT-Align."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import __version__
from .benchmark import run_all
from .calibration import save_calibration, synthetic_calibration_benchmark
from .config import REPO_ROOT
from .demo import run_demo


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="aitalign", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("demo", help="render and measure one synthetic stereo pair")
    p.add_argument("--out", type=Path, default=REPO_ROOT / "results")
    p = sub.add_parser("benchmark", help="run CPU Monte Carlo + synthetic image benchmarks")
    p.add_argument("--out", type=Path, default=REPO_ROOT / "results")
    p.add_argument("--save-images", action="store_true")
    p = sub.add_parser("calibrate", help="run synthetic checkerboard calibration")
    p.add_argument("--out", type=Path, default=REPO_ROOT / "results" / "calibration.json")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "demo":
        payload = run_demo(args.out)
        print(json.dumps(payload["alignment"], indent=2))
        return 0
    if args.command == "benchmark":
        summary = run_all(args.out, save_images=args.save_images)
        print(json.dumps(summary, indent=2))
        return 0
    if args.command == "calibrate":
        result, _ = synthetic_calibration_benchmark()
        save_calibration(result, args.out)
        print(f"wrote {args.out}; RMS={result['rms_reprojection_px']:.3f} px")
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
