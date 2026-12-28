# 07 — Firmware build status

## Current status

The firmware is provided as an **ESP32-S3 Arduino/PlatformIO design artifact**
and has not been compiled or run on hardware in this repository.

## Simulator coverage

- The JSON-lines serial protocol and soft limits are exercised by the host-side
  `SimGimbal` test (`software/tests/test_control.py`).
- The intended GPIO mapping is documented in `electronics/README.md` and
  `firmware/README.md`; it must be checked against the exact ESP32-S3 board.

## Pending hardware checks

- compilation against the current Espressif Arduino core and the listed
  libraries;
- I²C/BNO085 behavior, analogWrite/LED behavior, stepper current/microstep
  configuration;
- limit-switch polarity/homing direction, e-stop GPIO readback;
- any motor movement, current draw or thermal behavior.

## To finish

On a machine with the ESP32 toolchain:

```bash
cd firmware/esp32
pio run
```

Record the resulting build log and, only after a bench current-limit review,
test with motors disconnected first. Keep the hardware e-stop in the motor
rail; firmware is not the safety authority.
