# Mars Rover Rev2 — Prusa MINI PETG Print Guide

Ready-to-print `.stl` and `.gcode` files exported from [`MarsRover_Rev2.f3d`](file:///C:/Users/Novanest/Documents/Fusion-Model/Mars-Rover/MarsRover_Rev2.f3d) and sliced for **Original Prusa MINI / MINI+ (Firmware 4.4.0, `180 × 180 × 180 mm`, `0.4 mm` brass nozzle)** using **IndoCart PETG Basic (`250°C` nozzle / `85°C` bed)** via **Bambu Studio CLI (`v02.09.02.62`)** and the verified presets in [`profiles/`](file:///C:/Users/Novanest/Documents/Fusion-Model/Mars-Rover/Rev2/profiles).

---

## 1. Complete Print Manifest (28 Unique Files → 35 Printed Pieces)

- **Unique Part Files:** `28` STLs + `28` G-codes
- **Total Printed Pieces (with `Print2x` / `Print4x` repeats):** **`35` pieces**
- **Estimated Total Print Time (all 35 pieces):** **`89h 46m 1s`** (`87h 43m 31s` for 1× each)
- **Estimated Total Filament (all 35 pieces):** **`1,150.60 g`** (~`1.15 kg` IndoCart PETG Basic; `1,134.74 g` for 1× each)

| # | STL (`stl/`) | G-Code (`gcode/`) | Qty | Oriented Size (mm) | Process Profile | Layers | Est. Time (1×) | Est. PETG (1×) |
| :-: | :--- | :--- | :-: | :---: | :--- | :-: | :-: | :-: |
| 1 | `01_Chassis_Front_Half.stl` | `01_Chassis_Front_Half_MINI_PETG.gcode` | 1× | `160.0 × 120.0 × 70.0` | Base (`25%` + Sup) | 350 | `14h 37m 56s` | `199.28 g` |
| 2 | `02_Chassis_Rear_Half.stl` | `02_Chassis_Rear_Half_MINI_PETG.gcode` | 1× | `160.0 × 120.0 × 71.5` | Base (`25%` + Sup) | 357 | `14h 38m 24s` | `199.18 g` |
| 3 | `03_Chassis_Battery_Hatch.stl` | `03_Chassis_Battery_Hatch_MINI_PETG.gcode` | 1× | `94.0 × 90.0 × 2.2` | NoSupport (`40%`) | 11 | `1h 29m 42s` | `21.95 g` |
| 4 | `04a_Rocker_Arm_L_MINI_Diag.stl` | `04a_Rocker_Arm_L_MINI_Diag_MINI_PETG.gcode` | 1× | `156.1 × 155.6 × 64.5` | Structural (`40%` + Sup) | 490 | `6h 38m 19s` | `87.61 g` |
| 5 | `04b_Rocker_Arm_R_MINI_Diag.stl` | `04b_Rocker_Arm_R_MINI_Diag_MINI_PETG.gcode` | 1× | `155.6 × 156.1 × 64.5` | Structural (`40%` + Sup) | 490 | `6h 36m 8s` | `87.58 g` |
| 6 | `05a_Bogie_Arm_L.stl` | `05a_Bogie_Arm_L_MINI_PETG.gcode` | 1× | `86.5 × 166.5 × 45.5` | Structural (`40%` + Sup) | 327 | `4h 33m 39s` | `58.84 g` |
| 7 | `05b_Bogie_Arm_R.stl` | `05b_Bogie_Arm_R_MINI_PETG.gcode` | 1× | `86.5 × 166.5 × 45.5` | Structural (`40%` + Sup) | 327 | `4h 35m 23s` | `58.81 g` |
| 8 | `06a_Steering_Fork_Top_L_Print2x.stl` | `06a_Steering_Fork_Top_L_Print2x_MINI_PETG.gcode` | **2×** | `27.5 × 24.0 × 5.0` | NoSupport (`40%`) | 25 | `17m 57s` | `2.37 g` |
| 9 | `06b_Steering_Fork_Top_R_Print2x.stl` | `06b_Steering_Fork_Top_R_Print2x_MINI_PETG.gcode` | **2×** | `27.5 × 24.0 × 5.0` | NoSupport (`40%`) | 25 | `17m 53s` | `2.37 g` |
| 10 | `06c_Steering_Fork_Cage_FL.stl` | `06c_Steering_Fork_Cage_FL_MINI_PETG.gcode` | 1× | `65.8 × 53.0 × 33.5` | Structural (`40%` + Sup) | 267 | `1h 32m 49s` | `21.99 g` |
| 11 | `06d_Steering_Fork_Cage_FR.stl` | `06d_Steering_Fork_Cage_FR_MINI_PETG.gcode` | 1× | `65.8 × 53.0 × 33.5` | Structural (`40%` + Sup) | 267 | `1h 32m 1s` | `22.04 g` |
| 12 | `06e_Steering_Fork_Cage_RL.stl` | `06e_Steering_Fork_Cage_RL_MINI_PETG.gcode` | 1× | `65.8 × 53.0 × 33.5` | Structural (`40%` + Sup) | 267 | `1h 32m 9s` | `21.99 g` |
| 13 | `06f_Steering_Fork_Cage_RR.stl` | `06f_Steering_Fork_Cage_RR_MINI_PETG.gcode` | 1× | `65.8 × 53.0 × 33.5` | Structural (`40%` + Sup) | 267 | `1h 32m 59s` | `21.97 g` |
| 14 | `06g_Steering_Trim_Disc_Print4x.stl` | `06g_Steering_Trim_Disc_Print4x_MINI_PETG.gcode` | **4×** | `24.0 × 33.3 × 6.3` | Structural (`40%` + Sup) | 40 | `18m 30s` | `2.36 g` |
| 15 | `07a_Differential_Bar_MINI_Diag45.stl` | `07a_Differential_Bar_MINI_Diag45_MINI_PETG.gcode` | 1× | `149.9 × 149.9 × 8.0` | NoSupport (`40%`) | 40 | `1h 51m 47s` | `20.74 g` |
| 16 | `07b_Diff_Tie_Rod_Print2x.stl` | `07b_Diff_Tie_Rod_Print2x_MINI_PETG.gcode` | **2×** | `9.0 × 29.0 × 5.0` | NoSupport (`40%`) | 25 | `11m 35s` | `1.32 g` |
| 17 | `08a_Helipad_Quad_FL.stl` | `08a_Helipad_Quad_FL_MINI_PETG.gcode` | 1× | `115.0 × 87.5 × 13.5` | NoSupport (`40%`) | 67 | `3h 6m 39s` | `39.08 g` |
| 18 | `08b_Helipad_Quad_FR.stl` | `08b_Helipad_Quad_FR_MINI_PETG.gcode` | 1× | `85.0 × 87.5 × 13.5` | NoSupport (`40%`) | 67 | `2h 23m 19s` | `29.58 g` |
| 19 | `08c_Helipad_Quad_RL.stl` | `08c_Helipad_Quad_RL_MINI_PETG.gcode` | 1× | `115.0 × 115.0 × 11.0` | NoSupport (`40%`) | 55 | `3h 57m 18s` | `50.97 g` |
| 20 | `08d_Helipad_Quad_RR.stl` | `08d_Helipad_Quad_RR_MINI_PETG.gcode` | 1× | `85.0 × 115.0 × 11.0` | NoSupport (`40%`) | 55 | `3h 0m 57s` | `38.35 g` |
| 21 | `09a_Helipad_Hinge_Standoff_L.stl` | `09a_Helipad_Hinge_Standoff_L_MINI_PETG.gcode` | 1× | `36.0 × 14.0 × 20.0` | Structural (`40%` + Sup) | 100 | `28m 3s` | `3.76 g` |
| 22 | `09b_Helipad_Hinge_Standoff_R.stl` | `09b_Helipad_Hinge_Standoff_R_MINI_PETG.gcode` | 1× | `36.0 × 14.0 × 20.0` | Structural (`40%` + Sup) | 100 | `27m 58s` | `3.76 g` |
| 23 | `09c_Helipad_Rear_Stop_Print2x.stl` | `09c_Helipad_Rear_Stop_Print2x_MINI_PETG.gcode` | **2×** | `14.0 × 14.0 × 17.5` | NoSupport (`40%`) | 88 | `19m 35s` | `2.72 g` |
| 24 | `09d_Switch_Riser.stl` | `09d_Switch_Riser_MINI_PETG.gcode` | 1× | `50.0 × 14.0 × 7.0` | NoSupport (`40%`) | 35 | `13m 44s` | `1.70 g` |
| 25 | `10a_Mast_Column.stl` | `10a_Mast_Column_MINI_PETG.gcode` | 1× | `50.0 × 50.0 × 122.0` | Structural (`40%` + Sup) | 905 | `6h 30m 45s` | `81.57 g` |
| 26 | `10b_Mast_Pan_Turret.stl` | `10b_Mast_Pan_Turret_MINI_PETG.gcode` | 1× | `42.0 × 42.0 × 40.5` | Structural (`40%` + Sup) | 205 | `1h 28m 24s` | `15.65 g` |
| 27 | `10c_Mast_Cam_Head.stl` | `10c_Mast_Cam_Head_MINI_PETG.gcode` | 1× | `54.0 × 34.0 × 57.0` | Structural (`40%` + Sup) | 301 | `2h 40m 10s` | `29.77 g` |
| 28 | `10d_Mast_Cam_Rear_Cap.stl` | `10d_Mast_Cam_Rear_Cap_MINI_PETG.gcode` | 1× | `54.0 × 34.0 × 22.3` | NoSupport (`40%`) | 111 | `49m 28s` | `7.43 g` |

> **Excluded Reference Components (not exported):** `98a_Bearings_623ZZ_DO_NOT_PRINT`, `98b_Fasteners_Screws_Nuts_DO_NOT_PRINT`, `99a_Reference_Wheels_DO_NOT_PRINT`, `99b_Reference_Hardware_DO_NOT_PRINT`.

---

## 2. Prusa MINI Fit & Engineering Notes

1. **Diagonal Bed Fits (`180 × 180 mm`):**
   - **`04a_Rocker_Arm_L_MINI_Diag` & `04b_Rocker_Arm_R_MINI_Diag`:** Laid flat on their `3,373 mm²` inner side faces and rotated diagonally (`48.5°` / `41.5°`), giving `~156 × 156 × 64.5 mm` footprints cleanly inside `0..180 mm`.
   - **`07a_Differential_Bar_MINI_Diag45` (`196 mm` span):** Pre-rotated `45°` around Z (`149.9 × 149.9 × 8.0 mm`), fitting flat with zero supports.
2. **4-Quadrant Helipad (`08a`–`08d`) Split & Assembly:**
   - The full `200.0 × 202.5 × 13.5 mm` `08_Helipad_Plate` exceeds the `180 × 180 mm` Prusa MINI bed in every orientation, so it was split along **offset planes `X = +15.0 mm` and `Y = -65.0 mm`** to avoid all 4 IR photodiode holes (`Ø5.3 mm` at `(0, +14)`, `(0, -174)`, `(-94, -80)`, `(+94, -80)`), both front hinge ears, the differential bar, the touchdown micro-switch, and both rear stops.
   - All 4 quadrants print **upside-down** (flat top deck against the PEI sheet) with zero supports.
   - **Assembly Hardware:** Bolt the mating `4.0 mm`-thick underside flange ribs (`Z = 83..90 mm`) together using **`9× M3 × 10 mm` screws + `M3` nuts** (4 along the `X = +15 mm` seam, 5 along the `Y = -65 mm` seam) to restore the exact `200 × 200 mm` rigid landing deck.
3. **Steering Knuckle Repeat Counts:**
   - `06a_Steering_Fork_Top_L_Print2x` (**2×**, used on `FL` & `RL`) and `06b_Steering_Fork_Top_R_Print2x` (**2×**, used on `FR` & `RR`).
   - `06g_Steering_Trim_Disc_Print4x` (**4×**, shared across all 4 corners).
   - `06c`–`06f` Steering Fork Cages are printed **1× each** (`FL`, `FR`, `RL`, `RR`), laid flat on their `1,680 mm²` side faces.

---

## 3. Verified Prusa MINI Firmware & PEI Bed Prep

All 28 `.gcode` files were verified against `Prusa_Profile-Reference.md`:
- **Firmware 4.4.0 Safeguards:** `M83` relative extrusion, `M104 S170` / `M109 R170` no-ooze probe temp during `G28`/`G29`, `M140 S85` / `M190 S85` bed, `M104 S250` / `M109 S250` hotend, `M200 D0`, `M221 S100` (zero `M221 S95`), `M900 K0.2` Linear Advance, `0` `M639` commands, `0` helical/spiral `G2`/`G3` moves, and all toolpaths strictly inside `X/Y/Z ∈ [0, 180] mm`.
- **Bed Prep (`85°C` IndoCart PETG Basic):**
  - **Textured or Satin PEI Sheet:** Clean thoroughly with 90%+ IPA before printing; let cool below `40°C` for effortless release.
  - **Smooth PEI Sheet:** Apply a thin layer of washable PVP glue stick before printing at `85°C` so PETG does not bond permanently to the smooth PEI film.
