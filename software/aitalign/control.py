"""Host-side serial protocol and a deterministic pan-tilt simulator."""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field


@dataclass
class GimbalState:
    pan_deg: float = 0.0
    tilt_deg: float = 0.0
    homed: bool = False
    estop: bool = False
    led_pwm: int = 0
    imu_quat: list[float] = field(default_factory=lambda: [1.0, 0.0, 0.0, 0.0])


class SimGimbal:
    """Serial-protocol-compatible controller used by tests and dry runs."""

    def __init__(self, pan_limits=(-45.0, 45.0), tilt_limits=(-30.0, 30.0)):
        self.pan_limits = pan_limits
        self.tilt_limits = tilt_limits
        self.state = GimbalState()
        self._pending_pan = 0.0
        self._pending_tilt = 0.0

    def handle(self, command: dict) -> dict:
        cmd = command.get("cmd")
        if self.state.estop:
            return {"ok": False, "error": "estop_active", **self.status()}
        if cmd == "home":
            self.state.pan_deg = 0.0
            self.state.tilt_deg = 0.0
            self._pending_pan = self._pending_tilt = 0.0
            self.state.homed = True
            return {"ok": True, **self.status()}
        if cmd == "move":
            pan = float(command.get("pan_deg", self.state.pan_deg))
            tilt = float(command.get("tilt_deg", self.state.tilt_deg))
            self._pending_pan = min(max(pan, self.pan_limits[0]), self.pan_limits[1])
            self._pending_tilt = min(max(tilt, self.tilt_limits[0]), self.tilt_limits[1])
            return {"ok": True, "queued": {"pan_deg": self._pending_pan, "tilt_deg": self._pending_tilt}}
        if cmd == "trigger":
            return {"ok": True, "trigger": "pulse_10us", "count": 1}
        if cmd == "led":
            self.state.led_pwm = max(0, min(255, int(command.get("pwm", 0))))
            return {"ok": True, **self.status()}
        if cmd == "status":
            return {"ok": True, **self.status()}
        if cmd == "estop":
            self.state.estop = True
            return {"ok": True, "estop": True}
        if cmd == "clear_estop":
            self.state.estop = False
            return {"ok": True, "estop": False}
        return {"ok": False, "error": f"unknown_cmd:{cmd}"}

    def step(self, dt: float = 0.02) -> None:
        """Move at most 60 deg/s toward the pending target."""

        max_step = 60.0 * dt
        for attr, pending in [("pan_deg", self._pending_pan), ("tilt_deg", self._pending_tilt)]:
            current = getattr(self.state, attr)
            delta = pending - current
            if abs(delta) <= max_step:
                setattr(self.state, attr, pending)
            else:
                setattr(self.state, attr, current + math.copysign(max_step, delta))

    def status(self) -> dict:
        return {
            "pan_deg": self.state.pan_deg,
            "tilt_deg": self.state.tilt_deg,
            "homed": self.state.homed,
            "estop": self.state.estop,
            "led_pwm": self.state.led_pwm,
            "imu_quat": self.state.imu_quat,
        }

    def handle_json(self, line: str) -> str:
        return json.dumps(self.handle(json.loads(line)), ensure_ascii=False)


class SerialGimbal:
    """Thin pyserial wrapper; pyserial is an optional hardware dependency."""

    def __init__(self, port: str, baudrate: int = 115200, timeout: float = 0.5):
        import serial  # imported lazily so CPU-only users do not need pyserial

        self._serial = serial.Serial(port, baudrate=baudrate, timeout=timeout)

    def send(self, command: dict) -> dict:
        self._serial.write((json.dumps(command) + "\n").encode("utf-8"))
        line = self._serial.readline().decode("utf-8", errors="replace").strip()
        return json.loads(line) if line else {"ok": False, "error": "no_response"}

    def close(self) -> None:
        self._serial.close()
