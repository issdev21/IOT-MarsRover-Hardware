---
title: 'TP Modul 9 - IoT Platform: Blynk and Node-RED'

---

# TP Modul 9 - IoT Platform: Blynk and Node-RED

> Pembuat Soal: **RE**

```
Nama   : Qais Ismail
NPM    : 2406487090
```

---

## Soal <span style="color:red;">(100 poin)</span>

### 1. Buat project Blynk baru dengan datastream berikut dan lampirkan screenshotnya!

Name | PIN | Data Type | Min Value | Max Value | Units
-----|-----|-----------|-----------|-----------|------
TEMP_VPIN | V0 | Integer | 0 | 100 | Celcius
HUM_VPIN | V1 | Integer | 0 | 100 | Percentage
VOLTAGE_VPIN | V2 | Double (#.##) | 0 | 10 | Volt
RELAY_VPIN | V3 | Integer | 0 | 1 | -

---

### Screenshot:

![image](https://hackmd.io/_uploads/rkSEb8QCze.png)

---

### 2. Buat dashbard dengan widget berikut (layout dibebaskan) dan lampirkan screenshotnya!

Widget | Title | Datastream | Custom Configuration
-------|-------|------------|---------------------
Radial Gauge | Temperature | TEMP_VPIN (V0) | `Change color based on value`
Radial Gauge | Humidity | HUM_VPIN (V1) | -
Chart | Voltage | VOLTAGE_VPIN (V2) | `Enable zoom`
Switch | LED Relay | RELAY_VPIN (V3) | `ON Value = 1`, `OFF VALUE = 0`, `Show on/off labels`, `ON LABEL = ON`, `OFF LABEL = OFF`  

---

### Screenshot:

![image](https://hackmd.io/_uploads/Skal4PmRGx.png)


---

### 3. Copy Paste kode ini pada `diagram.json` di projek Wokwi Anda dan lampirkan screenshot rangkaiannya!

> **Note:** Jangan lupa tambahkan library yang dibutuhkan pada project Wokwi Anda!

```json
{
  "version": 1,
  "author": "Tayor Medi",
  "editor": "wokwi",
  "parts": [
    { "type": "board-esp32-devkit-c-v4", "id": "esp", "top": -38.4, "left": -23.96, "attrs": {} },
    { "type": "wokwi-relay-module", "id": "relay1", "top": -38.2, "left": 182.4, "attrs": {} },
    { "type": "wokwi-vcc", "id": "vcc1", "top": -133.64, "left": 316.8, "attrs": {} },
    {
      "type": "wokwi-led",
      "id": "led1",
      "top": -10.4,
      "left": 419.4,
      "rotate": 90,
      "attrs": { "color": "red", "flip": "1" }
    },
    {
      "type": "wokwi-dht22",
      "id": "dht1",
      "top": -162.9,
      "left": -111,
      "attrs": { "temperature": "23.5" }
    },
    {
      "type": "wokwi-resistor",
      "id": "r1",
      "top": 3.95,
      "left": 345.6,
      "attrs": { "value": "1000" }
    }
  ],
  "connections": [
    [ "esp:TX", "$serialMonitor:RX", "", [] ],
    [ "esp:RX", "$serialMonitor:TX", "", [] ],
    [ "esp:5V", "relay1:VCC", "red", [ "h0.15", "v38.4", "h144", "v-105.6" ] ],
    [ "esp:GND.3", "relay1:GND", "black", [ "h57.6", "v57.6" ] ],
    [ "esp:23", "relay1:IN", "green", [ "h0" ] ],
    [ "esp:3V3", "dht1:VCC", "red", [ "h0" ] ],
    [ "esp:GND.1", "dht1:GND", "black", [ "h0" ] ],
    [ "dht1:SDA", "esp:12", "green", [ "v0" ] ],
    [ "vcc1:VCC", "relay1:COM", "red", [ "v0" ] ],
    [ "relay1:NO", "r1:1", "green", [ "h0" ] ],
    [ "r1:2", "led1:A", "green", [ "v0" ] ],
    [ "esp:GND.3", "led1:C", "black", [ "h345.6", "v-28.4" ] ],
    [ "r1:2", "esp:34", "green", [ "v-57.6", "h-433.2", "v76.8" ] ]
  ],
  "dependencies": {}
}

```

---

### Screenshot:

![image](https://hackmd.io/_uploads/B1KnNwQAMe.png)


---

### 4. Buatlah kode pada ESP32 yang mampu melakukan hal berikut:

- Mengirim data suhu hasil dari sensor DHT ke Dashboard Blynk
- Mengirim data kelembaban hasil dari sensor DHT ke Dashboard Blynk
- Mengirim data tegangan hasil dari Relay ke Dashboard Blynk
- Menerima data dari Blynk untuk menyalakan/mematikan Relay yang tersambung dengan LED
- Lampirkan Kode dan Screenshot hasil Dashboard Blynknya

---

### Kode:

```cpp
#define BLYNK_TEMPLATE_ID "TMPL6X4zO81Lb"
#define BLYNK_TEMPLATE_NAME "TP9 IOT"
#define BLYNK_AUTH_TOKEN "344dR6kWIhjmcAX6H8_NJa2XgIaLwb6I"

#define BLYNK_PRINT Serial
#include <WiFi.h>
#include <WiFiClient.h>
#include <BlynkSimpleEsp32.h>
#include <DHT.h>

// Pin definitions
#define DHT_PIN 12
#define DHT_TYPE DHT22
#define RELAY_PIN 23
#define VOLTAGE_PIN 34

// WiFi credentials
char ssid[] = "Wokwi-GUEST";
char pass[] = "";
DHT dht(DHT_PIN, DHT_TYPE);
BlynkTimer timer;

// Relay control
BLYNK_WRITE(V3) {
  int value = param.asInt();
  digitalWrite(RELAY_PIN, value);
}

BLYNK_CONNECTED() {
  Blynk.syncVirtual(V3);
}

// Sensor reading
void sendSensor() {
  float h = dht.readHumidity();
  float t = dht.readTemperature();
  double voltage = analogReadMilliVolts(VOLTAGE_PIN) / 1000.0;

  if (!isnan(t) && !isnan(h)) {
    int temperature = (int)round(t);
    int humidity = (int)round(h);
    
    Serial.printf("Temp: %d C | Hum: %d %% | ", temperature, humidity);
    Blynk.virtualWrite(V0, temperature);
    Blynk.virtualWrite(V1, humidity);
  } else {
    Serial.print("DHT read failed | ");
  }
  Serial.printf("Voltage: %.2f V\n", voltage);
  Blynk.virtualWrite(V2, voltage);
}

void setup() {
  Serial.begin(115200);
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, LOW);
  dht.begin();
  Blynk.begin(BLYNK_AUTH_TOKEN, ssid, pass);
  timer.setInterval(2000L, sendSensor);
}

void loop() {
  Blynk.run();
  timer.run();
}
```

---

### Screenshot:

![image](https://hackmd.io/_uploads/H1wjwDXAMe.png)
![image](https://hackmd.io/_uploads/B1d6vDXCGl.png)
![image](https://hackmd.io/_uploads/HJLCvwXCfl.png)
![image](https://hackmd.io/_uploads/BJkxOPm0Gl.png)
