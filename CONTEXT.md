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
* `PROJECT_MASTER.md` — Comprehensive engineering master document explaining the entire Rover + Autonomous Drone system end-to-end (architecture, mechanics, electronics, control theory, FreeRTOS, safety, and verification).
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

## 5. Current Build Status & Tooling (As of 2 Dec 2026 — 4.5 Days to Deadline!)
* **Fusion 360 Live MCP (`fusion360`):** Installed (`shinobi81/fusion360-mcp-server v0.10.0`) and verified live.
* **Rover CAD (`CAD/Exports/MarsRover_Rev3.f3d` — Rev 3 Hybrid Complete):**
  * **3 mm PVC Foam Board (Brown — NOT 3D-printed):** Empty `160 × 240 × 70 mm` chassis box (`01`+`02`, internal cradles & battery hatch removed), 100% flat `200 × 200 mm` helipad (`08`), and `120 mm` mast column (`10a`).
  * **3D-Printed PETG (`CAD/PrintFiles_Rev3/` — Prusa MINI ready):** `27` unique STLs/G-codes (`36` pieces, **`45h 34m`**, **`546.9 g` IndoCart PETG Basic**, cut in half from Rev 2's `89h 46m / 1,150.6 g`). Includes `11a`–`11g` bolt-on bearing/hinge reinforcement plates.
  * **Fastener Cleanup:** `30` non-critical screws removed and replaced with `97_Hot_Glue_Zones_DO_NOT_PRINT` (Red visual guide); all load-bearing axles, bearings, TT motor bolts, and steering SG90 screws remain real M3/M2 hardware.
  * **1:1 Physical Fit Verification:** Verified against Adafruit #3777 TT motor STEP, FreeCAD SG90 + horn STEPs, and physical ESP32-CAM (`40 × 27.5 × 23 mm` — note `27.8 mm` cavity height is snug at `+0.3 mm`, light sanding if needed).
* **Procurement & Parts Decisions:**
  * Ordered/locked: `2× 18650 2000 mAh 5C` high-drain cells, `2S` series holder, `2×` bare `LM2596` bucks, `6×` Starlectric 5 mm 940 nm IR LED + black photodiode pairs, `VL53L0X V2` I²C sensor, `Ø66 mm` TT wheels, `Omron V-156-1C25` roller switch, **`3 mm` PVC Foam Board (`40 × 60 cm`)**.

## 6. Immediate Next Steps (2–6 Dec 2026)
1. **3D Printing (Prusa MINI — `CAD/PrintFiles_Rev3/`):**
   * **Phase 1 Test-Fit (`~2h`, `27 g`):** Print 1× `06a` + `06g` + `06c` first to verify TT motor, `623ZZ`, and SG90 horn fit.
   * **Phase 2 Chassis Unblock (`~3h`, `31 g`):** Print `11a/11b` Rocker Boss Plates, `11c` Diff Backing, `11f` (2×) Helipad Hinge Leaves (`11d/11e/11g` optional if gluing).
   * **Phase 3–4:** Overnight print `04a/04b` Rocker Arms & `05a/05b` Bogie Arms, then remaining knuckles, diff bar, standoffs, and Mastcam head (`10b/c/d`).
2. **PVC Foam Board Build (In Parallel):** Cut & glue `160 × 240 × 70 mm` box, `200 × 200 mm` flat helipad, and `120 mm` square mast tube from `3 mm` PVC Foam Board.
3. **Bench Verification (Before Flight):**
   * Tune both bare `LM2596` bucks to `5.00 V` unloaded via multimeter.
   * Verify room-only photodiode ADC baseline `< 1800` and 1 kHz Goertzel tracking from 70–80 cm with the 940 nm LED + NPN booster.
   * Flash `ESP32-CAM` MJPEG stream & confirm retrofitted drone mass **≤ 65 g**.
4. **Firmware Implementation (`Firmware/`) & End-to-End Demo:**
   * `Rover ESP32 #1` FreeRTOS code (Blynk RC, `L298N` 200–500 Hz PWM, 4-corner steering + 2-axis Mastcam-Z `ledcWrite`, UART sync).
   * `Rover ESP32 #2` FreeRTOS code (4× ADC1 Goertzel homing, `GPIO 25` `V-156-1C25` Touchdown ISR, Drone ESP-NOW/UDP comms).
   * `Drone ESP32-C3` code (`VL53L0X` S-curve altitude PID with `~14 cm` deck offset, 1 kHz IR PWM, 500 ms comms watchdog).
   * Tethered hover/descent test → full autonomous end-to-end landing test → GitHub repo & PDF report before **6 Dec 23:59 WIB**.
