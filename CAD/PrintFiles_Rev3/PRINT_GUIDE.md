# Mars Rover Rev3 — Prusa MINI PETG Print Guide

Ready-to-print `.stl` and `.gcode` files exported from [`MarsRover_Rev3.f3d`](file:///C:/Users/Novanest/Documents/Fusion-Model/Mars-Rover/MarsRover_Rev3.f3d) and sliced for **Original Prusa MINI / MINI+ (Firmware 4.4.0, `180 × 180 × 180 mm`, `0.4 mm` brass nozzle)** using **IndoCart PETG Basic (`250°C` nozzle / `85°C` bed)** via **Bambu Studio CLI (`v02.09.02.62`)** and the verified presets in [`profiles/`](file:///C:/Users/Novanest/Documents/Fusion-Model/Mars-Rover/Rev3/profiles).

---

## 1. Complete Print Manifest (27 Unique Files → 36 Printed Pieces)

- **Unique Part Files:** `27` STLs + `27` G-codes
- **Total Printed Pieces (with `Print2x` / `Print4x` repeats):** **`36` pieces**
- **Estimated Total Print Time (all 36 pieces):** **`45h 33m 45s`** (`42h 58m 16s` for 1× each)
- **Estimated Total Filament (all 36 pieces):** **`546.86 g`** (~`0.55 kg` IndoCart PETG Basic; `526.69 g` for 1× each)

| # | STL (`stl/`) | G-Code (`gcode/`) | Qty | Oriented Size (mm) | Process Profile | Layers | Est. Time (1×) | Est. PETG (1×) |
| :-: | :--- | :--- | :-: | :---: | :--- | :-: | :-: | :-: |
| 1 | `04a_Rocker_Arm_L_MINI_Diag.stl` | `04a_Rocker_Arm_L_MINI_Diag_MINI_PETG.gcode` | 1× | `156.1 × 155.6 × 64.5` | Structural (`40%` + Sup) | 490 | `6h 38m 23s` | `87.59 g` |
| 2 | `04b_Rocker_Arm_R_MINI_Diag.stl` | `04b_Rocker_Arm_R_MINI_Diag_MINI_PETG.gcode` | 1× | `155.6 × 156.1 × 64.5` | Structural (`40%` + Sup) | 490 | `6h 36m 8s` | `87.58 g` |
| 3 | `05a_Bogie_Arm_L.stl` | `05a_Bogie_Arm_L_MINI_PETG.gcode` | 1× | `86.5 × 166.5 × 45.5` | Structural (`40%` + Sup) | 327 | `4h 33m 42s` | `58.84 g` |
| 4 | `05b_Bogie_Arm_R.stl` | `05b_Bogie_Arm_R_MINI_PETG.gcode` | 1× | `86.5 × 166.5 × 45.5` | Structural (`40%` + Sup) | 327 | `4h 35m 23s` | `58.81 g` |
| 5 | `06a_Steering_Fork_Top_L_Print2x.stl` | `06a_Steering_Fork_Top_L_Print2x_MINI_PETG.gcode` | **2×** | `27.5 × 24.0 × 5.0` | NoSupport (`40%`) | 25 | `17m 57s` | `2.37 g` |
| 6 | `06b_Steering_Fork_Top_R_Print2x.stl` | `06b_Steering_Fork_Top_R_Print2x_MINI_PETG.gcode` | **2×** | `27.5 × 24.0 × 5.0` | NoSupport (`40%`) | 25 | `17m 53s` | `2.37 g` |
| 7 | `06c_Steering_Fork_Cage_FL.stl` | `06c_Steering_Fork_Cage_FL_MINI_PETG.gcode` | 1× | `65.8 × 53.0 × 33.5` | Structural (`40%` + Sup) | 267 | `1h 32m 49s` | `21.99 g` |
| 8 | `06d_Steering_Fork_Cage_FR.stl` | `06d_Steering_Fork_Cage_FR_MINI_PETG.gcode` | 1× | `65.8 × 53.0 × 33.5` | Structural (`40%` + Sup) | 267 | `1h 32m 1s` | `22.04 g` |
| 9 | `06e_Steering_Fork_Cage_RL.stl` | `06e_Steering_Fork_Cage_RL_MINI_PETG.gcode` | 1× | `65.8 × 53.0 × 33.5` | Structural (`40%` + Sup) | 267 | `1h 32m 9s` | `21.99 g` |
| 10 | `06f_Steering_Fork_Cage_RR.stl` | `06f_Steering_Fork_Cage_RR_MINI_PETG.gcode` | 1× | `65.8 × 53.0 × 33.5` | Structural (`40%` + Sup) | 267 | `1h 32m 59s` | `21.97 g` |
| 11 | `06g_Steering_Trim_Disc_Print4x.stl` | `06g_Steering_Trim_Disc_Print4x_MINI_PETG.gcode` | **4×** | `24.0 × 33.3 × 6.3` | Structural (`40%` + Sup) | 40 | `18m 30s` | `2.36 g` |
| 12 | `07a_Differential_Bar_MINI_Diag45.stl` | `07a_Differential_Bar_MINI_Diag45_MINI_PETG.gcode` | 1× | `149.9 × 149.9 × 8.0` | NoSupport (`40%`) | 40 | `1h 51m 47s` | `20.74 g` |
| 13 | `07b_Diff_Tie_Rod_Print2x.stl` | `07b_Diff_Tie_Rod_Print2x_MINI_PETG.gcode` | **2×** | `9.0 × 29.0 × 5.0` | NoSupport (`40%`) | 25 | `11m 35s` | `1.32 g` |
| 14 | `09a_Helipad_Hinge_Standoff_L.stl` | `09a_Helipad_Hinge_Standoff_L_MINI_PETG.gcode` | 1× | `36.0 × 14.0 × 20.0` | Structural (`40%` + Sup) | 100 | `28m 3s` | `3.76 g` |
| 15 | `09b_Helipad_Hinge_Standoff_R.stl` | `09b_Helipad_Hinge_Standoff_R_MINI_PETG.gcode` | 1× | `36.0 × 14.0 × 20.0` | Structural (`40%` + Sup) | 100 | `27m 58s` | `3.76 g` |
| 16 | `09c_Helipad_Rear_Stop_Print2x.stl` | `09c_Helipad_Rear_Stop_Print2x_MINI_PETG.gcode` | **2×** | `14.0 × 14.0 × 17.5` | NoSupport (`40%`) | 88 | `19m 35s` | `2.72 g` |
| 17 | `09d_Switch_Riser.stl` | `09d_Switch_Riser_MINI_PETG.gcode` | 1× | `50.0 × 14.0 × 7.0` | NoSupport (`40%`) | 35 | `13m 44s` | `1.70 g` |
| 18 | `10b_Mast_Pan_Turret.stl` | `10b_Mast_Pan_Turret_MINI_PETG.gcode` | 1× | `42.0 × 42.0 × 40.5` | Structural (`40%` + Sup) | 205 | `1h 28m 24s` | `15.65 g` |
| 19 | `10c_Mast_Cam_Head.stl` | `10c_Mast_Cam_Head_MINI_PETG.gcode` | 1× | `54.0 × 34.0 × 57.0` | Structural (`40%` + Sup) | 301 | `2h 40m 9s` | `29.77 g` |
| 20 | `10d_Mast_Cam_Rear_Cap.stl` | `10d_Mast_Cam_Rear_Cap_MINI_PETG.gcode` | 1× | `54.0 × 34.0 × 22.3` | NoSupport (`40%`) | 111 | `49m 28s` | `7.43 g` |
| 21 | `11a_Rocker_Pivot_Boss_Plate_L.stl` | `11a_Rocker_Pivot_Boss_Plate_L_MINI_PETG.gcode` | 1× | `40.0 × 40.0 × 11.0` | Structural (`40%` + Sup) | 67 | `1h 0m 25s` | `10.48 g` |
| 22 | `11b_Rocker_Pivot_Boss_Plate_R.stl` | `11b_Rocker_Pivot_Boss_Plate_R_MINI_PETG.gcode` | 1× | `40.0 × 40.0 × 11.0` | Structural (`40%` + Sup) | 67 | `1h 0m 26s` | `10.48 g` |
| 23 | `11c_Diff_Pivot_Backing_Plate.stl` | `11c_Diff_Pivot_Backing_Plate_MINI_PETG.gcode` | 1× | `56.0 × 20.0 × 9.5` | NoSupport (`40%`) | 48 | `30m 27s` | `4.63 g` |
| 24 | `11d_Mastcam_Base_Backing_Plate.stl` | `11d_Mastcam_Base_Backing_Plate_MINI_PETG.gcode` | 1× | `40.0 × 40.0 × 4.0` | NoSupport (`40%`) | 20 | `34m 26s` | `5.91 g` |
| 25 | `11e_Rear_Switch_And_Stop_Backing_Plate.stl` | `11e_Rear_Switch_And_Stop_Backing_Plate_MINI_PETG.gcode` | 1× | `136.0 × 35.0 × 4.0` | NoSupport (`40%`) | 20 | `1h 20m 56s` | `16.12 g` |
| 26 | `11f_Helipad_Upper_Hinge_Leaf_Print2x.stl` | `11f_Helipad_Upper_Hinge_Leaf_Print2x_MINI_PETG.gcode` | **2×** | `30.0 × 27.5 × 9.5` | NoSupport (`40%`) | 47 | `19m 15s` | `2.49 g` |
| 27 | `11g_Front_Hinge_Backing_Plate_Print2x.stl` | `11g_Front_Hinge_Backing_Plate_Print2x_MINI_PETG.gcode` | **2×** | `36.0 × 15.0 × 3.0` | NoSupport (`40%`) | 15 | `13m 44s` | `1.82 g` |

---

## 2. Rev3 Cardboard-Hybrid & Prusa MINI Engineering Notes

1. **Cardboard Parts Excluded (Not Exported or Sliced):**
   - `01_Chassis_Front_Half`, `02_Chassis_Rear_Half`, `08_Helipad_Plate`, and `10a_Mast_Column` are marked `Cardboard_Brown` in `MarsRover_Rev3.f3d` and intentionally excluded from 3D printing (`03_Chassis_Battery_Hatch` was removed in Rev3).
   - Non-printable reference assemblies also excluded: `97_Hot_Glue_Zones_DO_NOT_PRINT`, `98a_Bearings_623ZZ_DO_NOT_PRINT`, `98b_Fasteners_Screws_Nuts_DO_NOT_PRINT`, `99a_Reference_Wheels_DO_NOT_PRINT`, and `99b_Reference_Hardware_DO_NOT_PRINT`.
2. **Cardboard Reinforcement & Hinge Plates (`11a`–`11g`):**
   - **`11a` / `11b` Rocker Pivot Boss Plates:** Oriented flat on their `446 mm²` outer faces (`40 × 40 × 11 mm`) so the `623ZZ` bearing bores print vertically in XY for maximum roundness.
   - **`11c` Diff Pivot Backing Plate & `11d`–`11e`, `11g` Backing Plates:** Print flat with zero supports (`NoSupport 40%`).
   - **`11f_Helipad_Upper_Hinge_Leaf_Print2x` (2×):** Flipped `180°` upside-down (`565 mm²` flat plate on bed) so the hinge ear builds straight upward without supports.
3. **Diagonal Bed Fits (`180 × 180 mm`):**
   - **`04a_Rocker_Arm_L_MINI_Diag` & `04b_Rocker_Arm_R_MINI_Diag`:** Laid flat on their `3,373 mm²` inner side faces and rotated diagonally (`48.5°` / `41.5°`), giving `~156 × 156 × 64.5 mm` footprints cleanly inside `0..180 mm`.
   - **`07a_Differential_Bar_MINI_Diag45` (`196 mm` span):** Pre-rotated `45°` around Z (`149.9 × 149.9 × 8.0 mm`), fitting flat with zero supports.

---

## 3. Verified Prusa MINI Firmware & PEI Bed Prep

All 27 `.gcode` files were verified against `Prusa_Profile-Reference-only.md`:
- **Firmware 4.4.0 Safeguards:** `M83` relative extrusion, `M104 S170` / `M109 R170` no-ooze probe temp during `G28`/`G29`, `M140 S85` / `M190 S85` bed, `M104 S250` / `M109 S250` hotend, `M200 D0`, `M221 S100` (zero `M221 S95`), `M900 K0.2` Linear Advance, `0` `M639` commands, `0` helical/spiral `G2`/`G3` (`Z`/`P`) moves, and all toolpaths strictly inside `X/Y/Z ∈ [0, 180] mm`.
- **Bed Prep (`85°C` IndoCart PETG Basic):**
  - **Textured or Satin PEI Sheet:** Clean thoroughly with 90%+ IPA before printing; let cool below `40°C` for effortless release.
  - **Smooth PEI Sheet:** Apply a thin layer of washable PVP glue stick before printing at `85°C` so PETG does not bond permanently to the smooth PEI film.
