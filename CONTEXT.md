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
* `ROVER_SOFTWARE_AND_ELECTRONICS_GUIDE.md` — Active step-by-step electronics wiring, PlatformIO (`pio`) upload, Blynk RC dashboard, and live progress tracker (`~72%` Rover Electronics & Software complete).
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

## 5. Current Build Status & Tooling (Updated 20 Dec 2026)
* **Mechanical Build (Rev 3 Hybrid — Complete ✅):**
  * `3 mm` PVC Foam Board chassis (`160 × 240 × 70 mm`), `200 × 200 mm` floating helipad, `40 × 44 × 112 mm` Front-Right mast column, PETG rocker-bogie + 2-axis 4-bearing differential bar + 6× TT motors & wheels assembled.
* **Rover Electronics & Software (`~82%` Complete — see `ROVER_SOFTWARE_AND_ELECTRONICS_GUIDE.md`):**
  * **Done ✅:** Phase 1 Power Tree (`2S 18650` + DC Barrel Jack adapter + `KCD1-101` + `L298N` + dual `LM2596`); Phase 2 `6×` TT motors wired & spin-verified; Phase 3 green perfboard (`Row 15` `SERVO 5V`, `Row 11` `LOGIC 5V`, `Row 7` `COMMON GND` beep-verified) + `NodeMCU ESP-32S #1` + `6× SG90` all verified working; Phase 4 `NodeMCU ESP-32S #2` + `4×` 940 nm IR photodiodes (`4.7 kΩ`) + `Omron V-156-1C25` touchdown switch + UART (`P23↔P23`, `P13↔P13`).
  * **Live Blynk RC & Bench Tests Verified ✅:** Both `ESP32 #1` and `ESP32 #2` flashed; all `6×` TT motors (`bench_wheel_seq`), all `6×` `SG90` servos (`bench_servo_test`), and live **Blynk IoT** (`TMPL6NDr72_wn` / `Redmi Note 13` 2.4 GHz WPA2 hotspot) verified working smoothly!
  * **Critical Hardware/Software Lessons Learned & Fixed:**
    1. **NodeMCU ESP-32S Dead `GND` Pin:** The bottom-right pin labeled `GND` next to `5V` on the 38-pin clone was disconnected internally (caused `-1.5 V` offset); moved `ESP1 GND` to a USB-shell beep-verified `GND` pin (always verify `GND` continuity to USB shell on clones!).
    2. **Anti-Brownout & Anti-Flood Firmware Applied (`rover_esp32_1` compiled 0 errors):** Added `WiFi.setSleep(false)`, change-driven `2000 ms` Blynk telemetry (eliminates flood-kick), `MOTOR_MAX_SPEED_NORM = 0.75`, `MOTOR_SLEW_STEP = 0.08`, `SERVO_SLEW_STEP_DEG = 4.0°/20 ms`, and `TURN_THROTTLE_SCALE = 0.72` to prevent simultaneous 6-motor + 4-servo turn brownouts.
    3. **PlatformIO (`IOT8-MarsRover-Ingenuity/platformio.ini`):** 7 verified environments (`rover_esp32_1`, `rover_esp32_2`, `rover_cam`, `bench_ir_cal`, `bench_motor_servo`, `bench_wheel_seq`, `bench_servo_test`). Note: always pass `--upload-port COM4` (to avoid Windows Bluetooth `COM15`/`COM16`) and hold `BOOT` during `Connecting...`.
  * **Practicum Module Compliance Verified (`7 / 6` required):** Modules **1, 2, 3, 4, 5, 7, 9** all verified in live firmware; Rover uses only ESP32 built-ins + `BlynkSimpleEsp32.h` (note: Drone uses `<VL53L0X.h>`).

## 6. Immediate Next Steps (In Exact Order)
1. **Finish Rover Anti-Brownout Verification (Right Now!):**
   * Upload the newly compiled anti-brownout `rover_esp32_1` to `ESP32 #1` (`--upload-port COM4`).
   * Apply Hardware Fix #2: charge `2S 18650` cells to full `8.2–8.4 V`, solder a `470–1000 µF` electrolytic cap across **Row `11` (`+`) & Row `7` (`-`)**, and tune **`BUCK #2`** to **`5.15 V`** unloaded → verify zero brownouts during simultaneous 6WD + 4WS turns on the floor!
   * Run `bench_ir_cal` on `ESP32 #2` to verify 4× IR baseline `< 1800` & `GPIO 25` Omron ISR, then ensure `rover_esp32_2` is flashed.
2. **Finish `ESP32-CAM` & Chassis Mounting (Phase 5 & 6):**
   * Flash `rover_cam` (`Redmi Note 13` credentials already set in `CamPinConfig.h`), verify live MJPEG stream, mount in Mastcam-Z head, and secure all boards/battery inside the PVC box.
3. **Drone Retrofit & Autonomous Landing Integration:**
   * Solder `VL53L0X` + `940 nm` IR LED NPN booster onto `Drone ESP32-C3` (verify `≤ 65 g`), flash `Drone_ESP32_C3_FCU`, pair ESP-NOW MAC with `ESP32 #2`, run `CAL` IR center calibration, tethered flight test, and full autonomous Face-to-Face landing!
