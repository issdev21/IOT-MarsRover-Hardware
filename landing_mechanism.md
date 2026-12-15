# Autonomous Pinpoint Landing Mechanism — Mars Rover & Ingenuity Drone

## 1. Objective & Physical Specifications
Demonstrate an *Ingenuity*-inspired **100% autonomous, smooth, low-sway flight** from a starting point (**Point A**, 60–80 cm in front of the Rover, **face-to-face**) to a **pinpoint soft landing** on the stationary Mars Rover's helipad (**Point B**), triggered by a single `"LAUNCH"` command from Blynk (100% ESP32 sensor-only, no laptop).

### Finalized Mechanical Dimensions
* **Rover Main Body:** Modular 2-piece `16 × 24 × 7 cm` (`160 × 240 × 70 mm`) tub on a Micro Sawppy Beta 3-inspired rocker-bogie suspension (`4.5 cm` ground clearance; `~13.9 cm` total floor-to-helipad height with the `20 mm` raised pad). `2S 18650` battery pack placed at front-center for balance.
* **Helipad Deck:** `20 × 20 cm` flat landing plate raised **`20 mm`** above the chassis roof (clearing the differential bar, rear steering servos, and touchdown switch), overhanging **2 cm left, 2 cm right, and 6 cm rear** (14 cm / 70% solidly supported on the body).
* **Exposed Front Bay & Mastcam-Z:** `10 × 16 cm` front deck space with a slim **15 cm tall 2-axis Pan/Tilt Mastcam-Z** (`ESP32-CAM` + `2× SG90`) mounted at the **front-left corner** (matching *Perseverance*).
* **Drone Dimensions & Payload:** `17.5 cm` tip-to-tip (65 mm props), **10 cm** landing leg spacing, 4× 720 coreless motors, 1S 3.7 V Li-Po. Ideal all-up weight ≤ 60–65 g (**~2.8 g** added retrofit payload).
* **Clearances & Margins:**
  * **Landing Leg Margin on 20 × 20 cm Pad:** $\frac{20 - 10}{2} = \mathbf{\pm 5.0\text{ cm}}$.
  * **Prop-Tip Clearance to Front-Left 15 cm Mast:** **~12.8 cm** when centered (~7.8 cm even at worst-case +5 cm forward landing offset).
* **Operating Environment:** Indoors (bright room supported via 1 kHz modulated IR). A 60 g brushed micro-drone is not wind-tolerant outdoors.

---

## 2. Hardware Architecture ("Inverted IR Homing" + Drone ToF)

X–Y sensing is placed on the **Rover** (zero weight limit), keeping the drone retrofit under **~2.8 g** while reserving the **ESP32-CAM** for the Rover's Pan/Tilt Mastcam-Z vision.

### A. On the Drone (`ESP32 Super Mini C3`) — ~2.8 g Added Payload
| Component | Role | Interface / Notes |
| :--- | :--- | :--- |
| **GY-521 MPU6050** *(existing)* | 6-axis IMU for roll/pitch/yaw stabilization | I²C (GPIO 8/9) |
| **VL53L0X** (~1.5 g) | Downward Time-of-Flight laser altimeter ($Z$ axis) for smooth altitude hold & soft descent | Shared I²C bus with MPU6050 (~30 Hz / 33 ms continuous mode; reliable ≤ 1.2 m indoors) |
| **1× `TSAL6400` 940 nm IR LED** + `2N2222`/`S8050` NPN booster + `33 Ω` & `1 kΩ` resistors (< 1.0 g) | Wide-angle downward homing beacon mounted at the bottom center of the drone (~75–85 mA peak from `VBAT`) | Driven by 1 free GPIO via hardware PWM (`ledcWrite`) at **1 kHz, 50% duty cycle** |

### B. On the Rover Landing Pad (`Rover ESP32 #2`)
| Component | Role | Interface / Notes |
| :--- | :--- | :--- |
| **4× Black-Lens 940 nm IR Photodiodes** (`Front, Back, Left, Right` — bare 2-leg 5 mm, NOT FC-51) | **Flat-Edge X–Y Homing Array** mounted **straight up and flush** at the 4 outer edges (`N, S, E, W`) of the `20 × 20 cm` helipad; relies on $1/r^2$ distance + $\cos\theta$ incidence angle (no wall or acrylic cover) | Reverse-biased (`3.3 V → Cathode \| Anode → ADC pin + R_load → GND`); 4 ADC1 pins (`GPIO 34, 35, 36, 39`) |
| **Load Resistors ($R_{\text{load}}$)** | Converts photodiode current to ADC voltage ($V = I \cdot R$) without saturating at 3.3 V | Start with **4.7 kΩ** (or drop to **2.2 kΩ** in bright rooms) |
| **Touchdown Sensor** | Confirms physical landing to cut motors immediately | Front-hinged floating helipad resting on **`1×` long-lever micro-switch (`KW11-3Z` / `V-156-1C25`)** on **`GPIO 25`** (`INPUT_PULLUP`, `FALLING` Hardware ISR) |
| **Helipad Surface** | 100% flat landing target raised `20 mm` above chassis roof | `20 × 20 cm` lightweight plate (optional vent slots outside central `10 × 10 cm` leg zone to reduce downwash) |

---

## 3. Bright-Room Immunity: 1 kHz Modulated IR & Anti-Saturation

### Why 1 kHz Square Wave (50% Duty Cycle)?
* **Frequency Separation:** Sunlight/steady room light sits at **0 Hz**, and Indonesian AC lamps (50 Hz mains) flicker at **100 Hz** (plus 200–300 Hz harmonics). Blinking the drone's IR LED at **1,000 Hz** (0.5 ms ON / 0.5 ms OFF) separates it cleanly from room lighting.
* **Control Loop Speed & ESP32 Feasibility:** 10 cycles take **10 ms** (supporting a 50 Hz homing loop) and require only **4–8 kHz** ADC sampling across 4 channels.
* **Software Demodulation:** On the Rover ESP32, sample each quadrant at 4 kHz for ~10 ms (40 samples) and run a lightweight **Goertzel filter** tuned to 1 kHz to extract only the drone's beacon amplitude.

### Avoiding ADC Saturation (3.3 V / `4095` Ceiling)
If ambient light pushes $V_{\text{ADC}} = I_{\text{room}} \cdot R_{\text{load}}$ to `3.3 V` (`4095`), both LED-ON and LED-OFF states clip at `4095` and the 1 kHz ripple vanishes.

**2-Minute Pre-Demo Bench Check:**
1. Wire 1 black-lens photodiode with $R_{\text{load}} = 4.7\text{ k}\Omega$ to an ESP32 ADC pin; turn **OFF** the drone IR LED in the brightest demo area (especially near windows).
2. Read `analogRead()` via Serial Monitor:
   * **`> 3500` (> 2.8 V):** Too close to saturation → reduce $R_{\text{load}}$ (`2.2 kΩ` or `1 kΩ`).
   * **`100–1800` (0.1–1.5 V):** Target sweet spot (ample headroom).
   * **`< 50` (< 0.05 V):** Very low ambient IR → can increase $R_{\text{load}}$ (e.g., `10 kΩ`) for extra range.
3. Turn **ON** the drone's 1 kHz IR LED at 70–80 cm height and confirm a clean ripple without clipping at `4095` at `35–40 cm` (`FINE_HOMING` height) and above. *(Clipping below `15 cm` is harmless because `SOFT_LANDING` freezes roll/pitch at `0°` below 15 cm.)*

---

## 4. Smooth Autonomous Flight Profile & State Machine

* **Launch Convention:** **Face-to-Face** — Drone starts at **Point A** (`60–80 cm` in front of the Rover, nose pointing straight at the Rover's front). Total flight time: **~15–18 seconds** (high cruise + 2-stage smooth descent for maximum visual clarity and minimal sway).

```text
Altitude above floor (cm)
  75 |        ___[2. TRANSIT]-------->[3a. COARSE HOMING]
     |      /  (slow +2.5°..3° pitch,   (rough lock at   \
  50 |     /    hold z = 75 cm)          ~75 cm height)   \  (smooth drop)
     | [1. TAKEOFF]                                        [3b. FINE HOMING]
  35 |   / (S-curve climb,                                  (35-40 cm above pad,
     |  /   ~3.0 s)                                          sharp IR lock)
  15 | /                                                               \ [4. SOFT LANDING]
   0 |/_________________________________________________________________\__[20x20 PAD]__> X
     Point A (0 cm)                                                     Point B (~60-80 cm)
                                                                        (15 cm Mast at Front-Left)
```

### Center Calibration & Face-to-Face Homing Control (Rover ESP32)
1. **10-Second Center Calibration:** Hold the drone (1 kHz IR LED ON) at **dead center** ~40–45 cm above the pad and record `cal[F], cal[B], cal[L], cal[R]`. Normalize all live Goertzel readings:
   $$\text{IR}_{\text{norm}}[i] = \frac{\text{IR}_{\text{raw}}[i]}{\text{cal}[i]}$$
2. **Normalized Error:**
   $$e_x = \frac{\text{IR}_{\text{norm,front}} - \text{IR}_{\text{norm,back}}}{\text{IR}_{\text{norm,sum}}}, \qquad e_y = \frac{\text{IR}_{\text{norm,left}} - \text{IR}_{\text{norm,right}}}{\text{IR}_{\text{norm,sum}}}$$
3. **Face-to-Face PD Steering (with Virtual Braking):**
   $$\text{pitch\_cmd} = +k_p e_x + k_d \frac{de_x}{dt}, \qquad \text{roll\_cmd} = +k_p e_y + k_d \frac{de_y}{dt}$$
   *(Positive signs match the 180° Face-to-Face orientation: when the drone is at the Rover's Front ($e_x > 0$), positive pitch tilts the drone forward toward the Rover.)*

### Smooth-Flight & Anti-Sway Controls (Software Design)
1. **S-Curve / Smooth Ramp Altitude:** Smooth cosine/linear-tapered altitude setpoints during `TAKEOFF` (0 → 75 cm over ~3.0 s), stage-down (`75 cm → 40 cm` above pad), and `SOFT_LANDING` (8–10 cm/s, slowing to **~5 cm/s** in the final 15 cm) so there are no throttle jerks.
2. **Slew-Rate Limiter & Tight Angle Clamps:** Limit `pitch_cmd` and `roll_cmd` changes to **≤ 6°/s** and clamp maximum tilt to **±2.5°–3.0°** during both `TRANSIT` and `HOMING`—preventing sudden tilt steps that excite pendulum sway.
3. **Filtered Derivative (`kd`) Braking & Deadband:** A low-pass-filtered derivative term counters horizontal momentum before the drone crosses center (acting as a virtual brake without optical flow). Inside the deadband (`|e_x| < 0.08`, `|e_y| < 0.08`), command `0°` to eliminate micro-twitching. Use `ki = 0` to prevent integral windup overshoot.

### State Transitions & Failsafes
| State | Est. Time | Active Control | Exit Condition | Failsafe |
| :--- | :--- | :--- | :--- | :--- |
| **0. `PRE_FLIGHT`** | 0 s | Rover wheels locked (`speed = 0`); verify IR baseline, Drone `V_bat > 3.6 V`, IMU, `VL53L0X`. | Blynk `"LAUNCH"` → Rover sends `CMD_LAUNCH`. | Reject if Rover is moving or battery low. |
| **1. `TAKEOFF`** | 0–3.0 s | `roll = 0°`, `pitch = 0°`, hold initial yaw. S-curve ramp `VL53L0X` target `0 → 75 cm` (70–80 cm). | `|z - 75 cm| < 5 cm` for 0.5 s. | Timeout (> 5.0 s) → abort/land. |
| **2. `TRANSIT`** | 3.0–5.5 s | Hold `z = 75 cm`; slew-limited gentle forward pitch (`+2.5°` to `+3.0°`). | Rover detects `IR_sum > THRESH` → sends `MODE_COARSE_HOMING`. | No IR lock after 4.0 s → `EMERGENCY_LAND` in place. |
| **3a. `COARSE_HOMING`** | 5.5–8.0 s | Hold `~61 cm` above deck (`75 cm` above floor, given `~14 cm` deck height). Rover streams calm PD commands (`±3°` max) to bring drone over the pad. | `|e_x| < 0.25` and `|e_y| < 0.25` for 0.4 s → descend smoothly to 35–40 cm above deck. | Lost IR lock > 0.5 s → hover 1 s, then `EMERGENCY_LAND`. |
| **3b. `FINE_HOMING`** | 8.0–11.0 s | Hold `35–40 cm` above deck (highest IR contrast, still ~20–25 cm above 15 cm masthead). Tight PD centering (`±2.5°` max). | `|e_x| < 0.10` and `|e_y| < 0.10` continuously for 0.6 s. | Lost IR lock > 0.5 s → hover 1 s, then `EMERGENCY_LAND`. |
| **4. `SOFT_LANDING`** | 11.0–16.0 s | Smooth descent at **8–10 cm/s** (tapering to **~5 cm/s** below 15 cm). Above 15 cm: gentle `(e_x, e_y)` centering. Below 15 cm (ground effect): freeze `roll = 0°, pitch = 0°` and continue slow descent. | Rover touchdown ISR triggers **OR** Drone `VL53L0X ≤ 4 cm`. | Hard timeout (> 7 s) → cut throttle. |
| **5. `TOUCHDOWN`** | ~16.0 s | Immediate `throttle = 0` (disarm), IR LED off. Drone sends telemetry (`flight_time`, `min_Vbat`) → Rover reports to Blynk. | Mission complete. | — |

---

## 5. Nested Control Loops & FreeRTOS Architecture

### Four Nested Control Loops
1. **Inner Loop (250–500 Hz, Drone ESP32-C3):** MPU6050 IMU → Roll/Pitch/Yaw PID → 4× MOSFET PWM motors.
2. **Middle Loop (25–30 Hz, Drone ESP32-C3):** `VL53L0X` ToF → Altitude PID → base throttle adjustment.
3. **Outer Loop (25–50 Hz, Rover ESP32 #2 → Drone ESP32-C3):** 4× IR Goertzel extraction → PD homing + slew-rate limiter → tiny binary UDP / ESP-NOW packet (~12 bytes: `state`, `pitch_cmd`, `roll_cmd`, `checksum`).
4. **Supervisory Loop (1–2 Hz, Rover ESP32 #1 ↔ Blynk + UART to ESP32 #2 + ESP32-CAM):** Blynk RC driving (6WD + 4-corner steering + Pan/Tilt Mastcam-Z), `"LAUNCH"` / `"ABORT"` controls, mission telemetry, and independent `ESP32-CAM` Mastcam-Z MJPEG stream.

### FreeRTOS Task Mapping (Aligned with Practicum Modules 1–5, 7, 9)
* **Rover ESP32 #1 (Drive, Steering, Mastcam-Z & Blynk RC):**
  * `Task_Rover_Blynk` *(Medium Priority)*: Runs Blynk RC + Mastcam-Z Pan/Tilt + `"LAUNCH"`/`"ABORT"` UI; uses a **Mutex (Module 4)** on `mission_state` to lock rover wheels (`PWM = 0`, wheels `0°`) while the drone is airborne.
  * `Task_Drive_Control` *(High Priority, 50 Hz)*: Updates `L298N` (`200–500 Hz` PWM) and `6× SG90` servos (`ledcWrite` 50 Hz) + UART link (`115200 baud`) to `Rover ESP32 #2`.
* **Rover ESP32 #2 (Landing Pad Homing & Drone Comms):**
  * `Task_IR_Guidance` *(High Priority, 50 Hz via `vTaskDelayUntil`)*: Samples 4× ADC1 channels (`GPIO 34, 35, 36, 39`), runs 1 kHz Goertzel + Face-to-Face PD + slew limiter, pushes `DroneCmd` to a **FreeRTOS Queue (Module 3)**.
  * `Task_Drone_Comms` *(High Priority)*: Dequeues `DroneCmd` and transmits to Drone ESP32-C3 via ESP-NOW/UDP (**Module 7**); forwards mission telemetry to `Rover ESP32 #1` via UART.
  * **Touchdown ISR (Module 5):** Hardware interrupt on `GPIO 25` (`KW11-3Z` micro-switch under floating pad) gives a binary semaphore for immediate `CMD_DISARM`.
* **Drone ESP32-C3:**
  * `Task_FCU_Attitude` *(Highest Priority, 250–500 Hz)*: Inner IMU + PID loop.
  * `Task_Altitude_ToF` *(Medium-High Priority, 25–30 Hz)*: Reads `VL53L0X` (guarded by an **I²C Mutex** or scheduled inside the same I²C task as MPU6050 to avoid bus collision).
  * `Task_Comms_Watchdog` *(Medium Priority + Software Timer, Module 5)*: Receives Rover commands; if no packet arrives for **> 500 ms** while airborne, triggers `EMERGENCY_LAND`.

---

## 6. Critical Edge Cases & Pre-Flight Verification Checklist

### Edge Cases to Handle in Code
1. **Rover Deck Height Step-Change (~14 cm):** Crossing over the `~13.9 cm` tall Rover helipad causes the downward `VL53L0X` reading to drop suddenly by `~14 cm`. Upon entering `MODE_COARSE_HOMING`, smoothly re-reference the altitude target relative to the deck (avoiding any sudden upward jump).
2. **Ground Effect (< 15 cm):** Below 15 cm, downwash pushes a 60 g drone sideways. Freeze roll/pitch at `0°`, taper descent to ~5 cm/s, and disarm cleanly at `VL53L0X ≤ 4 cm` (or pad switch trigger) so it doesn't bounce.
3. **Drone Firmware Source Access:** Adding `VL53L0X` altitude hold and external UDP/ESP-NOW setpoints requires modifiable C/C++ firmware source (e.g., open-source ESP32 FCU like Flix) rather than a closed `.bin`. Do **not** rewrite the inner attitude PID from scratch.

### Verification Checklist (Before First Free Flight)
- [ ] **Drone Firmware Check:** Confirm access to compilable ESP32-C3 FCU source code and verify stable manual hover with existing MPU6050 PID.
- [ ] **Weight Budget Check:** Weigh fully retrofitted drone (with `VL53L0X` + IR LED + wiring); verify total mass **≤ 65 g**.
- [ ] **IR Bench & Center Calibration:** Verify room-only ADC baseline `< 1800` in the target demo room, record `cal[F, B, L, R]` at dead center (~35–40 cm above pad), and confirm normalized `(e_x, e_y)` reads `≈ (0, 0)` at center and tracks hand-held drone IR LED cleanly from 70–80 cm height.
- [ ] **Tethered S-Curve Altitude Test:** Test `TAKEOFF` (0 → 75 cm) → hover → stage-down (35–40 cm) → `SOFT_LANDING` (8–10 cm/s tapering to 5 cm/s) on a loose safety string before enabling horizontal `TRANSIT` / `HOMING`.
- [ ] **Watchdog & Abort Test:** Verify that cutting Rover WiFi/power or pressing `"ABORT"` in Blynk triggers `EMERGENCY_LAND` within 500 ms.
- [ ] **End-to-End Autonomous Run:** Execute full `PRE_FLIGHT → TAKEOFF → TRANSIT → HOMING → SOFT_LANDING → TOUCHDOWN` sequence from 60–80 cm (Face-to-Face) onto the stationary `20 × 20 cm` Rover helipad.
