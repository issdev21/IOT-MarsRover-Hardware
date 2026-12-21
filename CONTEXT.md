# Project Context — IoT Final Project: Mars Rover & Autonomous Ingenuity Drone

## 1. Project Goal & Course Deadlines
* **Concept (Approved by Assistant):** A Blynk-controlled **Mars Rover** (with 2-axis Pan/Tilt Mastcam-Z vision and mission telemetry; extra external environmental sensors scoped out to protect deadline) paired with a retrofitted **Ingenuity-style mini-drone** that performs a **100% autonomous, smooth, low-sway flight** from a starting marker to a **pinpoint soft landing** on the stationary Rover's helipad.
* **Submission Deadline:** **6 December 2026, 23:59 WIB**
* **Presentation Period:** **7–12 December 2026**
* **Key Course Requirements** (from `Rules/Ketentuan Proyek Akhir IoT 2026 (1).docx`):
  * ESP32 programmed in **C/C++ (Arduino framework)**.
  * Must use **FreeRTOS** (Modules 1–5: Intro, Task Management, Memory & Queue, Deadlock & Synchronization, Software Timer & Hardware Interrupt).
  * Must communicate with **at least 1 other device** using IoT modules (Modules 6–10: BLE, MQTT/HTTP/WiFi, Power Management, Blynk & Node-RED, ESP32 Mesh).
  * Must apply **at least 6 practicum modules** total.
  * Only practicum libraries allowed unless extra libraries are confirmed with the assistant.
  * Deliverables: Public GitHub repo (`IOT[NoKelompok]-JudulProyek`), regular commits from all members (no force push), PDF report, source code (`.ino` / PlatformIO), `README.md` (`Introduction`, `Implementation`, `Testing and Evaluation`, `Conclusion`, `References`), real hardware photos, and live physical demo.

---

## 2. Key Workspace Files
* `ROVER_SOFTWARE_AND_ELECTRONICS_GUIDE.md` — Active step-by-step electronics wiring, PlatformIO (`pio`) upload, Blynk RC dashboard, and live progress tracker (`~85%` Rover Electronics & Software complete).
* `IOT8-MarsRover-Ingenuity/` — Live cloned firmware repository (`https://github.com/issdev21/IOT8-MarsRover-Ingenuity`) containing all 4 ESP32 node firmwares (`Rover_ESP32_1_Drive_Blynk`, `Rover_ESP32_2_IR_Homing`, `Rover_ESP32_CAM_Mastcam`, `Drone_ESP32_C3_FCU`), bench tests (`IR_Calibration_Test`, `Rover_Motor_Servo_Test`), and our verified multi-env `platformio.ini` + `pio_src/` wrappers.
* `MarsRover_Rev3_Assembly_Manual.pdf` — 16-page visual LEGO-style Rev 3 assembly manual (synced to 14 Dec `MarsRover_Rev3.f3d` with single-piece integrated steering top caps, 2-axis 4-bearing differential bar, and `40 × 44 × 112 mm` Front-Right PVC mast column).
* `rover_design.md` — Full CAD-ready master specification of the Mars Rover (Micro Sawppy Beta 3-inspired rocker-bogie, 4-corner `SG90` steering, `623ZZ` bearings, 2-piece `160 × 240 × 70 mm` chassis, `20 mm` raised floating helipad, Pan/Tilt Mastcam-Z, 2S 18650 + dual `LM2596` power tree, and 2-ESP32 pinouts).
* `landing_mechanism.md` — Full locked specification of the autonomous landing system (flight profile, 1 kHz Goertzel IR homing, S-curve / slew-rate / PD-brake controls, FreeRTOS task mapping, edge cases, verification checklist).
* `CAD/Exports/MarsRover_Rev3.f3d` & `.step` — **Active Rev 3 CAD assembly** (color-coded: Brown = `3 mm` PVC Foam Board, Teal/Blue = 3D-printed bolt/bearing reinforcement plates & flat-sheet helipad hinge leaves, Grey = 3D-printed mechanical parts & required M3/M2 screws, Red = hot-glue/Velcro contact zones).
* `CAD/PrintFiles_Rev3/` — Ready-to-print Prusa MINI PETG `.stl` & `.gcode` files (`27` unique files → `36` pieces, `45h 34m`, `546.9 g` IndoCart PETG Basic) + `PRINT_GUIDE.md` & verified slicer profiles.
* `CAD/MarsRoverBuilder/MarsRoverBuilder.py` — Original Rev 2 Fusion 360 Python generator script (Rev 3 hybrid edits were applied live via Fusion 360 MCP).
* `Drone/FCU Program Merged ESP C3 (dexter - dexter123).bin` & `Drone/Guidebook Technoskill 2.0 PIPTEK IME 2026.pdf` — Technoskill 2.0 mini-drone reference files.
* `Archive/` — Preserved Rev 2 CAD exports, Rev 2 print files, and original `Rev3.rar` archive.
* **Google Sheet BOM (`Finpro goods`):** `https://docs.google.com/spreadsheets/d/1azyIAGLG3SGdZP0WRUEVOoc5i0QZz8c40Em5n_5_FKQ/edit` (account `qoisismail2@gmail.com`; 30 items with `Available / Ordered / Not Available` dropdown).
* `Rules/Ketentuan Proyek Akhir IoT 2026 (1).docx` — Official final project rules & deliverables.
* `Drone/Guidebook Technoskill 2.0 PIPTEK IME 2026.pdf` — Hardware specs & pinout of the Technoskill 2.0 mini-drone.
* `Materials and assignment/Modules/1..10/` — Practicum modules (TP, CS1, CS2) covering FreeRTOS & IoT protocols.

---

## 3. Locked Hardware & Mechanical Specifications

### Boards Already Owned
* `ESP32 Super Mini C3` — Drone Flight Controller Unit (FCU)
* `ESP32-CAM` — Dedicated to Rover Mastcam-Z live vision (WiFi MJPEG stream)
* Multiple `Basic ESP32` boards — Rover Main Controller & Landing Pad IR Homing / Comms

### Rover & Helipad Geometry *(Full CAD specs in `rover_design.md`)*
* **Rover Main Body (Rev 3 Hybrid — `3 mm` PVC Foam Board):** Simple hollow **`160 × 240 × 70 mm`** box cut from `3 mm` PVC Foam Board (lightweight, easy to cut with a cutter, bonded with super glue + hot-glue fillets & corner gussets), `45 mm` ground clearance. All internal cradles/standoffs and the separate front battery hatch were removed—front roof is a single flat deck, and electronics + `2S 18650 (7.4 V)` battery pack mount directly on the flat floor with Velcro/foam tape (accessed by flipping up the hinged helipad).
* **3D-Printed Reinforcements (`11_Cardboard_Reinforcement_Plates_PRINT`):** Bolt-on `Rocker_Pivot_Boss_Plate_L/R` (dual-`623ZZ` bearing pockets), `Diff_Pivot_Backing_Plate`, and flat-sheet `Helipad_Upper_Hinge_Leaf_L/R` prevent bolts/bearings from crushing the PVC foam board (`11d/11e/11g` backing plates optional if hot-gluing directly to PVC board).
* **Suspension & Drive (Micro Sawppy Beta 3-inspired, 3D-Printed PETG):** 6WD via **6× Yellow TT motors** (3L + 3R parallel on `1× L298N`, `200–500 Hz` PWM), **Rocker-Bogie** (2-wheel bogie in front, single-piece rocker in rear) with **mechanical differential bar** (`M3` tie-rods), **4-corner `SG90` steering** (`FL, FR, RL, RR` with mechanical trim disc + screw-down brackets), and **20× `623ZZ` bearings** (inverted-bearing C-brackets).
* **Power Tree:** `2S 18650 (7.4 V)` → `L298N` directly + **`LM2596` Buck #1 (5.0 V)** for `6× SG90` servos + **`LM2596` Buck #2 (5.0 V)** for `2× Basic ESP32` + `ESP32-CAM` (common GND).
* **Compute Split (2× Basic ESP32 + ESP32-CAM):** `ESP32 #1` = Drive, Steering, Mastcam-Z Pan/Tilt (`ledcWrite` 50 Hz), Blynk RC; `ESP32 #2` = 4× IR ADC1 Goertzel Homing, Touchdown ISR, Drone Comms (UART link between ESP32 #1 & #2). *Extra environmental sensors dropped to protect deadline; still covers 7 practicum modules (Modules 1–5, 7, 9).*
* **Helipad Deck (`3 mm` PVC Foam Board):** 100% flat **`200 × 200 mm`** landing plate **raised `20 mm`** above chassis roof (`~139 mm` total height above floor) to clear the differential bar, rear steering servos, and touchdown switch; overhangs **2 cm left, 2 cm right, and 6 cm rear** (14 cm / 70% supported on body). Pivots on 3D-printed bolt-on/glue-on `Helipad_Upper_Hinge_Leaf_L/R`.
* **Front Bay & Mastcam-Z:** `10 × 16 cm` exposed front bay; **15 cm tall Pan/Tilt Mastcam-Z** mounted at Front-Right `(+55, +95, +70)` — hollow `~120 mm` mast column made from `3 mm` PVC foam board (or `Ø20 mm` PVC pipe), topped with 3D-printed `10b` Pan Turret and `10c`/`10d` `ESP32-CAM` head (`2× SG90`).
* **Clearances:** ±5.0 cm landing leg margin on the 20 × 20 cm pad; `27 cm` wheel track keeps steering wheels clear of chassis and helipad at `±45°`; ~12.8 cm centered prop-tip clearance to the mast.

### Drone Specs & Retrofit (~2.8 g Added Payload)
* **Base Drone (Technoskill 2.0):** `17.5 cm` tip-to-tip, `10 cm` leg spacing, 4× DC Coreless 720 motors, 65 mm props, custom AO4300 MOSFET driver, 1S 3.7 V Li-Po (GPIO 0 voltage divider), `GY-521 MPU6050` on I²C (GPIO 8/9), motor PWM on GPIO 3–6. Target all-up weight **≤ 60–65 g** (absolute MTOW ~70 g).
* **Added Sensors on Drone:**
  * `VL53L0X` ToF (~1.5 g, shared I²C bus with MPU6050, ~30 Hz continuous mode) for altitude hold & soft descent (update deck step-change reference to `~14 cm`).
  * `1× 940 nm IR LED` (`TSAL6400` preferred, wide-angle) + `2N2222`/`S8050` NPN booster (`33 Ω` + `1 kΩ` from `VBAT`, < 1.0 g total) on bottom center, driven by 1 GPIO PWM at **1 kHz, 50% duty cycle** (~75–85 mA peak).

### Rover Landing Pad Sensors
* `4× Black-Lens 940 nm IR Photodiodes` (`Front, Back, Left, Right` — bare 2-leg 5 mm photodiodes, NOT FC-51) mounted **flat, straight up, flush** at the 4 outer edges (`N, S, E, W`) of the `20 × 20 cm` pad (no wall, no acrylic cover).
* `4× Load Resistors` (**2.2–4.7 kΩ** starting value; calibrate in demo room so room-only `analogRead() < 1800` to prevent 3.3 V ADC saturation).
* `1× Touchdown Sensor`: Front-hinged floating helipad resting on **`1×` long-lever micro-switch (`KW11-3Z` / `V-156-1C25`)** wired to Rover `ESP32 #2` Hardware Interrupt (`GPIO 25`, `INPUT_PULLUP`, `FALLING`).

---

## 4. Locked Landing Architecture Summary
*(See `landing_mechanism.md` for complete equations, state table, and FreeRTOS breakdown.)*
* **Architecture:** **100% ESP32 sensor-only (no laptop)**. Bright-room immune via **1 kHz IR modulation + Goertzel filtering** on Rover ESP32 + 10-second dead-center software calibration (`IR_norm[i] = IR_raw[i] / cal[i]`).
* **Launch Convention:** **Face-to-Face** from `60–80 cm` in front of the stationary Rover (`pitch_cmd = +kp*e_x + kd*de_x/dt`, `roll_cmd = +kp*e_y + kd*de_y/dt`). Indoor demos only.
* **2-Stage Smooth Flight Profile (~15–18 s):**
  1. `TAKEOFF`: S-curve climb `0 → 75 cm` (~3.0 s).
  2. `TRANSIT`: Hold `75 cm`, gentle `+2.5°..3.0°` forward pitch until Rover detects `IR_sum > THRESH`.
  3. `COARSE_HOMING`: Calm PD lock at `~75 cm` (`|e_x|, |e_y| < 0.25`) → smooth stage-down to `35–40 cm` above pad.
  4. `FINE_HOMING`: Sharp PD lock at `35–40 cm` above pad (`|e_x|, |e_y| < 0.10`, `±2.5°` clamp, `≤ 6°/s` slew limit, `±0.08` deadband, `ki = 0`).
  5. `SOFT_LANDING` → `TOUCHDOWN`: Descend at `8–10 cm/s` tapering to `~5 cm/s` below 15 cm (level hold in ground effect) → immediate disarm at `VL53L0X ≤ 4 cm` OR Rover touchdown ISR.

---

## 5. Current Build Status & Tooling (Updated 21 Dec 2026)
* **Mechanical Build (Rev 3 Hybrid — Complete ✅):**
  * `3 mm` PVC Foam Board chassis (`160 × 240 × 70 mm`), `200 × 200 mm` floating helipad, `40 × 44 × 112 mm` Front-Right mast column, PETG rocker-bogie + 2-axis 4-bearing differential bar + 6× TT motors & wheels assembled.
* **Rover Electronics & Software (`~85%` Complete — see `ROVER_SOFTWARE_AND_ELECTRONICS_GUIDE.md`):**
  * **Done ✅:** Phase 1 Power Tree (`2S 18650` + DC Barrel Jack adapter + `KCD1-101` + `L298N` + dual `LM2596`); Phase 2 `6×` TT motors wired & spin-verified; Phase 3 green perfboard (`Row 15` `SERVO 5V`, `Row 11` `LOGIC 5V`, `Row 7` `COMMON GND` beep-verified) + `NodeMCU ESP-32S #1` (`MAC 68:09:47:4c:a8:54`) + `6× SG90` all verified working; Phase 4 `NodeMCU ESP-32S #2` (`MAC 68:09:47:4c:a8:8c`) + `4×` 940 nm IR photodiodes (`4.7 kΩ`) + `Omron V-156-1C25` touchdown switch (`GPIO 25`) + UART (`P23↔P23`, `P13↔P13`) all bench-verified (`bench_ir_cal` passed) and flashed with final `rover_esp32_2`.
  * **Live Blynk RC & Multi-WiFi Verified ✅:**
    * Credentials moved to gitignored **`Firmware/Shared/Secrets.h`** (copy from `Firmware/Shared/Secrets.example.h` on any new laptop before uploading!). Supports `SECRET_WIFI_SSID` plus optional `SECRET_WIFI_SSID_2` and `SECRET_WIFI_SSID_3`.
    * **Multi-WiFi (`<WiFiMulti.h>`) + Indonesia Regulatory Domain (`"ID"`, Channel 1–13 via `esp_wifi_set_country`)** implemented on BOTH `rover_esp32_1` and `rover_cam` (fixes Android hotspots like `HikariAkiraaa` auto-hopping to Channel 12/13, which default US/FCC ESP32 firmware cannot see!).
    * `ESP32 #1` verified live on `HikariAkiraaa` (Ch 6) & `Redmi Note 13` (Ch 6) → `blynk.cloud:80` `Ready (ping: 40 ms)` with zero crashes (`WiFi.persistent(false)` + `WiFi.setSleep(false)` + change-driven `2000 ms` telemetry).
  * **Critical Hardware Findings & Fixes (19–20 Dec Bench Testing):**
    1. **Dead `GND` Pin on 38-pin NodeMCU ESP-32S Clone:** The bottom-right pin labeled `GND` next to `5V`/`SD3` on this clone is internally disconnected; `ESP1 GND` was moved to a USB-shell beep-verified `GND` pin (always verify `GND` continuity to USB metal shell on clones!).
    2. **Dead `L298N` Onboard 5V Regulator (`78M05`):** Measured `-0.5 V` at `L298N +5V`; **fixed** by removing the `5V-EN` jumper and wiring `L298N +5V` screw terminal directly from perfboard **Row `11` (`BUCK #2` 5 V)**.
    3. **`BUCK #2` Already Tuned to `5.155 V`:** Measured unloaded at Row `11` (`+`) vs Row `7` (`-`).
    4. **Root Cause of Battery-Only (`VIN`) Motor Buzz & 5-Second ESP32 Brownout Reset Found (20 Dec):** Motors spin cleanly when `ESP32 #1` runs on USB (`5V` unplugged) + battery ON, but stalled/buzzed after ~1 s and rebooted `ESP32 #1` (5 s unresponsive) when running on `VIN` (`Row 11`). Measuring the two `18650` cells separately revealed an **unbalanced/dead cell: Cell 1 = `4.0 V`, Cell 2 = `3.1 V` (empty/dead even after 2 h charging!)**. Under 6-motor load, the `3.1 V` cell collapsed to `~1.5–2 V` → pack dropped below `6 V` → `LM2596` (`BUCK #2`) dropped out → `ESP32 #1` brownout reset. **Must replace or properly charge Cell 2 so BOTH cells read `4.1–4.2 V` (`8.2–8.4 V` total)!**
    5. **Anti-Brownout PWM Note (`MOTOR_MAX_SPEED_NORM`):** Repo default is `0.75f` (`TURN_THROTTLE_SCALE = 0.72f`, `MOTOR_SLEW_STEP = 0.08f`, `SERVO_SLEW_STEP_DEG = 4.0°/20 ms`), calibrated for a **fully charged `8.2–8.4 V` 2S pack**. If tested on a weak pack (`~7.2–7.4 V`), 75% PWM after L298N's ~2.2 V drop leaves only ~3.7 V at the TT motors (insufficient starting torque → buzzing); fix the battery to `8.2–8.4 V` first, or raise `MOTOR_MAX_SPEED_NORM` (`0.85–1.0f`) in `RoverDriveConfig.h` if needed.
    6. **Safe Bench-Debug Setup & Rover-Only Load Saving:** You can keep USB connected to `ESP32 #1` while running motors/servos from the battery (`Switch ON`) **ONLY IF `ESP32 #1`'s `5V (VIN)` wire is UNPLUGGED from Row `11`** (keep `GND` connected to Row `7`). For Rover-only demo (drone deferred/optional), unplugging `ESP32 #2`'s `5V` wire from Row `11` saves ~120 mA on `BUCK #2` with zero impact on Rover driving, 4WS steering, Mastcam, or Blynk.
    7. **PlatformIO (`IOT8-MarsRover-Ingenuity/platformio.ini`):** 7 verified environments (`rover_esp32_1`, `rover_esp32_2`, `rover_cam`, `bench_ir_cal`, `bench_motor_servo`, `bench_wheel_seq`, `bench_servo_test`). Always pass `--upload-port COMx` to skip Bluetooth COM ports. *(If an ESP32 clone ever crashes with `0x105` / `IllegalInstruction` / `ffffffff`, add `board_build.flash_mode = dout` + `board_build.f_flash = 40000000L` and run chip erase once.)*
  * **Practicum Module Compliance Verified (`7 / 6` required):** Modules **1, 2, 3, 4, 5, 7, 9** all verified in live firmware; Rover uses only ESP32 built-ins (`WiFiMulti.h`, `esp_wifi.h`, `ledc`, etc.) + `BlynkSimpleEsp32.h` (note: Drone uses `<VL53L0X.h>`).

## 6. Immediate Next Steps (Lab Demo Day — 21 Dec 2026)
1. **Fix `2S 18650` Pack (`8.2–8.4 V`) & Verify Rover on Battery (`VIN`):**
   * Replace or properly charge the weak `3.1 V` `18650` cell so **BOTH cells measure `4.1–4.2 V`** (`8.2–8.4 V` total).
   * Confirm `470–1000 µF` electrolytic capacitor (`10 V+`) is installed across **Row `11` (`+`) & Row `7` (`-`)** (`BUCK #2` is already tuned to `5.155 V`).
   * On the lab laptop, copy `Firmware/Shared/Secrets.example.h` → `Firmware/Shared/Secrets.h` (gitignored) and fill in Blynk (`TMPL6NDr72_wn`) + Wi-Fi credentials (`Redmi Note 13`, `HikariAkiraaa`, or lab 2.4 GHz Wi-Fi) before any re-upload.
   * Verify zero brownouts during full 6WD driving + 4WS turns on the floor (`VIN` battery-only).
2. **Flash & Mount `ESP32-CAM` (`rover_cam` — Phase 5):**
   * Flash `rover_cam` at the lab via micro-USB cable (`pio run -e rover_cam -t upload --upload-port COMx`), verify live MJPEG stream (auto-connects via Multi-WiFi Ch 1–13 or falls back to SoftAP `MarsRover-Mastcam` / `marsrover123`), mount inside Mastcam-Z head, and connect `5V`/`GND` to Row `11` / Row `7`.
3. **Final Chassis Mounting (Phase 6):**
   * Stick down battery (Velcro) and boards (foam tape) neatly inside the PVC box. *(Remember: Rover demo is primary priority; drone retrofit is optional/deferred until Rover is 100% demo-ready.)*
4. **Optional Stretch — Drone Retrofit & Autonomous Landing:**
   * Solder `VL53L0X` + `940 nm` IR LED NPN booster onto `Drone ESP32-C3` (verify `≤ 65 g`), flash `Drone_ESP32_C3_FCU`, pair ESP-NOW MAC with `ESP32 #2`, run `CAL` IR center calibration, tethered flight test, and full autonomous Face-to-Face landing!
