# Mars Rover Master Design Specification (CAD, Mechanical & Electronics)

> **Purpose:** Single source of truth for **Fusion 360 CAD modeling**, 3D printing, mechanical assembly, power distribution, and firmware pinouts for the *Perseverance*-inspired Mars Rover. Pairs with [landing_mechanism.md](file:///d:/College-Files/5th-term/IoT/Finpro/landing_mechanism.md) and [context.md](file:///d:/College-Files/5th-term/IoT/Finpro/context.md).

---

## 1. Locked System Scope & Design Decisions

* **Locomotion:** 6-Wheel Drive (`6×` Yellow TT geared motors, 3 left in parallel + 3 right in parallel via `1× L298N`) on a **NASA *Perseverance*-style Rocker-Bogie suspension** with a **mechanical differential bar**.
* **Steering:** **4-Corner Independent Steering** (`FL, FR, RL, RR`) using `4× SG90` micro servos + **double-bearing (`623ZZ`) steering knuckles** (bearings carry all vertical/side loads; servos only twist the wheels). Middle wheels (`ML, MR`) are fixed straight.
* **Mastcam-Z:** Front-left **15 cm tall mast** with **2-axis Pan + Tilt** (`2× SG90`) housing an `ESP32-CAM` live MJPEG stream.
* **Helipad:** Flat **`200 × 200 mm`** landing deck raised **`20 mm`** above the chassis roof (giving clearance for the differential bar, rear steering wheels, touchdown micro-switch, and IR wires), hinged at its front edge onto a **long-lever micro-switch** for instant drone touchdown detection.
* **Compute Split:** **2× Basic ESP32** (`ESP32 #1` = Drive + Steering + Mastcam-Z + Blynk RC; `ESP32 #2` = 4× IR Goertzel Homing + Touchdown ISR + Drone Comms) + **`1× ESP32-CAM`** (Mastcam-Z). *No extra environmental sensors.*
* **Fabrication (Rev 3 Hybrid — `3 mm` PVC Foam Board + Prusa MINI PETG):**
  * **3D-Printed PETG (`CAD/PrintFiles_Rev3/`, `45h 34m`, `546.9 g`):** Precision mechanical parts—rocker-bogie arms, steering knuckles & TT motor cages, differential bar & tie-rods, helipad clevis standoffs/stops/switch riser, Mastcam-Z pan turret & camera head, plus bolt-on cardboard/PVC-board reinforcement plates (`11_Cardboard_Reinforcement_Plates_PRINT`).
  * **`3 mm` PVC Foam Board (Brown in `MarsRover_Rev3.f3d` — NOT 3D-printed):** Hollow `160 × 240 × 70 mm` main chassis box (`01`+`02`), 100% flat `200 × 200 mm` helipad (`08`), and `~120 mm` square mast column (`10a`). Cuts cleanly with a utility knife; bond structural joints with super glue (`Lem Korea`) + hot-glue corner gussets.
* **Estimated Total Mass:** **~1.1 – 1.3 kg** (`~547 g` PETG + `~150 g` PVC foam board + `~550 g` motors/battery/electronics/bearings + `65 g` landed drone).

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
| **Differential Bar Center Pivot** | `M3` shaft + `2× 623ZZ` | `X = 0`, `Y = -30`, `Z = +70..+82` (clear of all 4 helipad columns) |
| **Helipad Standoff Gap** | `20 mm` clear gap | `Z = +70..+90` (above chassis roof) |
| **Helipad Landing Plate** | `200 (W) × 200 (L) × 4 (T)` | `X: -100..+100`, `Y: -180..+20`, `Z: +90..+94` |
| **Helipad Overhangs** | `20 mm` L/R, `60 mm` Rear | `140 mm` (70%) supported above main chassis |
| **Total Helipad Deck Height** | `~139 mm` above floor | `Z = +94` (`94 + 45 = 139 mm` from floor) |
| **Exposed Front Bay** | `160 (W) × 100 (L)` | `X: -80..+80`, `Y: +20..+120`, `Z = +70` |
| **Mastcam-Z Base Mount** | Front-Left corner | `X = -55`, `Y = +95`, `Z = +70` |
| **Mastcam-Z Height** | `150 mm` above helipad | Top of camera head at `Z ≈ +240 mm` |

### B. Verified Zero-Collision Clearances
1. **Corner Steering vs. Chassis Wall:** Chassis outer wall is at `X = ±80 mm`; steering pivot axis is at `X = ±135 mm` (`55 mm` offset). At full `±45°` lock, the inner corner of the `Ø65 × 26 mm` wheel reaches `X ≈ ±103 mm` → **23 mm clear of the chassis wall** and **3 mm horizontally clear of the `X = ±100 mm` helipad edge**.
2. **Rear Steering Servos vs. 60 mm Rear Helipad Overhang:** Steering servo tops sit around `Z ≈ +60..+68 mm`, while the underside of the helipad is at `Z = +90 mm` → **≥ 22 mm vertical clearance** even when the rear rocker arm articulates upward over bumps.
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
  * Pivots centrally on top of the rear chassis bridge at `(0, -30, +70)` using **2× `623ZZ`** bearings on a vertical M3 post, and spans **`X = -92 mm` to `+92 mm`** (extending `12 mm` past the `±80 mm` chassis wall, still inside the `±100 mm` helipad). Leaves `> 25 mm` horizontal clearance from the front helipad hinge columns (`Y = +18`) and `> 55 mm` from the rear support columns (`Y = -108`) even at `±15°` rotation, plus `10 mm` vertical air gap below the helipad (`Z = +90`).
  * Two **`~30 mm` rigid M3 tie-rods** (more durable than PLA living hinges) connect the differential bar ends at `(±92, -30, +75)` forward and slightly down to linkage ears on the Left and Right Main Rocker Arms at `(±92, -10, +58)` (`28 mm` above the rocker pivot).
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

### D. Main Chassis Box (`160 × 240 × 70 mm`, Rev 3 `3 mm` PVC Foam Board) & Packaging
* **Simple Hollow Box (`3 mm` PVC Foam Board, `01` + `02` Brown):** Cut and glue a single hollow `160 × 240 × 70 mm` box (`3 mm` walls, solid flat front roof `Y = +10..+120`, middle differential bridge `Y = -38..-22`, and rear bridge `Y = -115..-80`) with small triangular corner gussets inside for stiffness. All internal cradles, standoffs, split flanges, and the separate battery hatch were removed in Rev 3.
* **Bolt & Bearing Reinforcements (`11_Cardboard_Reinforcement_Plates_PRINT`):**
  * **`11a`/`11b` `Rocker_Pivot_Boss_Plate_L/R` (Required):** `40 × 40 mm` inside clamping flange + `11 mm` dual-`623ZZ` bearing boss (`Y = -10, Z = 44`) that fits through a `22 × 24 mm` window cut in each side wall (`4× M3` flange bolts + glue).
  * **`11c` `Diff_Pivot_Backing_Plate` (Required):** `56 × 20 × 4 mm` backing plate under the middle bridge (`Z = 62..66`) with integrated `Ø6.0 mm` bearing seat collar up to `Z = 71.5`.
  * **`11d`/`11e`/`11g` Backing Plates (Optional if hot-gluing/super-gluing):** Under Mastcam-Z base, rear switch/stops, and front hinge bases.
* **Maintenance Access:** Flipping up the front-hinged helipad opens the entire middle/rear interior for instant access to the **2S 18650 battery**, `ESP32` USB ports, `L298N`, and `LM2596` adjustment screws.
* **Cable Routing & Power Switch:** Cut `12 × 8 mm` wire-entry slots on both side walls at `Y = -45, Z = +48`, and a `19.2 × 13.0 mm` cutout on the **Left Front Side Wall (`X = -80, Y = +85, Z = +45`)** for the KCD1-101 Rocker Power Switch.
* **Internal Components (Velcro / Foam Tape on Flat Floor — `97_Hot_Glue_Zones_DO_NOT_PRINT`):** Mount the `2S 18650` holder, `L298N`, `2× LM2596` bucks, and `2× ESP32` perfboard directly onto the flat floor with Velcro or double-sided foam tape (slide the battery forward or back as needed to tune pitch balance).

### E. Floating `200 × 200 mm` Helipad & Touchdown Mechanism (Rev 3 Flat-Sheet Hinge)
* **Plate (`08_Helipad_Plate` — Brown):** 100% flat **`200 × 200 × 3–4 mm` PVC foam board** sheet (`Z = 90..94 mm`) with 4× `Ø5.2 mm` flush IR photodiode holes `(0, +14)`, `(0, -174)`, `(-94, -80)`, `(+94, -80)` and 4× optional downwash vent slots.
* **Front Hinge (`Y = +18 mm`, Rev 3):** Two 3D-printed **`11f_Helipad_Upper_Hinge_Leaf`** T-brackets (`30 × 17 × 3 mm` flat foot) glue/bolt flat to the underside of the helipad (`Y = -5..+12, Z = 87..90 mm`) and extend forward into the `09a/09b` clevis standoffs on horizontal `M3` hinge pins (`Z = 85.0 mm`), pivoting `0°..90°` up and `1.5–2.0 mm` down.
* **Touchdown Micro-Switch (`Omron V-156-1C25`):** Mounted on `09d_Switch_Riser` at `(0, -90)` (`22.2 mm` M3 pitch at `Z = 68.0 mm`, clicks at `Z = 88.7 mm`) flanked by two `09c_Helipad_Rear_Stop` columns (`Z = 88.5 mm` stop).

### F. Mastcam-Z (`150 mm` Working 2-Axis Pan + Tilt Assembly)
*Modeled as 4 distinct moving/mating parts (inspired by the cylindrical collar + side-mounted tilt servo layout) so both **Pan (Z-axis)** and **Tilt (X-axis)** rotate freely with zero interference:*
1. **Stationary Mast Column & Pan Servo Collar (`Mast_Column`):**
   * Bolted at Front-Left bay `(-55, +95, +70)` via a `34 × 34 × 4 mm` base flange (`4× M3 × 10 mm`).
   * Hollow cylindrical column (`Ø20 mm` OD, `Ø12 mm` ID wire channel) rising from `Z = +74 mm` to `Z = +165 mm`.
   * Top flares into a **cylindrical Pan Servo Collar (`Ø36 mm` OD × `28 mm` tall, `Z = +165..+193 mm`)** containing an internal screw-down pocket (`23.2 × 12.6 mm`, `2× Ø2.0 mm` holes at `27.5 mm` spacing) that holds **`SG90 #1 (Pan)` upright** with its output spline centered at `(-55, +95, +195)` pointing straight `+Z`.
2. **Rotating Pan Turret & Tilt Servo Bracket (`Mast_Pan_Turret`):**
   * Circular turntable base (`Ø32 × 5 mm`, sitting at `Z = +194..+199 mm` with a **`1.0 mm` axial clearance gap** above `Mast_Column` so it spins freely `±90°` around `Z`). Underside has a `4.0 × 1.8 mm` recessed SG90 horn slot locked onto the Pan SG90 shaft.
   * Rising from the turntable (`Z = +199..+228 mm`) is an upright **Tilt Servo Bracket** holding **`SG90 #2 (Tilt)` vertically** inside a `23.2 × 12.6 mm` cutout (`2× Ø2.0 mm` screw holes), with its **horizontal output spline** centered at `Z = +218 mm` pointing sideways (`+X` axis) + a matching opposing passive `Ø3.3 mm` `M3` pivot ear spaced `36 mm` apart along `X` for wobble-free support.
3. **Tilting Mastcam-Z Camera Head (`Mast_Cam_Head` + `Mast_Cam_Rear_Cap`):**
   * Two downward yoke cheeks (`36 mm` inner span) drop from the bottom of the camera head to mate with the **Tilt SG90 horizontal horn** (`4.0 × 1.8 mm` recessed slot on the `+X` cheek) and the opposing `M3` passive pivot bolt (`-X` cheek) at `Z = +218 mm`.
   * **Tilt Clearance:** Bottom of the head sits at `Z = +206 mm` (`7 mm` above the turntable) with chamfered rear underside so the head tilts cleanly **`-30°` down to `+45°` up** without hitting `Mast_Pan_Turret`.
   * **Head Silhouette & `ESP32-CAM` Cavity:** *Perseverance*-style stepped camera head (`54 mm W × 32 mm D × 36 mm H`, top at `Z ≈ +242 mm`), internal cavity for `ESP32-CAM` (`40.5 × 27.0 × 12 mm`), raised front circular lens bezel (`Ø14 mm` OD, `Ø9.5 mm` lens aperture), flash LED window, unobstructed PCB Wi-Fi antenna zone, and a **removable rear cap (`Mast_Cam_Rear_Cap`, `2× M3` screws)** + rear wire-exit slot for FTDI / `ESP32-CAM-MB` flashing.

### G. Rev 3 Modular Parts List (`CAD/Exports/MarsRover_Rev3.f3d` & `CAD/PrintFiles_Rev3/`)
> [!IMPORTANT]
> **Rev 3 Hybrid Build (`180 × 180 mm` Prusa MINI Ready):** All **Brown** components (`01`, `02`, `08`, `10a`) are cut from **`3 mm` PVC Foam Board** (not 3D-printed). Only precision mechanical parts + bolt-on reinforcement plates are 3D-printed in PETG (**`27` unique STLs → `36` pieces, `45h 34m`, `546.9 g`** — see `CAD/PrintFiles_Rev3/PRINT_GUIDE.md`).

| # | Component Group | Material | Qty | Notes |
| :---: | :--- | :---: | :---: | :--- |
| `01`–`02` | `Chassis_Front_Half` + `Chassis_Rear_Half` | **3 mm PVC Foam Board** | 1 box | Empty `160 × 240 × 70 mm` box (Brown — DO NOT PRINT) |
| `04` | `04a/04b_Rocker_Arm_L/R_MINI_Diag` | **3D-Printed PETG** | 1 each | Diagonal fit on `180 × 180 mm` bed (`~87.6 g` each) |
| `05` | `05a/05b_Bogie_Arm_L/R` | **3D-Printed PETG** | 1 each | Front SG90 mount + fixed middle TT motor mount (`~58.8 g` each) |
| `06` | `06a`–`06g` Steering Knuckles & Trim Discs | **3D-Printed PETG** | 4 sets | **Print 1× FL test-fit (`06a`+`06c`+`06g`) first!** |
| `07` | `07a_Differential_Bar` + `07b_Diff_Tie_Rod` | **3D-Printed PETG** | 1 + 2 | Pre-rotated `45°` for Prusa MINI (`20.7 g` + `2× 1.3 g`) |
| `08` | `08_Helipad_Plate` | **3 mm PVC Foam Board** | 1 | Flat `200 × 200 mm` sheet (Brown — DO NOT PRINT) |
| `09` | `09a`–`09d` Helipad Standoffs, Stops & Switch Riser | **3D-Printed PETG** | 5 pcs | Front clevises, rear stops, recessed `V-156-1C25` bracket |
| `10a` | `10a_Mast_Column` | **3 mm PVC Foam Board / Ø20 PVC pipe** | 1 | Hollow `~120 mm` column (Brown — DO NOT PRINT) |
| `10b`–`10d` | `Mast_Pan_Turret`, `Mast_Cam_Head`, `Mast_Cam_Rear_Cap` | **3D-Printed PETG** | 3 pcs | Working 2-axis Pan/Tilt `ESP32-CAM` head (`~53 g` total) |
| `11a`–`11g` | `11_Cardboard_Reinforcement_Plates_PRINT` | **3D-Printed PETG** | 9 pcs | Rocker bearing bosses (`11a/b`), diff backing (`11c`), flat-sheet helipad hinge leaves (`11f` 2×); `11d/e/g` optional if gluing |
| `97`–`99` | `Hot_Glue_Zones`, `Bearings`, `Fasteners`, `Wheels`, `Hardware` | **Reference Only** | — | **DO NOT PRINT** (Red = hot glue/Velcro zones) |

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
