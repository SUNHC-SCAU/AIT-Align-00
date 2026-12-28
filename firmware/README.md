# Firmware — ESP32-S3 pan/tilt controller

Source: [`esp32/src/main.cpp`](esp32/src/main.cpp). Build configuration:
[`esp32/platformio.ini`](esp32/platformio.ini).

The controller is a **bench prototype**; it is not a safety-rated device.

## Functions

- two NEMA17 axes via TMC2209 STEP/DIR/EN;
- homing toward negative limit switches with a 12 s timeout;
- software limits: pan ±45°, tilt ±30°;
- BNO085 I²C orientation readback (hex quaternion);
- LED PWM, trigger pulse (v0.1 spare / v0.2 camera trigger);
- e-stop input (active low); hardware e-stop still required;
- JSON-lines serial protocol at 115200 baud.

## Serial protocol

Send one JSON object per line; responses are JSON lines.

| Command | Example | Response |
|---|---|---|
| home | `{"cmd":"home"}` | `{"ok":true,"homed":true}` |
| move | `{"cmd":"move","pan_deg":10,"tilt_deg":-5}` | `{"ok":true,"queued":true}` |
| status | `{"cmd":"status"}` | pan/tilt/homed/estop/led/imu_quat |
| trigger | `{"cmd":"trigger"}` | 10 µs pulse |
| led | `{"cmd":"led","pwm":128}` | 0–255 |
| estop | `{"cmd":"estop"}` | latches disable |
| clear_estop | `{"cmd":"clear_estop"}` | clears firmware latch |

The host-side simulator and serial wrapper are in
[`../../software/aitalign/control.py`](../../software/aitalign/control.py).
The protocol is tested with the simulator; the C++ source has not been
validated on a physical board or with a reference load.

## Build

```bash
pio run -d firmware/esp32
```

> Build status is tracked in
> [`../../docs/07_firmware_build.md`](../../docs/07_firmware_build.md).

## Safety notes

- Validate limit-switch polarity and homing direction **with motors
  disconnected** first.
- Start with the bench supply current limit; connect motors after checking
  TMC2209 Vref/heatsinking.
- The e-stop must physically interrupt motor 12 V; the GPIO readback is
  supplementary.
- No closed-loop encoder, no collision detection, no force limiting and no
  functional-safety certification in v0.1.
