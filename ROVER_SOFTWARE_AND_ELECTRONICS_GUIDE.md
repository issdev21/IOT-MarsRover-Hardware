# Mars Rover Software & Electronics Guide (Zero-Guesswork Edition)

> **Written so you NEVER have to guess:** Every step tells you **which wire to grab**, **how long to cut it**, **which exact metal pad/pin End A and End B touch**, and **how to connect it** (solder, screw, or plug in) — plus exact **PlatformIO (`pio`)** upload commands!
>
> **Live Firmware Repo:** [`issdev21/IOT8-MarsRover-Ingenuity`](https://github.com/issdev21/IOT8-MarsRover-Ingenuity) (local clone: `IOT8-MarsRover-Ingenuity/`, configured with [platformio.ini](file:///d:/College-Files/5th-term/IoT/Finpro/IOT8-MarsRover-Ingenuity/platformio.ini)).

---

## 📊 Live Progress Dashboard (Updated 21 Dec 2026)

### **Rover Electronics & Software Progress: `~85%` Complete**
*(Full Project including Drone Retrofit & Autonomous Landing: `~65%` Complete)*

| Phase | Scope | Status | Progress |
| :--- | :--- | :---: | :---: |
| **Phase 1** | Power Tree (`2S 18650` + DC Barrel Jack + `KCD1-101` + `L298N` + Dual `LM2596`) | ✅ Done | **100%** |
| **Phase 2** | `6×` Yellow TT Motors wired to `L298N OUT1–OUT4` & spin-verified (`bench_wheel_seq`) | ✅ Done | **100%** |
| **Phase 3** | Green Perfboard (`Row 15`, `Row 11`, `Row 7` beep-verified) + `ESP32 #1` + `6× SG90` verified (`bench_servo_test`) | ✅ Done | **100%** |
| **Phase 4** | `ESP32 #2` + `4×` 940 nm IR Photodiodes (`4.7 kΩ`) + Omron `V-156-1C25` + UART (`bench_ir_cal` passed & `rover_esp32_2` flashed) | ✅ Done | **100%** |
| **Phase 5** | `ESP32-CAM` Mastcam-Z (`rover_cam`) flash, test & mount *(Multi-WiFi Ch 1–13 ready!)* | ⏳ Pending | **0%** |
| **Phase 6** | Neatly mount battery (Velcro) & boards (foam tape) inside PVC chassis box | ⏳ Pending | **0%** |
| **Phase 7** | PlatformIO (`pio`) + Multi-WiFi Blynk Live RC + Anti-Brownout Tuning | 🔄 **In Progress** | **85%** |

### 🔥 What We Are Doing RIGHT NOW
1. **Verified Working ✅:** All `6×` TT motors, all `6×` `SG90` servos, `ESP32 #2` (`4× IR` + `GPIO 25` Omron ISR), and live **Blynk IoT** (`TMPL6NDr72_wn`) are **working**! *(Fixed dead `GND` header pin on clone ESP32 #1 and dead `L298N` onboard 5V regulator by feeding `L298N +5V` from Row `11` with `5V-EN` removed.)*
2. **Multi-WiFi (Ch 1–13) + `Secrets.h` Ready ✅:** Both `rover_esp32_1` and `rover_cam` now support **Multi-WiFi (`<WiFiMulti.h>`, up to 3+ SSIDs via gitignored `Firmware/Shared/Secrets.h`)** + **Indonesia regulatory domain (`"ID"`, Ch 1–13)** so Android hotspots hopping to Ch 12/13 (e.g. `HikariAkiraaa`) connect reliably! Verified live on `ESP32 #1` (`Ready`, `40 ms` ping).
3. **Immediate Next Action (Lab Day — 21 Dec):**
   * **Replace/charge the dead `3.1 V` `18650` cell** (measured `4.0 V` + `3.1 V` after 2 h charge → caused battery-only `VIN` brownout!) so BOTH cells measure **`4.1–4.2 V`** (`8.2–8.4 V` total).
   * Verify **`470–1000 µF` cap** across **Row `11` (`+`) & Row `7` (`-`)** (`BUCK #2` already tuned to **`5.155 V`**).
   * Flash **`ESP32-CAM`** (`rover_cam`) at lab via micro-USB, mount inside Mastcam-Z head, secure boards/battery in PVC box, and run full floor drive test!

### 🗺️ Remainder of Work to Finish the Entire Project
1. **Rover Finalization (~18% remaining on Rover):**
   * Upload anti-brownout `rover_esp32_1` + apply `8.4 V` charge / `470–1000 µF` cap / `5.15 V` `BUCK #2` → floor drive test!
   * Run `bench_ir_cal` on `ESP32 #2` to verify 4× IR baseline `< 1800` & `GPIO 25` Omron ISR.
   * Flash & mount **`ESP32-CAM`** (`rover_cam`) inside Mastcam-Z head (Phase 5).
   * Stick down all boards & battery cleanly inside the PVC box (Phase 6).
2. **Drone Retrofit & Autonomous Landing (Final Integration):**
   * Solder `VL53L0X` ToF + `940 nm` IR LED NPN booster onto `Drone ESP32-C3` (verify all-up mass `≤ 65 g`).
   * Flash `Drone_ESP32_C3_FCU`, pair ESP-NOW MAC address with `Rover ESP32 #2`, run 10-second IR center calibration (`CAL`), tethered altitude test, and full autonomous Face-to-Face landing!

---

## ✅ Practicum Module Compliance Audit (Verified Against Live Code)

Course requirement: **≥ 6 practicum modules** applied + FreeRTOS + multi-device IoT comms + practicum libraries only.
**Verified coverage in `IOT8-MarsRover-Ingenuity/Firmware/`: `7` Modules Covered (`Modules 1, 2, 3, 4, 5, 7, 9`)!**

| Module | Practicum Topic | Verified Implementation in Live Code |
| :---: | :--- | :--- |
| **Modul 1** | FreeRTOS Intro | FreeRTOS scheduler (`freertos/FreeRTOS.h`) running across all 4 ESP32 nodes |
| **Modul 2** | Task Management | `xTaskCreatePinnedToCore()`, priorities, & `vTaskDelayUntil()` (`Task_Drive_Control` 50 Hz, `Task_Rover_Blynk`, `Task_IR_Guidance` 50 Hz, `Task_Drone_Comms`, `Task_Cam_Health_LED`, `Task_FCU_Attitude`, `Task_Altitude_ToF`) |
| **Modul 3** | Memory & Queue | `xQueueCreate(4, sizeof(RoverToDronePacket))` (`xDroneCmdQueue`) passing 50 Hz homing packets on `Rover ESP32 #2` |
| **Modul 4** | Deadlock & Synchronization | `xSemaphoreCreateMutex()` (`xMissionMutex` locking rover wheels during flight on `ESP32 #1`; I²C Mutex on `Drone ESP32-C3`) + `xSemaphoreCreateBinary()` (`xTouchdownSem` on `ESP32 #2`) |
| **Modul 5** | Hardware Interrupt & Software Timer | **Hardware ISR (`IRAM_ATTR`):** `GPIO 25` Omron touchdown switch (`FALLING`, `xSemaphoreGiveFromISR`) on `ESP32 #2`; **Software Timer (`freertos/timers.h`):** 500 ms airborne comms watchdog on `Drone ESP32-C3` |
| **Modul 7** | WiFi, HTTP & ESP-NOW | `WiFi.h` + `esp_http_server.h` (live MJPEG HTTP server on `ESP32-CAM`) + `esp_now.h` (50 Hz binary wireless link `Rover ESP32 #2 ↔ Drone ESP32-C3`) |
| **Modul 9** | Blynk IoT | `BlynkSimpleEsp32.h` (exact Module 9 library!) driving `V0`–`V11` on `Rover ESP32 #1` |

> [!NOTE]
> **Library Check:** All Rover nodes use **only ESP32 built-in headers + `BlynkSimpleEsp32.h`** (native `ledc` drives all 6 servos — zero external servo library!). On the **Drone** (`AltitudeTofController.h`), `<VL53L0X.h>` is used for the ToF sensor — confirm with your assistant if needed.

---

## 📋 Master Progress Checklist (Tick Off as You Go!)

### Phase 1 — Power Tree & `5.00 V` Check ✅
- [x] **Step 1.1:** Main Rocker Switch (`KCD1-101`) + DC Barrel Jack adapter wired & insulated
- [x] **Step 1.2:** Both `LM2596` boards labeled (`BUCK #1 — SERVOS`, `BUCK #2 — ESP32s`)
- [x] **Step 1.3:** `+7.4 V` (White-stripe) & `GND` (Solid Black) wires connected to `L298N` & both `LM2596`s
- [x] **Step 1.4:** `+7.4 V` knot & `MAIN GND` knot soldered & taped separately
- [x] **Step 1.5:** `L298N` `ENA`/`ENB` caps removed, `5V-EN` left on, `+5V` screw left empty
- [x] **Step 1.6:** Both `BUCK #1` and `BUCK #2` tuned to **`5.00 V`** on multimeter!

### Phase 2 — 6× Yellow TT Motors (6WD) ✅
- [x] **Phase 2:** 3 Left motors screwed into `L298N OUT1/OUT2`; 3 Right motors screwed into `OUT3/OUT4` (spin-verified!)

### Phase 3 — Perfboard Power Rails & `ESP32 #1` ✅
- [x] **Step 3.1a:** Perfboard Row `15` (`SERVO 5V` from `BUCK #1 OUT+`) soldered
- [x] **Step 3.1b:** Perfboard Row `11` (`LOGIC 5V` from `BUCK #2 OUT+`) soldered
- [x] **Step 3.1c:** Perfboard Row `7` (`COMMON GND` from `BUCK #1/#2 OUT-` + `Black #4`) soldered & beep-checked
- [x] **Step 3.2:** `L298N` control pins (`ENA/IN1/IN2/ENB/IN3/IN4`) plugged into `ESP32 #1` (`P25, P26, P27, P32, P33, P14`)
- [x] **Step 3.3:** All `6× SG90` servos connected (`P16, P17, P18, P19, P21, P22` + `20 cm` M-F extensions on `FL, FR, Pan, Tilt`)
- [x] **Step 3.4:** `ESP32 #1` `GND` plugged in *(keep `5V` unplugged until after flashing!)*

### Phase 4 — `ESP32 #2` (Helipad IR + Touchdown + UART) ✅
- [x] **Step 4.1:** `4×` 940 nm IR photodiodes (short leg → `3V3`, long leg → `P34/P35/SVP/SVN` + `4.7 kΩ` to `GND`)
- [x] **Step 4.2:** Omron `V-156-1C25` touchdown switch (`COM` → `GND`, `NO` → `P25`)
- [x] **Step 4.3:** Inter-ESP32 UART plugged in (`ESP1 P23 ↔ ESP2 P23`, `ESP1 P13 ↔ ESP2 P13`)
- [x] **Step 4.4:** `ESP32 #2` `GND` plugged in *(keep `5V` unplugged until after flashing!)*

### Phase 5 — `ESP32-CAM` (Mastcam-Z Live Video)
- [ ] **Phase 5a:** Flashed `rover_cam` (`Rover_ESP32_CAM_Mastcam.ino`) & verified live video on phone
- [ ] **Phase 5b:** Mounted in Mastcam head & wired to Row `11` (`CAM 5V`) + Row `7` (`CAM GND`)

### Phase 6 — Chassis Mounting
- [ ] **Phase 6:** Battery (Velcro) & boards (foam tape) mounted cleanly inside the PVC box

### Phase 7 — PlatformIO, Blynk IoT & Full RC Test 🔄
- [x] **Step 7.1a:** Blynk Template (`TMPL6NDr72_wn` — `Mars Rover Ingenuity`) & Auth Token inserted into firmware
- [x] **Step 7.1b:** PlatformIO `platformio.ini` configured (7 envs including `bench_wheel_seq` & `bench_servo_test`, 0 errors)
- [x] **Step 7.2:** Phone app widgets (`V0`–`V7`) created & `Redmi Note 13` (2.4 GHz WPA2) configured in `RoverDriveConfig.h` & `CamPinConfig.h`
- [x] **Step 7.3:** `ESP32 #1` uploaded & verified **Online** in Blynk (all 6 motors + all 6 servos working!)
- [ ] **Step 7.4:** Upload anti-brownout `rover_esp32_1` + apply `8.4 V` charge / `470–1000 µF` cap / `5.15 V` `BUCK #2`; verify `bench_ir_cal` on `ESP32 #2`
- [ ] **Step 7.5:** Full floor drive test (6WD + 4WS turns) with zero brownouts!

---

## 0. Know Your Wires & Safety Rules

### Connection Method Tags
* **`[SOLDER]`** — Solder cleanly and wrap bare metal in electrical tape.
* **`[SCREW]`** — Push bare copper into blue screw terminal and tighten (no solder!).
* **`[PLUG IN — NO SOLDER]`** — Push Dupont plug onto the pin.

### ⚠️ 4 Golden Rules
1. **NEVER connect any ESP32, ESP32-CAM, or SG90 before verifying BOTH `LM2596` outputs at `5.00 V`** (already done ✅).
2. **L298N `+5V` note (Hardware Update 19 Dec):** On this physical Rover unit, the `L298N` onboard `78M05` regulator failed (`-0.5 V`), so `5V-EN` jumper was **removed** and `L298N +5V` is intentionally supplied from **Row `11` (`BUCK #2`, `5.155 V`)**. *(Only keep `+5V` empty on a fresh L298N whose onboard 5V regulator is working.)*
3. **NEVER plug USB into an ESP32 while its `5V` (`VIN`) wire from Row `11` is plugged in.** Always flip Rover switch **OFF (`O`)** and unplug the `5V` wire before connecting USB.
4. **ALL `GND` wires must share Row `7` (`COMMON GND`).**

---

## Phase 1–4 Hardware Reference (Completed ✅)

### NodeMCU ESP-32S Pinout Summary (`ESP32 #1` & `ESP32 #2`)
| Board | Peripheral | Exact NodeMCU Label | Notes |
| :--- | :--- | :---: | :--- |
| **`ESP32 #1`** | `L298N` Left (`ENA / IN1 / IN2`) | **`P25 / P26 / P27`** | `ENA`/`ENB` black caps OFF, front pins |
| **`ESP32 #1`** | `L298N` Right (`ENB / IN3 / IN4`) | **`P32 / P33 / P14`** | 250 Hz PWM |
| **`ESP32 #1`** | 4× Steering `SG90` (`FL / FR / RL / RR`) | **`P16 / P17 / P18 / P19`** | Red → Row `15`, Brown → Row `7` |
| **`ESP32 #1`** | 2× Mastcam `SG90` (`Pan / Tilt`) | **`P21 / P22`** | Red → Row `15`, Brown → Row `7` |
| **`ESP32 #1↔#2`** | UART (`TX 23 → RX 23`, `RX 13 ← TX 13`) | **`P23 / P13`** | Software already crosses TX/RX |
| **`ESP32 #2`** | 4× Black 940 nm IR Photodiodes (`F / B / L / R`) | **`P34 / P35 / SVP / SVN`** | Short/flat legs → `3V3`; Long legs + `4.7 kΩ` → Row `7` GND |
| **`ESP32 #2`** | Omron `V-156-1C25` Touchdown ISR | **`P25`** (`NO`) | `COM` → Row `7` GND; `NC` empty |
| **`ESP32 #1 & #2`** | Board Power (`GND` & `5V`) | **`GND`** (Row `7`) / **`5V`** (Row `11`) | Unplug `5V` whenever flashing via USB! |

---

## Phase 5: Flash & Wire `ESP32-CAM` (Mastcam-Z Live Video)

1. **Flash on your desk first via PlatformIO:**
   * Copy `Firmware/Shared/Secrets.example.h` → **`Firmware/Shared/Secrets.h`** (gitignored!) and enter your **2.4 GHz** Wi-Fi / phone hotspot SSIDs (`SECRET_WIFI_SSID`, plus optional `SECRET_WIFI_SSID_2` / `_3` — Multi-WiFi with Indonesia Channel 1–13 is built-in! If no listed Wi-Fi is found in 10 s, it automatically creates its own hotspot: **`MarsRover-Mastcam`** / **`marsrover123`**!).
   * Plug in your `ESP32-CAM` (via `ESP32-CAM-MB` or FTDI) and run:
     ```powershell
     cd D:\College-Files\5th-term\IoT\Finpro\IOT8-MarsRover-Ingenuity
     & "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" run -e rover_cam -t upload
     ```
   * Open Serial Monitor (`115200 baud`), press Reset, note the IP address, and open it in your phone browser to confirm live MJPEG video!
2. **Wire into Mastcam-Z (`[PLUG IN — NO SOLDER]`):**
   * Take **2× `30 cm` Male-to-Female Dupont extensions**: plug Female ends onto `ESP32-CAM` **`5V`** and **`GND`**, slide the board upright into `10c_Mast_Cam_Head`, feed both wires down the **Front-Right** hollow PVC mast column (leaving a small loose loop behind the head for Pan/Tilt).
   * Plug the **`5V` Male end** into the **`CAM 5V` Female tail** (Row `11`) and **`GND` Male end** into **`CAM GND` Female tail** (Row `7`). Wrap 1 small strip of electrical tape around each joint!

---

## Phase 6: Stick Everything Down Neatly Inside the Chassis

Use **Velcro** under the `2S 18650` battery holder and **double-sided foam tape** under the boards on the flat PVC floor:

```text
          FRONT (+Y = +120 mm)
    ┌──────────────────────────────┐
    │ [PWR]                        │
    │ KCD1    ┌──────────┐  [Mast] │
    │ (Left   │ 2S 18650 │  (Front │
    │  Wall)  │  (Velcro)│   Right)│
    │         └──────────┘         │
    │                              │
    │  ┌────────┐    ┌──────────┐  │
    │  │ L298N  │    │ BUCK #1  │  │
    │  │        │    ├──────────┤  │
    │  │ 6× TT  │    │ BUCK #2  │  │
    │  └────────┘    └──────────┘  │
    │                              │
    │  ┌────────────────────────┐  │
    │  │  ESP32 #1  │  ESP32 #2 │  │
    │  │  (Left)    │  (Right)  │  │
    │  └────────────────────────┘  │
    └──────────────────────────────┘
          REAR (-Y = -120 mm)
```

---

## Phase 7: PlatformIO Upload, Blynk IoT & Live Remote Control!

### Step 7.1 — Blynk Template & Datastreams (`blynk.cloud`) ✅
Template **`Mars Rover Ingenuity`** (`TMPL6NDr72_wn`) and Auth Token are already configured in [Rover_ESP32_1_Drive_Blynk.ino](file:///d:/College-Files/5th-term/IoT/Finpro/IOT8-MarsRover-Ingenuity/Firmware/Rover_ESP32_1_Drive_Blynk/Rover_ESP32_1_Drive_Blynk.ino#L2-L4).
Make sure these Datastreams exist in your template:

| Name | Pin | Data Type | Min | Max | Default | What It Controls |
| :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| `Steer X` | **`V0`** | Integer | `-100` | `100` | `0` | Joystick X (Left/Right) |
| `Throttle Y` | **`V1`** | Integer | `-100` | `100` | `0` | Joystick Y (Forward/Back) |
| `Point-Turn` | **`V2`** | Integer | `0` | `1` | `0` | Switch (`0 = Normal`, `1 = 360° Spin`) |
| `Mast Pan` | **`V3`** | Integer | `-90` | `90` | `0` | Slider (Mastcam Pan) |
| `Mast Tilt` | **`V4`** | Integer | `-30` | `45` | `0` | Slider (Mastcam Tilt) |
| `LAUNCH` | **`V5`** | Integer | `0` | `1` | `0` | Push Button (Locks wheels + launch) |
| `ABORT` | **`V6`** | Integer | `0` | `1` | `0` | Push Button (Emergency abort) |
| `Mission State` | **`V7`** | String | — | — | `PRE_FLIGHT` | Display |
| `Drone Vbat` | **`V8`** | Double | `0` | `4.5` | `0` | Display (Volts) |
| `Drone Alt` | **`V9`** | Double | `0` | `150` | `0` | Display (cm) |
| `Min Vbat` | **`V10`** | Double | `0` | `4.5` | `0` | Display (Volts) |
| `Flight Time` | **`V11`** | Double | `0` | `60` | `0` | Display (seconds) |

### Step 7.2 — Add Widgets in the **Blynk IoT** Phone App
Open `Mars Rover Ingenuity` in the phone app → tap the **Wrench (Edit)** icon:
* **Joystick (Split mode):** X → **`V0`**, Y → **`V1`** *(Auto-Return = ON)*
* **Switch:** **`V2`** *(Point-Turn `0/1`)*
* **Slider:** **`V3`** *(Pan `-90..90`)* & **Slider:** **`V4`** *(Tilt `-30..45`)*
* **Push Button:** **`V5`** *(`LAUNCH`)* & **Push Button:** **`V6`** *(`ABORT`)*
* **Value Display:** **`V7`** *(Mission State)*

### Step 7.3 — Upload `ESP32 #1` via PlatformIO (`rover_esp32_1`)
1. Check **Rover Switch is OFF (`O`)** and **`ESP32 #1` `5V` wire is UNPLUGGED**.
2. Copy `Firmware/Shared/Secrets.example.h` → **`Firmware/Shared/Secrets.h`** (gitignored!) and fill in Blynk (`TMPL6NDr72_wn` + auth token) and 1–3 **2.4 GHz** Wi-Fi networks (`SECRET_WIFI_SSID`, optional `_2` / `_3`).
3. Plug USB into **`ESP32 #1`** and run:
   ```powershell
   cd D:\College-Files\5th-term\IoT\Finpro\IOT8-MarsRover-Ingenuity
   & "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" run -e rover_esp32_1 -t upload
   ```
4. *(Optional)* Open Serial Monitor (`pio device monitor -b 115200`) to confirm Wi-Fi + Blynk connect (**Online** in phone app!).
5. **Unplug USB**, then plug **`ESP1 VIN` (Row `11`)** onto **`ESP32 #1`'s `5V` pin**!

### Step 7.4 — Bench-Test & Upload `ESP32 #2` via PlatformIO (`bench_ir_cal` → `rover_esp32_2`)
1. Check **Rover Switch is OFF (`O`)** and **`ESP32 #2` `5V` wire is UNPLUGGED**.
2. Plug USB into **`ESP32 #2`** and upload the bench test first:
   ```powershell
   cd D:\College-Files\5th-term\IoT\Finpro\IOT8-MarsRover-Ingenuity
   & "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" run -e bench_ir_cal -t upload -t monitor
   ```
   * Verify all 4 IR readings (`F, B, L, R`) are **`< 1800`** in normal room light *(if `> 3000`, swap `4.7 kΩ` → `2.2 kΩ`)*.
   * Gently press the rear of the helipad (`~20 g`) and verify the **`GPIO 25` Omron switch** triggers cleanly!
3. Once verified, upload the full homing firmware:
   ```powershell
   & "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" run -e rover_esp32_2 -t upload
   ```
4. **Unplug USB**, then plug **`ESP2 VIN` (Row `11`)** onto **`ESP32 #2`'s `5V` pin**!

### Step 7.5 — Safe First Power-On Test (Wheels Lifted Off Desk!)
Set the Rover on a box/book so **all 6 wheels hang in the air**, turn on your 2.4 GHz hotspot, and flip the Rocker Switch **ON (`—`)**:
1. **Blynk Online:** Wait 3–5 seconds — Blynk app turns **Online** and `V7` shows `PRE_FLIGHT`.
2. **Servo Zero Check:** All 4 steering wheels point straight (`0°`) and Mastcam faces forward (`0°/0°`).
   * *Slightly crooked wheel?* Edit `SERVO_TRIM_DEG[4] = {FL, FR, RL, RR}` in [RoverDriveConfig.h](file:///d:/College-Files/5th-term/IoT/Finpro/IOT8-MarsRover-Ingenuity/Firmware/Rover_ESP32_1_Drive_Blynk/RoverDriveConfig.h#L62).
3. **Mastcam-Z Check:** Slide `V3` (Pan) and `V4` (Tilt) — confirm smooth motion with no wire tugging.
4. **4WS Steering Check:** Push Joystick X (`V0`) left/right — front & rear wheels steer in opposing arcs and clear the chassis at `±45°`.
5. **6WD Motor Check:** Push Joystick Y (`V1`) forward — confirm **all 6 wheels spin forward smoothly**.
6. **Point-Turn Check:** Flip `V2 = 1` — corners angle `±42°`, spin 360° in place!
7. **Landing Lock Check:** Center joystick, press `V5` (`LAUNCH`) — wheels lock straight at `0°` & `PWM = 0`. Press `V6` (`ABORT`) to release.
8. **Drive on the Floor!** Put the Rover down and drive it from Blynk!

---

## Quick Troubleshooting

| Problem | Most Likely Cause | Quick Fix |
| :--- | :--- | :--- |
| **ESP32 reboots when moving servos/motors** | Servos wired to `BUCK #2` instead of `BUCK #1`, or low battery | Move all 6 servo Red wires to Row `15` (`BUCK #1`, `5.00 V`) and charge `18650` cells (`> 7.4 V`). |
| **Motors buzz but don't spin** | `ENA/ENB` black caps still on `L298N`, or joystick pushed too lightly | Pull off `ENA` & `ENB` caps; push Joystick Y (`V1`) past `~45`. |
| **Servos twitch or don't move** | Missing `GND` link between `BUCK #1` and `ESP32 #1` | Check `ESP32 #1 GND` is plugged into Row `7` (`COMMON GND`). |
| **IR reading stuck at `4095`** | Photodiode wired backwards (long leg to `3V3`) or room too bright | Check **short/flat leg → `3V3`**; if right, swap `4.7 kΩ` → `2.2 kΩ`. |
| **IR reading stuck at `0`** | Broken `3V3` wire or missing `4.7 kΩ` resistor | Check continuity on the `3V3` cathode chain and Row `7` resistor leg. |
| **Motors spin on USB, but buzz & reboot ESP32 (~5 s freeze) on `VIN` battery** | Unbalanced/weak `18650` cell (e.g. `4.0 V` + `3.1 V`) collapsing `< 6 V` under load, or missing `470–1000 µF` cap | Measure EACH `18650` cell separately (both MUST be `4.1–4.2 V` → `8.2–8.4 V` total), add `470–1000 µF` cap on Row `11` (`+`) / Row `7` (`-`), keep `BUCK #2` at `5.15 V`, and optionally unplug `ESP32 #2` `5V` for Rover-only demo. |
| **Blynk stays Offline / hotspot not seen** | Hotspot is **5 GHz**, wrong `Secrets.h`, or hotspot jumped to **Ch 12–13** on older firmware | Switch hotspot to **2.4 GHz**, verify `Firmware/Shared/Secrets.h`, and make sure latest Multi-WiFi firmware (with `"ID"` Ch 1–13 support) is flashed. |
