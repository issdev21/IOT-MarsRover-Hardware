# Mars Rover Master Design Specification (CAD, Mechanical & Electronics)

> **Purpose:** Single source of truth for **Fusion 360 CAD modeling**, 3D printing, mechanical assembly, power distribution, and firmware pinouts for the *Perseverance*-inspired Mars Rover. Pairs with [landing_mechanism.md](file:///d:/College-Files/5th-term/IoT/Finpro/landing_mechanism.md) and [context.md](file:///d:/College-Files/5th-term/IoT/Finpro/context.md).

---

## 1. Locked System Scope & Design Decisions

* **Locomotion:** 6-Wheel Drive (`6×` Yellow TT geared motors, 3 left in parallel + 3 right in parallel via `1× L298N`) on a **NASA *Perseverance*-style Rocker-Bogie suspension** with a **mechanical differential bar**.
* **Steering:** **4-Corner Independent Steering** (`FL, FR, RL, RR`) using `4× SG90` micro servos + **double-bearing (`623ZZ`) steering knuckles** (bearings carry all vertical/side loads; servos only twist the wheels). Middle wheels (`ML, MR`) are fixed straight.
* **Mastcam-Z:** Front-left **15 cm tall mast** with **2-axis Pan + Tilt** (`2× SG90`) housing an `ESP32-CAM` live MJPEG stream.
* **Helipad:** Flat **`200 × 200 mm`** landing deck raised **`20 mm`** above the chassis roof (giving clearance for the differential bar, rear steering wheels, touchdown micro-switch, and IR wires), hinged at its front edge onto a **long-lever micro-switch** for instant drone touchdown detection.
* **Compute Split:** **2× Basic ESP32** (`ESP32 #1` = Drive + Steering + Mastcam-Z + Blynk RC; `ESP32 #2` = 4× IR Goertzel Homing + Touchdown ISR + Drone Comms) + **`1× ESP32-CAM`** (Mastcam-Z). *No extra environmental sensors.*
* **Fabrication:** 3D-printed **PLA** for all complex parts (rocker-bogie arms, steering knuckles, TT motor cages, differential bar, Mastcam-Z pan/tilt head, and open-frame chassis tub). The `200 × 200 × 4 mm` flat helipad can be either 3D-printed (lightweight grid/ribbed plate) or cut from 3–5 mm PVC foam board / acrylic.
* **Estimated Total Mass:** **~1.1 – 1.3 kg** (including 2S 18650 battery, electronics, bearings, and 65 g drone after landing).

---

## 2. Global Coordinate System & Master Dimensions (For Fusion 360)

All CAD assemblies use a shared origin so every sub-assembly mates cleanly with zero collisions:
* **Origin `(0, 0, 0)`:** Geometric center of the **bottom exterior face** of the Main Chassis Tub.
* **`+X`:** Right | **`+Y`:** Forward (toward Front Bay & Mastcam-Z) | **`+Z`:** Up.

### A. Master Envelope Table
| Feature | Dimension (mm) | Position in Global Coordinates (`X, Y, Z`) |
| :--- | :--- | :--- |
| **Main Chassis Tub (Outer)** | `160 (W) × 240 (L) × 70 (H)` | `X: -80..+80`, `Y: -120..+120`, `Z: 0..+70` |
| **Ground Clearance (Chassis Belly)** | `45 mm` above floor | Floor plane is at `Z = -45 mm` |
| **Wheel Track Width (Center-to-Center)** | `270 mm` | Left wheels at `X = -135`, Right wheels at `X = +135` |
| **Wheelbase (Front-to-Rear Axle)** | `240 mm` | Front: `Y = +120`, Middle: `Y = +5`, Rear: `Y = -120` |
| **Wheel Dimensions (Standard TT)** | `Ø65 × 26 mm` | Axle center at `Z = -12.5 mm` (`32.5 mm` above floor) |
| **Main Rocker-to-Chassis Pivot Axis** | `M3` shaft + `2× 623ZZ` per side | `X = ±80`, `Y = -10`, `Z = +30` |
| **Differential Bar Center Pivot** | `M3` shaft + `2× 623ZZ` | `X = 0`, `Y = +15`, `Z = +70..+82` (inside 20 mm gap) |
| **Helipad Standoff Gap** | `20 mm` clear gap | `Z = +70..+90` (above chassis roof) |
| **Helipad Landing Plate** | `200 (W) × 200 (L) × 4 (T)` | `X: -100..+100`, `Y: -180..+20`, `Z: +90..+94` |
| **Helipad Overhangs** | `20 mm` L/R, `60 mm` Rear | `140 mm` (70%) supported above main chassis |
| **Total Helipad Deck Height** | `~139 mm` above floor | `Z = +94` (`94 + 45 = 139 mm` from floor) |
| **Exposed Front Bay** | `160 (W) × 100 (L)` | `X: -80..+80`, `Y: +20..+120`, `Z = +70` |
| **Mastcam-Z Base Mount** | Front-Left corner | `X = -55`, `Y = +95`, `Z = +70` |
| **Mastcam-Z Height** | `150 mm` above helipad | Top of camera head at `Z ≈ +240 mm` |

### B. Verified Zero-Collision Clearances
1. **Corner Steering vs. Chassis Wall:** Chassis outer wall is at `X = ±80 mm`; steering pivot axis is at `X = ±135 mm` (`55 mm` offset). At full `±45°` lock, the inner corner of the `Ø65 × 26 mm` wheel reaches `X ≈ ±103 mm` → **23 mm clear of the chassis wall** and **3 mm horizontally clear of the `X = ±100 mm` helipad edge**.
2. **Rear Steering Servos vs. 60 mm Rear Helipad Overhang:** Steering servo tops sit around `Z ≈ +60..+68 mm`, while the underside of the helipad is at `Z = +90 mm` → **≥ 22 mm vertical clearance** even when the rear bogie articulates upward over bumps.
3. **Differential Bar vs. Helipad:** Differential bar + center bearings occupy `Z = +70..+82 mm`, leaving **8 mm vertical clearance** below the `Z = +90 mm` helipad underside.
4. **Drone Prop-Tip vs. Mastcam-Z:** With the drone (`175 mm` tip-to-tip) centered on the helipad `(0, -80)`, diagonal distance to Mastcam-Z `(-55, +95)` is `183 mm` → **~95–128 mm clearance** depending on head orientation; `FINE_HOMING` occurs at `350–400 mm` above the pad (`200–250 mm` above the masthead).

---

## 3. Mechanical Sub-Assemblies & CAD Specifications (For Fusion 360)

### A. 3D Printing & FDM PLA Tolerance Rules
* **Material & Slicer Target:** PLA, `0.4 mm` nozzle, `0.20 mm` layer height, **3–4 wall perimeters**, **20% gyroid/grid infill**.
* **`623ZZ` Bearing Pocket (OD `10.0 mm`, Width `4.0 mm`):** Design bore at **`Ø10.20 mm`**, depth `4.0 mm`. Include a **`Ø6.5 mm` relief step (0.5 mm proud)** behind the pocket so the housing only contacts the bearing's **outer ring** (never rubs the metal shield or inner ring).
* **M3 Fastener Holes:** Free-pass clearance = **`Ø3.3 mm`**; plastic self-tap = **`Ø2.8 mm`**.
* **Moving Joint Axial Clearance:** `0.4–0.5 mm` gap between adjacent moving links (use an `M3` washer between bearing inner ring and stationary arm).
* **Arm Cross-Section:** Rocker & bogie arms should be **`10–12 mm` wide × `12–14 mm` tall** with `2 mm` fillets along stress corners.

### B. Rocker-Bogie Suspension & Differential Bar (Micro Sawppy Beta 3 / *Perseverance* Layout)
* **Layout (Mirrored Left & Right — 2-Wheel Bogie in FRONT, Single Rocker Leg in REAR):**
  * **Main Rocker Arm (Single-Piece, Coplanar for Clean Printing — No Folding Deploy Pivot):**
    * Pivots on the chassis wall at `(±80, -10, +30)` using **2× `623ZZ`** bearings spaced `12 mm` apart in a reinforced chassis boss.
    * **Rear long leg** extends backward to the **Rear Steering Knuckle** at `(±135, -120)`.
    * **Front short leg** extends forward to the **Bogie Pivot Hinge** at `(±115, +62.5, +15)` using **2× `623ZZ`** bearings.
    * *Printability Rule (from MSB3):* Keep the rocker arm's outer face as coplanar/flat as possible so it prints cleanly with minimal supports.
  * **Front 2-Wheel Bogie Arm:** Hinges on the front of the Rocker at `Y = +62.5 mm`.
    * **Front end** holds the **Front Steering Knuckle** at `(±135, +120)`.
    * **Rear end** holds the **Fixed Middle Wheel** TT motor cage at `(±135, +5, -12.5)` (no steering servo, no bearings—bolts directly with `2× M3 × 30 mm`).
* **Mechanical Differential Bar:**
  * Pivots centrally on top of the chassis at `(0, +15, +70)` using **2× `623ZZ`** bearings on a vertical M3 post, and spans **`X = -92 mm` to `+92 mm`** (extending `12 mm` past the `±80 mm` chassis wall, still inside the `±100 mm` helipad).
  * Two **`~30 mm` rigid M3 tie-rods** (more durable than PLA living hinges) connect the differential bar ends at `(±92, +15, +75)` backward and slightly down to linkage ears on the Left and Right Main Rocker Arms at `(±92, -10, +58)` (`28 mm` above the rocker pivot).
  * Keeps the chassis body at the exact average pitch of the left and right rockers with zero wall interference or binding.

### C. Bearing-Supported Corner Steering Knuckle (`4×` Identical & Interchangeable: FL, FR, RL, RR)
Follows **Micro Sawppy Beta 3's exact inverted-bearing C-bracket + mechanical trim** so the SG90 carries zero structural load and tightening torque never binds the bearings:
1. **Stationary Arm End (Inverted Bearing Mount):** Rocker/bogie arm terminates in a horizontal `12 mm` thick boss with a vertical `Ø3.3 mm` through-hole at `(±135, ±120)`. An `M3 × 20 mm` bolt clamps **2× `623ZZ` bearings** (one on top face, one on bottom face of the arm) tightly by their **inner rings**—the bolt and inner rings stay **static**.
2. **Rotating Steering Fork (2-Piece Bolted C-Bracket — Print 4 Identical Copies):**
   * **Top Cap & Bottom Motor Plate** each have a `Ø10.20 mm` bearing pocket that grips the **outer ring** of the top and bottom `623ZZ` bearings.
   * **TT Motor Cage:** Hangs directly beneath the Bottom Plate so the **wheel contact patch sits directly on the vertical steering axis** (zero scrub radius—wheel pivots in place without dragging). Internal cavity: `23.3 × 19.3 mm` with `2× Ø3.3 mm` holes spaced `17.5 mm` apart for `M3 × 30 mm` bolts.
3. **Screw-Down SG90 Mount + Mechanical Steering Trim:**
   * **Screw-Down Bracket (No Clip-On):** Fixed L-bracket extending upward from the stationary rocker/bogie arm directly above the steering axis, with cutout **`23.2 × 12.6 mm`** and `2× Ø2.0 mm` screw holes spaced `27.5 mm` apart *(clip-on mounts flex under steering torque and must not be used)*.
   * **Mechanical Trim Disc:** Separate circular servo-horn coupler disc (`Ø24 × 4 mm`) with a `4.0 × 1.8 mm` horn slot on top and a **curved adjustment slot (`±12°` arc)** secured to the Top Cap of the Steering Fork with `1× M3` screw + washer—allowing instant mechanical wheel-centering without editing code.
   * Mechanical travel stops allow `±50°` physically (clamped in software to `±45°`).

### D. Main Chassis Tub (`160 × 240 × 70 mm`) & Internal Packaging
* **Modular 2-Piece Construction (Fits `220 × 220 mm` Printers):** Split the `160 × 240 × 70 mm` open-top tub into **Front Half (`160 × 120 × 70 mm`, `Y = 0..+120`)** and **Rear Half (`160 × 120 × 70 mm`, `Y = -120..0`)** joined by internal M3 bolted flanges (`4× M3 × 10 mm`). `3.0 mm` perimeter walls, `4.0 mm` lightened floor, and `12 mm` reinforced boss blocks around the Left/Right Main Rocker Pivots.
* **Maintenance Access:**
  * **Removable Front-Right Battery Hatch (`100 × 90 mm`):** Snap-fit or `2× M3` lid over the Front Bay right side so the 2× 18650 cells can be swapped/charged without removing the Mastcam-Z or helipad.
  * **Flip-Up Helipad Access:** Because the helipad is hinged at `Y = +20 mm`, lifting its rear edge swings the entire pad forward/up for instant access to both `ESP32` USB ports, `L298N`, and `LM2596` adjustment screws.
* **Cable Routing:** Include `12 × 8 mm` rounded wire-entry slots on both side walls near `Y = -10 mm` (close to the rocker pivot where wire flexing is minimal).
* **Internal Component Mounting Zones (Floor `Z = +4 mm`):**
  1. **Front-Center (`Y = +35..+112`, `X = -21..+21`):** **2S 18650 Battery Holder** (`77 × 41 × 20 mm`) — heaviest single part placed forward to balance the 60 mm rear helipad overhang.
  2. **Center-Left (`Y = -30..+20`, `X = -65..-15`):** **L298N Motor Driver** (`43 × 43 × 27 mm`, 4× M3 standoffs at `37 × 37 mm`).
  3. **Center-Right (`Y = -30..+20`, `X = +15..+65`):** **2× LM2596 Buck Converters** (`43 × 21 × 14 mm` each, side by side with brass voltage screws facing up).
  4. **Center-Rear (`Y = -105..-40`, `X = -65..+65`):** **2× Basic ESP32 Boards** (`55 × 28 mm` each, mounted on a small perfboard/standoffs).
  5. **Right Front Side Wall (`X = +80`, `Y = +85`, `Z = +45`):** Rectangular cutout `19.2 × 13.0 mm` for the **Rocker Power Switch**.

### E. Floating `200 × 200 mm` Helipad & Touchdown Mechanism
* **Plate:** `200 × 200 × 4 mm` flat, lightweight, rigid plate (PVC foam board, acrylic, or 3D-printed ribbed plate). Optional small vent slots outside the central `100 × 100 mm` drone leg zone to reduce downwash bounce.
* **Front Hinge (`Y = +20 mm`):** Two `20 mm` tall standoffs at `(±60, +20, +70..+90)` with a loose M3 pin or flexible tape hinge allowing the plate to pivot downward `1.5–2.0 mm`.
* **Touchdown Micro-Switch (`KW11-3Z` / `V-156-1C25`):** Mounted on a `10 mm` riser at `(0, -90, +70)` so the long metal lever gently supports the underside of the helipad at `Z = +90 mm`. Two rubber/foam stop bumpers limit total downward travel to `2 mm`.
* **4× IR Photodiode Sockets (`Ø5.2 mm` holes, flush top):**
  * **Front:** `(0, +14)` | **Back:** `(0, -174)` | **Left:** `(-94, -80)` | **Right:** `(+94, -80)` (pointing straight `+Z` toward ceiling, zero raised bezel).

### F. Mastcam-Z (`150 mm` Pan + Tilt Camera Head)
* **Base:** Bolted at Front-Left bay `(-55, +95, +70)`.
* **Mast Column:** Hollow `16 × 16 mm` (or `Ø16 mm`) tube rising `~125 mm` to place the camera head center at `Z ≈ +220..+240 mm` (`150 mm` above the helipad). Internal `Ø10 mm` wire channel hides the `ESP32-CAM` 5 V/GND and Tilt SG90 cables.
* **Pan SG90:** Mounted at the top of the mast column (or base) driving a U-yoke (`±90°` yaw).
* **Tilt SG90:** Mounted on the side of the U-yoke tilting the camera housing (`-30°` down to `+45°` up).
* **Camera Head Box:** Fits `ESP32-CAM` (`40.5 × 27.0 × 12 mm`), front lens aperture (`Ø9.5 mm`), flash LED window, clear PCB Wi-Fi antenna zone, and a **removable rear cap (`2× M3` screws)** + bottom cable slot so the `ESP32-CAM` can slide out easily for FTDI / `ESP32-CAM-MB` flashing.

### G. Modular Printable Parts List (For Fusion 360 Assembly — NO Monolithic Print!)
> [!IMPORTANT]
> **Fusion 360 Modeling Rule:** Model **every item below as a separate Fusion 360 Component** so the rover is printed in small, flat-lying, low-support parts and assembled with `M3` screws and `623ZZ` bearings. Every single part must fit inside a **`200 × 200 mm`** build area (compatible with standard `220 × 220 mm` printers).

| # | Fusion 360 Component Name | Print Qty | Approx. Size (mm) | Notes |
| :---: | :--- | :---: | :---: | :--- |
| 1 | `Chassis_Front_Half` | 1 | `160 × 120 × 70` | Holds 2S 18650 pack, Mastcam-Z base, power switch |
| 2 | `Chassis_Rear_Half` | 1 | `160 × 120 × 70` | Holds L298N, 2× LM2596, 2× ESP32, Rocker Pivot bosses |
| 3 | `Chassis_Battery_Hatch` | 1 | `100 × 90 × 3` | Removable front-right top lid for battery access |
| 4 | `Rocker_Arm_L` / `Rocker_Arm_R` | 1 each | `~210 × 60 × 14` | Mirrored single-piece pair; rear SG90 mount, front bogie hinge & diff ear |
| 5 | `Bogie_Arm_L` / `Bogie_Arm_R` | 1 each | `~145 × 55 × 14` | Mirrored pair; front SG90 mount + fixed middle TT motor cage |
| 6 | `Steering_Fork_Top` + `Steering_Fork_Bottom_Cage` + `Steering_Trim_Disc` | 4 sets | `~45 × 40 × 50` | 4× identical/interchangeable C-brackets (`2× 623ZZ` + TT) + mechanical trim disc |
| 7 | `Differential_Bar` + `Diff_Tie_Rod` | 1 + 2 | `190 × 18 × 10` | Center bar + 2× `30 mm` linkage rods |
| 8 | `Helipad_Plate` *(optional if foam board/acrylic)* | 1 | `200 × 200 × 4` | Flat ribbed plate with 4× `Ø5.2 mm` IR holes & hinge tabs |
| 9 | `Helipad_Hinge_Standoffs` + `Switch_Riser` | 2 + 1 | `20 mm` tall | Sets exact `20 mm` gap above chassis roof |
| 10 | `Mast_Column` + `Mast_Pan_Yoke` + `Mast_Cam_Head` + `Mast_Cam_Rear_Cap` | 1 set | `150 mm` max | 4 small parts for 2-axis Pan/Tilt `ESP32-CAM` |

---

## 4. Bearing & Hardware Count (`623ZZ` + M3)

| Joint / Location | Qty | Bearings / Joint | Total `623ZZ` | Bolt Size |
| :--- | :---: | :---: | :---: | :--- |
| Corner Steering Knuckles (`FL, FR, RL, RR`) | 4 | 2 (top + bottom) | **8** | `M3 × 20 mm` + nyloc |
| Main Rocker-to-Chassis Pivots (`L, R`) | 2 | 2 (outer + inner) | **4** | `M3 × 25/30 mm` + nyloc |
| Bogie-to-Rocker Hinges (`L, R`) | 2 | 2 (spaced apart) | **4** | `M3 × 20 mm` + nyloc |
| Differential Bar Center Pivot | 1 | 2 (top + bottom) | **2** | `M3 × 20 mm` + nyloc |
| Spares | — | — | **2** | — |
| **Total Bearings** | **9 joints** | | **20** | |

*Additional Fasteners:* `12× M3 × 30 mm` (6 TT motors) + `~15× M3 × 10 mm` (L298N, LM2596, chassis/mast mounts) + `~40× M3 washers` + `~40× M3 nyloc nuts` + `12× M2` screws (included with SG90 servos).

---

## 5. Electrical Architecture, Power Tree & Pinout Map

### A. Power Distribution Tree (Zero-Brownout Design)
```text
[2S 18650 Pack: 7.4V nom / 8.4V full] ──► [Rocker Power Switch]
       │
       ├──► L298N (12V / Vin) ──► OUT1/2: 3× Left TT Motors (parallel)
       │                      ──► OUT3/4: 3× Right TT Motors (parallel)
       │
       ├──► LM2596 Buck #1 (tuned to 5.0V) ──► 6× SG90 Servos (4 Steering + 2 Mastcam-Z)
       │
       └──► LM2596 Buck #2 (tuned to 5.0V) ──► Rover ESP32 #1 (VIN/5V)
                                           ──► Rover ESP32 #2 (VIN/5V)
                                           ──► ESP32-CAM (5V)

*** ALL GND RAILS (Battery -, L298N GND, Buck #1/- #2 GND, ESP32 #1/#2, ESP32-CAM, Servos) TIED TOGETHER ***
```
> [!IMPORTANT]
> **Pre-Power Rule:** Adjust both `LM2596` modules to **5.00 V** using a multimeter *before* connecting any ESP32, ESP32-CAM, or SG90 servo. Do **not** use the L298N's onboard 5 V regulator.

### B. Rover ESP32 #1 — Drive, Steering, Mastcam-Z & Blynk RC
*All 6 SG90 servos are driven natively via ESP32 `ledcWrite()` at 50 Hz (zero unapproved external libraries).*

| Function | Component Pin | ESP32 #1 GPIO | Notes |
| :--- | :--- | :---: | :--- |
| **Left 3× TT Motors** | `L298N ENA / IN1 / IN2` | `25 / 26 / 27` | Low-freq PWM (`200–500 Hz`) for smooth low-speed TT torque |
| **Right 3× TT Motors** | `L298N ENB / IN3 / IN4` | `32 / 33 / 14` | Low-freq PWM (`200–500 Hz`) for smooth low-speed TT torque |
| **Steering Servos** | `FL / FR / RL / RR SG90` | `16 / 17 / 18 / 19` | `ledcWrite` 50 Hz; clamp `±45°` |
| **Mastcam-Z Servos** | `Pan / Tilt SG90` | `21 / 22` | `ledcWrite` 50 Hz |
| **Inter-ESP32 UART** | `TX → ESP32 #2 RX` / `RX ← ESP32 #2 TX` | `23 / 13` | `115200 baud` (`LAUNCH`, `ABORT`, `LOCK_WHEELS`) |

### C. Rover ESP32 #2 — Landing Pad IR Homing, Touchdown ISR & Drone Comms
*Uses **ADC1 pins exclusively** (`34, 35, 36, 39`) so Wi-Fi / ESP-NOW never conflicts with 4 kHz ADC Goertzel sampling.*

| Function | Component Pin | ESP32 #2 GPIO | Notes |
| :--- | :--- | :---: | :--- |
| **IR Photodiode — Front** | Anode + `R_load` (`2.2–4.7 kΩ` to GND) | `34` (ADC1_CH6) | Cathode to `3.3 V` (reverse-biased) |
| **IR Photodiode — Back** | Anode + `R_load` (`2.2–4.7 kΩ` to GND) | `35` (ADC1_CH7) | Cathode to `3.3 V` |
| **IR Photodiode — Left** | Anode + `R_load` (`2.2–4.7 kΩ` to GND) | `36` (ADC1_CH0) | Cathode to `3.3 V` |
| **IR Photodiode — Right** | Anode + `R_load` (`2.2–4.7 kΩ` to GND) | `39` (ADC1_CH3) | Cathode to `3.3 V` |
| **Touchdown Switch** | Micro-switch `COM → GND`, `NO → GPIO` | `25` | `INPUT_PULLUP`, `FALLING` Hardware ISR |
| **Inter-ESP32 UART** | `RX ← ESP32 #1 TX` / `TX → ESP32 #1 RX` | `23 / 13` | Crossed with ESP32 #1 |

### D. Drone Retrofit (`ESP32 Super Mini C3`, ~2.8 g Added)
* **`VL53L0X` ToF Altimeter:** Shared I²C bus with existing `MPU6050` (`GPIO 8 / 9`, `3.3 V`, `GND`).
* **1 kHz IR Homing Beacon (`TSAL6400` + NPN Booster):**
  * `Drone VBAT (3.7 V)` → `33 Ω` → `TSAL6400 Anode (+)` → `Cathode (-)` → `2N2222/S8050 Collector (C)`
  * `Free ESP32-C3 PWM GPIO` (1 kHz, 50% duty) → `1 kΩ` → `Base (B)`
  * `Emitter (E)` → `Drone GND`

---

## 6. Steering Control Modes (ESP32 #1)

| Mode | Front Wheels (`FL, FR`) | Rear Wheels (`RL, RR`) | Left / Right TT Motors | Use Case |
| :--- | :---: | :---: | :---: | :--- |
| **Straight** | `0° / 0°` | `0° / 0°` | Equal speed, same dir | Forward / Reverse driving |
| **Ackermann Curve** | `±θ_in / ±θ_out` | `∓θ_in / ∓θ_out` | Outer side slightly faster | Smooth turning while moving |
| **Point-Turn (In-Place)** | `+42° / -42°` | `-42° / +42°` | Opposite directions | Spin 360° in place (authentic *Perseverance* turn!) |
| **Landing Lock** | `0° / 0°` | `0° / 0°` | `PWM = 0` (locked via Mutex) | Stationary helipad during drone flight |

---

## 7. Quick Pre-CAD Physical Check (Before Final STL Export)
1. **Verify Your Existing 4 TT Motors:** Confirm whether they are standard **1:48 dual-shaft** (`22.5 × 37 × 18.5 mm` gearbox, `17.5 mm` M3 hole spacing) and order 2 matching ones.
2. **Test-Print 1 Corner First:** Print **1× Steering Knuckle + 1× Rocker Tip** first to verify `623ZZ` press-fit (`Ø10.20 mm`), `SG90` horn engagement, and `TT` motor fit before batch-printing all 4 corners.
3. **Deck Height Sync:** Once assembled, measure the exact floor-to-helipad height (~`13.5–14.5 cm`) and enter that offset into the drone's `VL53L0X` deck step-change handler in [landing_mechanism.md](file:///d:/College-Files/5th-term/IoT/Finpro/landing_mechanism.md).
