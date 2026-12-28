#!/usr/bin/env python3
"""Create block-level power/control diagrams for the v0.1 bench prototype."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "electronics" / "schematic"


def box(ax, x, y, w, h, title, subtitle="", fc="#eef4fa", ec="#2f5f8f"):
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                           linewidth=1.4, edgecolor=ec, facecolor=fc)
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h * 0.62, title, ha="center", va="center", fontsize=10, weight="bold")
    if subtitle:
        ax.text(x + w / 2, y + h * 0.28, subtitle, ha="center", va="center", fontsize=7.5, color="#333333")


def arrow(ax, start, end, color="#333333", style="-|>", lw=1.2, ls="-"):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle=style, mutation_scale=12,
                                 linewidth=lw, color=color, linestyle=ls,
                                 connectionstyle="arc3,rad=0.0"))


def system_diagram():
    fig, ax = plt.subplots(figsize=(13, 7.2))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 7.2)
    ax.axis("off")
    ax.set_title("AIT-Align v0.1 — power, compute and control architecture", fontsize=15, weight="bold")

    box(ax, 0.25, 5.65, 2.15, 0.9, "12 V / 8 A PSU", "mains input, fused", fc="#fdf1e6", ec="#b5651d")
    box(ax, 2.75, 5.65, 1.95, 0.9, "Fuse 10 A", "slow-blow; always-on 12 V", fc="#fdf1e6", ec="#b5651d")
    box(ax, 5.05, 5.65, 1.75, 0.9, "12 V bus", "ALWAYS-ON: Pi / LED / E-stop")
    arrow(ax, (2.4, 6.1), (2.75, 6.1))
    arrow(ax, (4.7, 6.1), (5.05, 6.1))

    box(ax, 5.05, 4.25, 2.15, 0.9, "Buck 5 V / 5 A", "Pi 5 input only", fc="#eaf4ea", ec="#3a7d44")
    arrow(ax, (6.2, 5.65), (6.2, 5.15))
    box(ax, 4.95, 3.35, 1.95, 0.7, "E-stop (NC)", "cuts motor 12 V only", fc="#fce8e8", ec="#a33")
    box(ax, 7.75, 4.25, 2.25, 0.9, "Raspberry Pi 5", "Python / cameras / report", fc="#eaf4ea", ec="#3a7d44")
    arrow(ax, (7.2, 4.7), (7.75, 4.7))
    box(ax, 10.35, 4.75, 2.25, 0.85, "USB cameras ×2", "OV9281, 1280×800")
    arrow(ax, (10.0, 4.7), (10.35, 5.15))
    box(ax, 10.35, 3.55, 2.25, 0.85, "USB serial link", "Pi ↔ ESP32, 115200")
    arrow(ax, (10.0, 4.25), (10.35, 4.0), color="#3a7d44")

    box(ax, 7.35, 2.45, 2.5, 1.0, "ESP32-S3", "homing / move / trigger / safety")
    arrow(ax, (10.35, 4.0), (9.85, 3.05), color="#3a7d44")

    box(ax, 10.55, 2.45, 2.0, 0.75, "BNO085 IMU", "I²C, bar orientation")
    arrow(ax, (9.85, 2.95), (10.55, 2.8), color="#3a7d44")
    box(ax, 10.55, 1.35, 2.0, 0.75, "Limit switches ×2", "pull-up, active low")
    arrow(ax, (9.85, 2.55), (10.55, 1.75), color="#3a7d44")
    box(ax, 10.55, 0.25, 2.0, 0.75, "Trigger outputs", "spare on v0.1; camera trigger v0.2")
    arrow(ax, (9.85, 2.45), (10.55, 0.65), color="#3a7d44", ls="--")

    box(ax, 4.55, 2.45, 2.1, 0.9, "TMC2209 yaw", "STEP / DIR / EN", fc="#fff5e6", ec="#9a5a00")
    box(ax, 4.55, 1.15, 2.1, 0.9, "TMC2209 tilt", "STEP / DIR / EN", fc="#fff5e6", ec="#9a5a00")
    box(ax, 1.85, 2.2, 2.15, 0.85, "NEMA17 yaw", "pan, 1/16 microstep", fc="#fff5e6", ec="#9a5a00")
    box(ax, 1.85, 1.0, 2.15, 0.85, "NEMA17 tilt", "pitch, 1/16 microstep", fc="#fff5e6", ec="#9a5a00")
    arrow(ax, (7.35, 2.95), (6.65, 2.9), color="#9a5a00")
    arrow(ax, (7.35, 2.65), (6.65, 1.65), color="#9a5a00")
    arrow(ax, (4.55, 2.95), (4.0, 2.65), color="#9a5a00")
    arrow(ax, (4.55, 1.55), (4.0, 1.45), color="#9a5a00")
    arrow(ax, (5.05, 5.65), (5.05, 4.05), color="#b5651d", lw=1.6)
    arrow(ax, (5.05, 3.35), (4.55, 3.35), color="#b5651d", lw=1.6)
    arrow(ax, (5.05, 3.35), (5.05, 2.05), color="#b5651d", lw=1.6)

    box(ax, 0.25, 3.35, 2.05, 0.9, "LED bars ×2", "12 V + MOSFET PWM", fc="#f4ecfa", ec="#6a4c93")
    arrow(ax, (5.05, 5.65), (2.3, 3.35), color="#b5651d", lw=1.0, ls="--")
    box(ax, 2.55, 0.3, 2.25, 0.7, "E-stop input", "read by ESP32; hardware cuts motor power", fc="#fce8e8", ec="#a33")
    arrow(ax, (4.8, 0.65), (7.35, 2.45), color="#a33", ls="--")

    ax.text(12.55, 6.25, "Metrology head\n(ground support equipment)",
            ha="right", va="top", fontsize=8, color="#555555")
    ax.text(0.25, 0.12, "Note: Pi 5 and ESP32 share a common ground. The hardware e-stop cuts motor 12 V only; Pi 5 and cameras remain powered for logging. Firmware is not a safety device.",
            fontsize=7.5, color="#555555")
    fig.tight_layout()
    fig.savefig(OUT / "system_architecture.png", dpi=180)
    fig.savefig(OUT / "system_architecture.svg")
    plt.close(fig)


def power_diagram():
    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5.5)
    ax.axis("off")
    ax.set_title("AIT-Align v0.1 — power budget and protection", fontsize=15, weight="bold")
    box(ax, 0.2, 3.8, 2.2, 1.0, "12 V / 8 A", "recommended supply", fc="#fdf1e6", ec="#b5651d")
    box(ax, 2.9, 3.8, 1.9, 1.0, "Fuse 10 A", "slow-blow", fc="#fdf1e6", ec="#b5651d")
    box(ax, 5.2, 3.8, 2.1, 1.0, "12 V bus", "ALWAYS-ON; Pi/LED", fc="#fff5e6", ec="#9a5a00")
    box(ax, 7.8, 3.8, 1.7, 1.0, "E-stop (NC)", "motor rail only", fc="#fce8e8", ec="#a33")
    box(ax, 9.85, 3.8, 1.9, 1.0, "Motor rail", "TMC / NEMA17", fc="#fff5e6", ec="#9a5a00")
    arrow(ax, (2.4, 4.3), (2.9, 4.3))
    arrow(ax, (4.8, 4.3), (5.2, 4.3))
    arrow(ax, (7.3, 4.3), (7.8, 4.3))
    arrow(ax, (9.5, 4.3), (9.85, 4.3))

    box(ax, 4.2, 1.2, 2.3, 0.9, "Buck 5 V / 5 A", ">=25 W for Pi 5", fc="#eaf4ea", ec="#3a7d44")
    box(ax, 7.3, 1.2, 2.0, 0.9, "Raspberry Pi 5", "5 V, up to 5 A")
    box(ax, 10.0, 1.2, 1.7, 0.9, "Cameras ×2", "USB, 5 V")
    arrow(ax, (6.25, 3.8), (6.25, 2.1), color="#b5651d")
    arrow(ax, (6.5, 1.65), (7.3, 1.65))
    arrow(ax, (9.3, 1.65), (10.0, 1.65))
    ax.text(0.3, 2.7, "Power budget (estimate)\n12 V rail: 2×TMC + 2×NEMA17 1.2 A RMS\nLED bars 2×5 W; margin for peak current\n5 V rail: Pi 5 25 W peak, cameras 2×2 W\n3.3 V: ESP32 + BNO085 + logic",
            fontsize=9, va="top")
    ax.text(0.3, 0.35, "Required before power-up: fuse, reverse-polarity protection, common-ground check, current limit on TMC2209, and a bench supply current limit.",
            fontsize=7.5, color="#555555")
    fig.tight_layout()
    fig.savefig(OUT / "power_budget.png", dpi=180)
    fig.savefig(OUT / "power_budget.svg")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    system_diagram()
    power_diagram()
    print("wrote system_architecture and power_budget diagrams")
