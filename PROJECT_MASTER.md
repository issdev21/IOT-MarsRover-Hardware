# Engineering Master Document — Mars Rover & Autonomous Ingenuity Drone

> **Project:** IoT Final Project 2026 — *Perseverance*-Inspired Mars Rover with Autonomous Pinpoint-Landing *Ingenuity* Mini-Drone  
> **Target Demo:** Indoor physical demonstration (100% ESP32 sensor-only, no laptop/external vision server)  
> **Companion Reference Specs:** [rover_design.md](file:///d:/College-Files/5th-term/IoT/Finpro/rover_design.md) (Fusion 360 CAD & Pinouts) · [landing_mechanism.md](file:///d:/College-Files/5th-term/IoT/Finpro/landing_mechanism.md) (Control Equations & Flight State Machine) · [CONTEXT.md](file:///d:/College-Files/5th-term/IoT/Finpro/CONTEXT.md) (Course Rules & Schedule)

---

## 1. Executive Summary & Mission Concept

This project replicates the coordinated operation of NASA's **Perseverance Mars Rover** and **Ingenuity Mars Helicopter** at desktop scale using four networked ESP32 microcontrollers:

1. **The Mars Rover (~1.1–1.3 kg):** A 6-wheel-drive (`6WD`), 4-corner-steering (`4WS`) rover featuring a 3D-printed **Rocker-Bogie suspension with mechanical differential bar**, a **2-axis Pan/Tilt Mastcam-Z** live video head (`ESP32-CAM`), and a raised, floating **`20 × 20 cm` helipad** instrumented with an **inverted 4-quadrant IR homing array** and **hardware touchdown switch**.
2. **The Ingenuity Mini-Drone (≤ 60–65 g):** A retrofitted brushed micro-quadcopter (`ESP32 Super Mini C3` + `MPU6050`) upgraded with a lightweight **~2.8 g sensor payload** consisting of a downward **VL53L0X laser altimeter** and a **1 kHz modulated 940 nm IR homing beacon**.
3. **The Autonomous Mission:** An operator drives the rover via **Blynk** while monitoring live video from the Pan/Tilt **Mastcam-Z**. Once the rover stops and locks its wheels, a single `"LAUNCH"` command in Blynk triggers the drone—positioned **60–80 cm in front of the rover (Face-to-Face)**—to execute a **100% autonomous, smooth, low-sway 2-stage flight (~15–18 s)** and perform a **pinpoint soft landing** onto the rover's `20 × 20 cm` helipad, disarming immediately upon touchdown.

---

## 2. System-Level Architecture

The system distributes real-time responsibilities across **four independent ESP32 nodes** so high-frequency real-time control loops (250–500 Hz drone stabilization and 4 kHz IR ADC sampling) never experience jitter from Wi-Fi video streaming or Blynk UI updates.

```mermaid
flowchart LR
    Phone["Operator Phone\n(Blynk App + Live Video)"]

    subgraph ROVER["Mars Rover (~1.1-1.3 kg | 2S 18650 7.4V)"]
        CAM["ESP32-CAM\n(Mastcam-Z MJPEG)"]
        E1["Rover ESP32 #1\nDrive + 4WS + Pan/Tilt + Blynk"]
        E2["Rover ESP32 #2\n4x IR Goertzel + Touchdown ISR"]
        DRV["L298N + 6x TT Motors\n6x SG90 Servos"]
        PAD["20x20 cm Floating Helipad\n4x 940nm Photodiodes + KW11-3Z"]
    end

    subgraph DRONE["Ingenuity Mini-Drone (<= 65 g | 1S 3.7V Li-Po)"]
        FCU["Drone ESP32-C3\nIMU PID + VL53L0X Alt PID\n+ 1 kHz IR PWM"]
        SENS["MPU6050 + VL53L0X\nTSAL6400 + NPN Booster"]
    end

    Phone <-->|"Wi-Fi (Blynk)"| E1
    CAM -->|"Wi-Fi (MJPEG)"| Phone
    E1 -->|"PWM / ledcWrite"| DRV
    E1 <-->|"UART 115200\n(LAUNCH / LOCK / TELEM)"| E2
    PAD -->|"4x ADC1 + GPIO25 ISR"| E2
    E2 <-->|"ESP-NOW / UDP (~50 Hz)\n(state, pitch_cmd, roll_cmd)"| FCU
    SENS <-->|"I2C + 1 kHz PWM"| FCU
    FCU -.->|"1 kHz 940 nm IR Beam"| PAD
```

### Why This 4-Node Split Works
* **Zero Weight Penalty on the Drone:** Placing the X–Y homing array on the stationary Rover keeps the drone's added payload at **~2.8 g** (well within its ~70 g maximum takeoff weight).
* **Zero Timing Contention on the Rover:** `Rover ESP32 #2` dedicates its ADC1 pins (`GPIO 34, 35, 36, 39`) and CPU to 4 kHz sampling + 1 kHz Goertzel math without fighting Blynk Wi-Fi callbacks or servo PWM on `Rover ESP32 #1`.
* **Independent Video Path:** `ESP32-CAM` streams MJPEG directly over Wi-Fi without consuming CPU or RAM on the drive or homing controllers.

---

## 3. How the System Works (End-to-End Operational Flow)

### Phase 1 — Remote Exploration (`Blynk RC + Mastcam-Z`)
* The operator drives the rover using Blynk joystick/buttons (`Rover ESP32 #1`):
  * **Straight Drive:** All 4 corner steering wheels at `0°`; 3 Left and 3 Right TT motors driven equally via `L298N` using **low-frequency PWM (`200–500 Hz`)** for smooth indoor low-speed torque.
  * **Ackermann Curve:** Front and rear corner wheels steer in opposing arcs (`±θ_in / ±θ_out`) while outer motors run slightly faster.
  * **Point-Turn (360° In-Place):** Corners angle to `±42°` tangent to a circle while Left and Right motors spin in opposite directions.
  * **Mastcam-Z Pan/Tilt:** Two `SG90` servos rotate (`±90°` pan) and pitch (`-30°..+45°` tilt) the `ESP32-CAM` head.

### Phase 2 — Pre-Flight Safety Lock (`PRE_FLIGHT`)
* Operator positions the drone **60–80 cm directly in front of the Rover (Face-to-Face)** and presses **`"LAUNCH"`** in Blynk.
* `Rover ESP32 #1` acquires its FreeRTOS `mission_state` **Mutex**, forces `L298N PWM = 0` and steering `0°` (locking the rover stationary), and notifies `Rover ESP32 #2` over UART.
* `Rover ESP32 #2` verifies ambient IR baseline (`analogRead() < 1800`) and confirms Drone health (`V_bat > 3.6 V`, `MPU6050`, `VL53L0X`) before sending `CMD_LAUNCH`.

### Phase 3 — Autonomous 2-Stage Flight & 1 kHz Inverted IR Homing
1. **`TAKEOFF` (0–3.0 s):** Drone holds level (`roll = 0°`, `pitch = 0°`, locked yaw) and follows a smooth **S-curve altitude ramp** from `0 → 75 cm` using its downward `VL53L0X` ToF sensor.
2. **`TRANSIT` (3.0–5.5 s):** Drone holds `z = 75 cm` and pitches gently forward (`+2.5°..3.0°`, slew-limited at `≤ 6°/s`) toward the Rover.
3. **`COARSE_HOMING` (5.5–8.0 s):** Once `Rover ESP32 #2` detects the drone's **1 kHz IR beacon** (`IR_sum > THRESH`), it computes normalized `(e_x, e_y)` position errors and streams calm PD steering commands (`±3.0°` clamp) at 25–50 Hz. Upon crossing the `~13.9 cm` tall helipad, the drone smoothly re-references its `VL53L0X` deck height (`~61 cm` above deck). Once `|e_x|, |e_y| < 0.25` for 0.4 s, it smoothly descends to `35–40 cm` above the pad.
4. **`FINE_HOMING` (8.0–11.0 s):** At `35–40 cm` above the pad (highest IR contrast, still `20–25 cm` above the `15 cm` Mastcam-Z head), tight PD control with filtered derivative (`kd`) virtual braking and `±0.08` deadband (`ki = 0`, `±2.5°` clamp) centers the drone to `|e_x|, |e_y| < 0.10` continuously for `0.6 s`.

### Phase 4 — Ground-Effect Soft Landing & Dual-Source Disarm
5. **`SOFT_LANDING` (11.0–16.0 s):** Drone descends smoothly at `8–10 cm/s`, tapering to `~5 cm/s` below `15 cm`. Inside the **ground-effect zone (`< 15 cm`)**, horizontal roll/pitch commands freeze at `0°` to prevent downwash bounce.
6. **`TOUCHDOWN` (~16.0 s):** The moment **either** the floating helipad depresses `1–2 mm` and triggers `Rover ESP32 #2`'s **`KW11-3Z` Hardware Interrupt (`GPIO 25`)** **OR** the drone's `VL53L0X` reads `≤ 4 cm`, the drone immediately cuts `throttle = 0`, shuts off the IR beacon, and reports flight telemetry (`flight_time`, `min_Vbat`) back to Blynk.

---

## 4. Mechanical Engineering Design

### A. Rover Envelope, Mass & Clearances (Rev 3 Hybrid Build)
* **Global Origin `(0, 0, 0)`:** Center of the bottom exterior face of the chassis box (`+X` Right, `+Y` Forward, `+Z` Up).
* **Main Chassis Box (`3 mm` PVC Foam Board):** Hollow `160 × 240 × 70 mm` (`W × L × H`) box cut from `3 mm` PVC foam board (no internal cradles or separate battery hatch—battery & electronics mount on the flat floor with Velcro/foam tape and are accessed under the flip-up helipad), reinforced at high-stress joints with 3D-printed bolt-on PETG bearing/backing plates (`11_Cardboard_Reinforcement_Plates_PRINT`). `45 mm` belly ground clearance.
* **Wheelbase & Track:** `240 mm` wheelbase (`Front Y = +120`, `Mid Y = +5`, `Rear Y = -120`) and **`270 mm` track width (`X = ±135`)** using standard `Ø66 × 26.5 mm` TT rubber wheels. Even at full `±45°` steering lock, the inner tire edge stays **23 mm clear of the chassis** and **3 mm horizontally clear of the `±100 mm` helipad**.
* **Total Rover Mass Budget:** **~1.2–1.3 kg** (`~547 g` 3D-printed PETG suspension/knuckles/head/reinforcements from `CAD/PrintFiles_Rev3/`, `~150 g` `3 mm` PVC foam board body/helipad/mast, `~550 g` motors/servos/battery/electronics/bearings, `65 g` landed drone)—safely within 6× TT motor traction (~1.5–2.0 kg capacity).

### B. Rocker-Bogie Suspension, Differential & Inverted-Bearing Steering
Modeled directly after Roger Cheng's proven **Micro Sawppy Beta 3** yellow TT-motor architecture and NASA's *Perseverance* geometry:
* **Front 2-Wheel Bogie + Rear Single-Piece Rocker:** Mirrors *Perseverance* (two wheels forward supporting the heavy front `2S 18650` battery and Mastcam-Z; single long rocker leg to the rear wheel). Keeps all 6 wheels grounded without springs.
* **Mechanical Differential Bar:** Pivots centrally at `(0, +15, +70)` inside the `20 mm` under-helipad gap, spanning `X = ±92 mm` with two `~30 mm` rigid M3 tie-rods connecting back to rocker ears at `(±92, -10, +58)`. Averages left/right pitch so the helipad remains level.
* **Inverted-Bearing Steering Knuckles (`20× 623ZZ` total):** Each of the 4 identical, interchangeable steering C-brackets rotates around the **outer rings** of **2× `623ZZ` bearings** (top + bottom, `Ø10.20 mm` PLA pocket) clamped statically by an `M3 × 20 mm` bolt to the arm tip.
  * *Why:* Bearings carry 100% of vertical/side loads so the `SG90` servos never bend or bind, and tightening torque cannot pinch the bearing race.
  * *Zero Scrub Radius:* Wheel contact patch aligns directly under the vertical steering bolt, minimizing torque on the `SG90`.
  * *Mechanical Trim Disc:* A circular coupler with a `±12°` curved slot + `1× M3` screw lets the builder straighten drifting `SG90`s mechanically without changing code.

### C. Raised Floating Helipad & 2-Axis Pan/Tilt Mastcam-Z (Rev 3)
* **Floating Helipad (`200 × 200 × 3–4 mm` PVC Foam Board):** 100% flat sheet **raised `20 mm`** above the chassis roof (`~139 mm` / `~14 cm` above floor), overhanging `20 mm` L/R and `60 mm` rear. Pivots at `Y = +18 mm` via 3D-printed bolt-on/glue-on `Helipad_Upper_Hinge_Leaf_L/R` mating with front clevis standoffs (flips up `90°` for instant battery/USB/wiring access!) and rests at `(0, -90)` on an **`Omron V-156-1C25`** long-lever micro-switch (`~15–25 g` trigger force). Four flush `Ø5.2 mm` outer-edge holes hold the 940 nm IR photodiodes pointing straight `+Z`.
* **Pan/Tilt Mastcam-Z (`150 mm` above helipad):** Mounted at Front-Right `(+55, +95, +70)`. Uses a lightweight hollow `~120 mm` `3 mm` PVC foam board (or `Ø20 mm` PVC pipe) mast column topped with 3D-printed `10b` Pan Turret (`SG90 #1` Pan + `SG90 #2` Tilt + opposing `M3` passive pivot) and `10c`/`10d` *Perseverance*-style `ESP32-CAM` head with removable rear cap.

---

## 5. Electrical & Power Engineering

### A. Rover Zero-Brownout Power Tree
Because `L298N` drops ~2 V internally and `6× SG90` servos draw sharp current spikes that would reboot an ESP32/ESP32-CAM on a shared rail, power is split into **three isolated branches** from a single **`2S 18650` Li-ion pack (`7.4 V` nom / `8.4 V` full)** with a **common `GND`**:
1. **Motor Rail (`7.4 V` direct):** `2S 18650` → Rocker Switch → `L298N Vin` → `6× TT Motors` (3L parallel on `OUT1/2`, 3R parallel on `OUT3/4` receiving ~5.4–6.4 V).
2. **Servo Rail (`5.0 V` isolated):** `LM2596 Buck #1` (tuned to `5.00 V`) → `6× SG90 Servos` (4 Steering + 2 Mastcam-Z).
3. **Logic & Vision Rail (`5.0 V` clean):** `LM2596 Buck #2` (tuned to `5.00 V`) → `Rover ESP32 #1`, `Rover ESP32 #2`, and `ESP32-CAM`.

### B. Consolidated Pinout Summary (All 4 ESP32 Boards)
| Board | Interface / Peripheral | GPIOs / Pins | Notes |
| :--- | :--- | :--- | :--- |
| **Rover ESP32 #1** | `L298N` Left (`ENA/IN1/IN2`) & Right (`ENB/IN3/IN4`) | `25/26/27` & `32/33/14` | `200–500 Hz` PWM |
| **Rover ESP32 #1** | 4× Steering `SG90` (`FL/FR/RL/RR`) & 2× Mastcam (`Pan/Tilt`) | `16/17/18/19` & `21/22` | Native `ledcWrite` 50 Hz |
| **Rover ESP32 #1** | Inter-ESP32 UART (`TX / RX`) | `23 / 13` | `115200 baud` to ESP32 #2 |
| **Rover ESP32 #2** | 4× IR Photodiodes (`Front/Back/Left/Right`) | `34 / 35 / 36 / 39` | **ADC1 only** (Wi-Fi safe), `R_load = 2.2–4.7 kΩ` |
| **Rover ESP32 #2** | Touchdown Micro-Switch (`KW11-3Z`) | `25` | `INPUT_PULLUP`, `FALLING` ISR |
| **Rover ESP32 #2** | Inter-ESP32 UART (`RX / TX`) | `23 / 13` | Crossed with ESP32 #1 |
| **ESP32-CAM** | Mastcam-Z Live Stream | `5 V / GND` from Buck #2 | Standalone Wi-Fi MJPEG server |
| **Drone ESP32-C3** | `MPU6050` + `VL53L0X` (Shared I²C) | `GPIO 8 / 9` | Guarded by I²C Mutex |
| **Drone ESP32-C3** | 4× Coreless 720 Motors (`AO4300` MOSFETs) & `V_bat` | `GPIO 3–6` & `GPIO 0` | Existing Technoskill 2.0 FCU |
| **Drone ESP32-C3** | `TSAL6400` 1 kHz IR Beacon (`2N2222`/`S8050` NPN) | `1× free PWM GPIO` | `1 kHz`, 50% duty, `1 kΩ` base, `33 Ω` from `VBAT` (~80 mA peak) |

---

## 6. Control Systems, Signal Processing & FreeRTOS Mapping

### A. Bright-Room-Immune 1 kHz IR Homing Math
Ambient sunlight (`0 Hz`) and Indonesian 50 Hz AC lighting flicker (`100 Hz` + harmonics) are rejected by modulating the drone's `TSAL6400` beacon at **`1,000 Hz`** (`50%` duty) and demodulating each of the 4 Rover ADC1 channels at **`4 kHz`** (40 samples / 10 ms) with a **Goertzel filter** tuned to `1 kHz`.
* **Software Center Calibration (10 s):** Record `cal[F, B, L, R]` at dead center (`~40 cm` above pad) and normalize $\text{IR}_{\text{norm}}[i] = \text{IR}_{\text{raw}}[i] / \text{cal}[i]$.
* **Normalized X–Y Error & Face-to-Face PD Virtual Braking:**
  $$e_x = \frac{\text{IR}_{\text{norm,F}} - \text{IR}_{\text{norm,B}}}{\text{IR}_{\text{norm,sum}}}, \qquad e_y = \frac{\text{IR}_{\text{norm,L}} - \text{IR}_{\text{norm,R}}}{\text{IR}_{\text{norm,sum}}}$$
  $$\text{pitch\_cmd} = +k_p e_x + k_d \frac{de_x}{dt}, \qquad \text{roll\_cmd} = +k_p e_y + k_d \frac{de_y}{dt}$$
* **Anti-Sway Guardrails:** `±2.5°–3.0°` tilt clamp, `≤ 6°/s` slew-rate limiter, `±0.08` center deadband, `ki = 0`, and S-curve altitude ramps (`0 → 75 cm`, `75 → 40 cm`, `8–10 cm/s → 5 cm/s` landing).

### B. FreeRTOS Architecture & Practicum Module Coverage (7 Modules Covered ≥ 6 Required)
| Practicum Module | Where Applied in This Project |
| :--- | :--- |
| **Module 1–2: FreeRTOS Intro & Task Management** | Dedicated prioritized tasks across `Rover ESP32 #1` (`Task_Drive_Control`, `Task_Rover_Blynk`), `Rover ESP32 #2` (`Task_IR_Guidance`, `Task_Drone_Comms`), and `Drone ESP32-C3` (`Task_FCU_Attitude`, `Task_Altitude_ToF`, `Task_Comms_Watchdog`) |
| **Module 3: Memory & Queue** | `DroneCmd` FreeRTOS Queue passing 50 Hz homing setpoints from `Task_IR_Guidance` to `Task_Drone_Comms` |
| **Module 4: Deadlock & Synchronization** | `mission_state` Mutex on `Rover ESP32 #1` (locks wheels during flight); I²C Mutex on `Drone ESP32-C3` (`MPU6050` + `VL53L0X`); Binary Semaphore from Touchdown ISR |
| **Module 5: Software Timer & Hardware Interrupt** | **Hardware ISR** on `GPIO 25` (`KW11-3Z` touchdown micro-switch); **500 ms Software Timer** comms watchdog on `Drone ESP32-C3` |
| **Module 7: Wi-Fi / UDP / ESP-NOW** | Low-latency binary ESP-NOW/UDP homing link (`Rover ESP32 #2 ↔ Drone ESP32-C3`) + `ESP32-CAM` Wi-Fi MJPEG stream |
| **Module 9: Blynk IoT** | Blynk mobile dashboard for 6WD/4WS driving, Pan/Tilt Mastcam-Z, `"LAUNCH"`/`"ABORT"` mission triggers, and post-flight telemetry |

---

## 7. Safety, Failsafes & Verification Roadmap

### Built-In Failsafes
1. **500 ms Airborne Comms Watchdog:** If `Drone ESP32-C3` loses Rover packets for `> 500 ms`, it immediately enters `EMERGENCY_LAND`.
2. **Rover Wheel Lock Mutex:** Rover cannot drive while `mission_state != PRE_FLIGHT`.
3. **Dual-Source Touchdown Disarm:** Either Rover `GPIO 25` micro-switch ISR **or** Drone `VL53L0X ≤ 4 cm` (or 7 s landing timeout) immediately cuts `throttle = 0`.
4. **Pre-Power 5.0 V Multimeter Rule:** Both `LM2596` bucks must be tuned to `5.00 V` unloaded before attaching any ESP32 or servo.
5. **Software Servo Clamps:** All 4 steering `SG90`s clamped to `±45°` (inside `±50°` physical stops) to prevent gear stripping.

### End-to-End Integration & Verification Sequence
1. **CAD & Test-Print:** Model all 10 modular component groups from [rover_design.md](file:///d:/College-Files/5th-term/IoT/Finpro/rover_design.md) in Fusion 360; test-print **1× Steering Knuckle** first to confirm `623ZZ` (`Ø10.20 mm`) and `SG90` fits before batch-printing.
2. **Bench Electronics Check:** Tune both `LM2596` to `5.00 V`; test Blynk 6WD/4WS + Mastcam-Z on desk; verify room-only photodiode ADC baseline `< 1800` and clean 1 kHz Goertzel tracking of the `TSAL6400` beacon from `75 cm` down to `35 cm` without clipping.
3. **Drone Retrofit & Tethered Flight:** Confirm access to compilable Technoskill ESP32-C3 FCU source; solder `VL53L0X` + `TSAL6400` NPN booster with `28–30 AWG` wire; verify total mass **≤ 65 g**; run tethered S-curve altitude test (`0 → 75 → 40 → 0 cm`) and 500 ms watchdog abort test.
4. **Full Autonomous Demo:** Drive Rover via Blynk → lock wheels → trigger `"LAUNCH"` from `60–80 cm` Face-to-Face → verify pinpoint soft landing and immediate disarm on the `20 × 20 cm` helipad.
