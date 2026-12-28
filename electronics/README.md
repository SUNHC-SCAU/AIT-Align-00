# Electronics — AIT-Align v0.1

This is a **block-level bench design** for the v0.1 prototype. It uses
off-the-shelf modules and a perfboard/carrier harness.

![System architecture](schematic/system_architecture.png)

![Power budget](schematic/power_budget.png)

## Power and safety

- **12 V / 8 A** bench supply → 10 A fuse → **always-on 12 V bus**.
- Always-on bus: 5 V/5 A buck for Raspberry Pi 5, LED bars (PWM via MOSFET).
- Motor branch: **normally closed e-stop** in series → TMC2209 VM/NEMA17.
  Pi 5, cameras and session logging stay powered if the e-stop is pressed.
- E-stop auxiliary contact goes to ESP32 GPIO 8 (active low, pull-up). Firmware
  also reads it, but **hardware must be the safety authority**.
- Common ground; no mains on the low-voltage board; bench supply current limit
  during first power-up.
- Estimate: Pi 5 25 W peak; cameras 2×2 W; TMC/NEMA pair ~29 W; LED bars 10 W;
  ESP32/IMU <1 W; the 12 V 8 A supply gives margin.

## Pin map (ESP32-S3-DevKitC-1)

| Function | GPIO | Notes |
|---|---:|---|
| Yaw STEP | 4 | TMC2209 STEP |
| Yaw DIR | 5 | TMC2209 DIR |
| Yaw EN | 6 | Active low |
| Tilt STEP | 7 | TMC2209 STEP |
| Tilt DIR | 15 | TMC2209 DIR |
| Tilt EN | 16 | Active low |
| Yaw limit | 17 | Pull-up, active low |
| Tilt limit | 18 | Pull-up, active low |
| E-stop sense | 8 | Pull-up, active low |
| Trigger | 9 | 3.3 V pulse; v0.1 spare / v0.2 camera trigger |
| LED PWM | 10 | MOSFET gate |
| IMU SDA | 1 | Explicit I²C, BNO085 |
| IMU SCL | 2 | Explicit I²C, BNO085 |
| Pi ↔ ESP32 | USB CDC | 115200 baud, JSON lines |

> Verify the ESP32-S3 board pinout and conflict-free pin use before power-up.
> GPIO numbers above are the firmware's intended mapping.

## Motion and camera interface

- 2× TMC2209 in standalone STEP/DIR mode, 1/16 microstepping assumed by
  firmware (`STEPS_PER_DEG = 200 × 16 / 360`). Confirm the module microstep
  strapping and update firmware if a different setting is used.
- Motor current target: start low (~0.8–1.2 A RMS) on a current-limited supply;
  set TMC2209 Vref per module/datasheet; add heatsinks.
- v0.1 cameras are two UVC global-shutter OV9281 modules at 1280×800. Capture is
  software-coordinated for static AIT targets.
- v0.2 plan: triggered global-shutter cameras with an opto-isolated trigger
  input; ESP32 GPIO 9 is reserved. Do not connect a 3.3 V GPIO directly to a
  camera trigger input without checking its electrical spec.

## Connectors and harness (planned)

| Connector | Signal | Suggested wire |
|---|---|---|
| XT60/DC5521 | 12 V input | 18 AWG |
| JST-XH 4-pin | Yaw NEMA17 | 22 AWG |
| JST-XH 4-pin | Tilt NEMA17 | 22 AWG |
| JST-XH 2-pin | Yaw/tilt limit | 24 AWG signal |
| 2-pin | E-stop motor rail | 18 AWG; NC + aux contact separate |
| USB-C | Pi 5 power (from 5 V buck) | official/quality cable |
| USB 3 | cameras and ESP32 | short shielded cable |
| 2-pin | LED bar | 20 AWG; MOSFET low side |

## BOM

See [`../hardware/BOM.csv`](../hardware/BOM.csv) and
[`../hardware/BOM.md`](../hardware/BOM.md). Approximate bench budget is
**~3.4k RMB** (excluding labour, shipping and calibration services).

## Known limitations / next electronics work

- No custom carrier PCB; v0.1 uses breakouts/perfboard.
- No load-cell/force sensing, encoder feedback or closed-loop motor control.
- No camera hardware trigger, no calibrated sensor time sync.
- No EMI/EMC, surge/ESD, thermal or enclosure IP testing.
- 12 V and 5 V/3.3 V grounds, connector current ratings and fusing must be
  reviewed by a second engineer before power-up.
