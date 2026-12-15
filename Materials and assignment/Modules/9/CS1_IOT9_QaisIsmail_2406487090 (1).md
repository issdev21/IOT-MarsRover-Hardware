---
title: CS1_IOT9_QaisIsmail_2406487090

---

# CS1 Modul 9 - IoT Platform: Blynk and Node-RED

> Pembuat Soal: **RE**

```
Nama      : Qais Ismail
NPM       : 2406487090

Group A19 :

1. Michael Christian - 2406348944
2. Qais Ismail - 2406487090
3. Joshua Ricardo Riangkamang - 24063463946 
```

---

## Ya Ya Saya Setuju

Pada Case Study kali ini, tugas kalian adalah melakukan **"migrasi" TP kalian dari Blynk ke Node-RED**. Karena keterbatasan alat, yang perlu kalian migrasikan hanya sistem LED dan DHT saja. Adapun ketentuannya adalah sebagai berikut:

---

### Alat:

- 1x ESP 32
- 1x LED dan Resistor (opsional, boleh pakai LED_BUILTIN)
- 1x DHT11/DHT22

---

### Software:

- Arduino IDE/PlatformIO
- Node-RED

---

### Ketentuan Sistem:

- Gunakan broker publik apapun yang kalian mau (disarankan menggunakan `broker.hivemq.com`).
- Buat 3 topic untuk komunikasi antara ESP32 dengan dashboard Node-RED:
  - `cs9/groupXX/sensor/temp`: Jalur komunikasi *publish* dari ESP32 menuju Node-RED untuk mengirimkan data suhu.
  - `cs9/groupXX/sensor/hum`: Jalur komunikasi *publish* dari ESP32 menuju Node-RED untuk mengirimkan data kelembaban.
  - `cs9/groupXX/control/led`: Jalur komunikasi *subscribe* pada ESP32 untuk menerima perintah kendali LED dari Node-RED.
- Ketentuan data yang dikirimkan adalah sebagai berikut:
  - **Suhu:** Range `0` - `100`, float, ditampilkan dengan satuan `°C`.
  - **Kelembaban:** Range `0` - `100`, float, ditampilkan dengan satuan `%`.
  - **Kontrol LED:** string, `1` untuk menyalakan LED, `0` untuk mematikan LED.
- Buat *dashboard* pada Node-RED menggunakan *pallet* `@flowfuse/node-red-dashboard` dengan ketentuan berikut:
  - **Gauge Temperature (`ui-gauge`):**
    - Terhubung dengan node `mqtt in` yang *subscribe* ke topic `/sensor/temp`
    - Atur range pengukuran menjadi 0-100 dan masukkan `°C` ke kolom Units
    - Konfigurasikan segmen warna agar warna indikator berubah menyesuaikan tingkat suhu (warna dan *threshold* dibebaskan)
  - **Gauge Humidity (`ui-gauge`):**
    - Terhubung dengan node `mqtt in` yang *subscribe* ke topic `/sensor/hum`
    - Atur range pengukuran menjadi 0-100 dan masukkan `%` ke kolom Units
  - **Switch Kontrol LED (`ui-switch`):**
    - Terhubung dengan node `mqtt out` untuk *publish* ke topic `/control/led`.
    - Atur *payload* menjadi `1` saat sakelar digeser ke posisi aktif serta `0` saat sakelar digeser ke posisi nonaktif.
- Buat rangkaian fisik yang terdiri dari ESP32, LED dan Resistor (opsional), dan sensor DHT11/DHT22. Port yang digunakan dibebaskan.

---

### Dashboard Node-RED

Export flow Node-RED kalian (☰ -> Export -> current flow -> Copy to clipboard) dan copy-paste pada kolom dibawah:

```json
[
    {
        "id": "24b37ca20b0726e4",
        "type": "mqtt out",
        "z": "9963ae526bf50dec",
        "name": "",
        "topic": "cs9/group19/control/led",
        "qos": "2",
        "retain": "",
        "respTopic": "",
        "contentType": "",
        "userProps": "",
        "correl": "",
        "expiry": "",
        "broker": "25831d94a54e3bfc",
        "x": 590,
        "y": 540,
        "wires": []
    },
    {
        "id": "25831d94a54e3bfc",
        "type": "mqtt-broker",
        "name": "broker.hivemq.com",
        "broker": "broker.hivemq.com",
        "port": 1883,
        "clientid": "",
        "autoConnect": true,
        "usetls": false,
        "protocolVersion": 4,
        "keepalive": 60,
        "cleansession": true,
        "autoUnsubscribe": true,
        "birthTopic": "",
        "birthQos": "0",
        "birthRetain": "false",
        "birthPayload": "",
        "birthMsg": {},
        "closeTopic": "",
        "closeQos": "0",
        "closeRetain": "false",
        "closePayload": "",
        "closeMsg": {},
        "willTopic": "",
        "willQos": "0",
        "willRetain": "false",
        "willPayload": "",
        "willMsg": {},
        "userProps": "",
        "sessionExpiry": ""
    }
]
```

---

## Screenshot Dashboard:

![image](https://hackmd.io/_uploads/HyVO8b4Azx.png)

---

### Kode Program

> Timpa ajh skeleton codenya

```cpp
#include <WiFi.h>
#include <PubSubClient.h>
#include "DHT.h"

#define DHTPIN  12
#define DHTTYPE 22
#define LED_PIN 4

// Konfigurasi WiFi
const char* ssid     = "Wokwi-GUEST";
const char* password = "";

// Konfigurasi Broker MQTT
const char* mqtt_server = "broker.hivemq.com";
const int   mqtt_port   = 1883;

// Topik MQTT 
const char* topic_temp = "cs9/group19/sensor/temp";
const char* topic_hum  = "cs9/group19/sensor/hum";
const char* topic_led  = "cs9/group19/control/led";

WiFiClient espClient;
PubSubClient client(espClient);
DHT dht(DHTPIN, DHTTYPE);

// Struktur data sensor untuk Queue
typedef struct {
  float temperature;
  float humidity;
} SensorData_t;

// Handle Queue FreeRTOS
QueueHandle_t sensorQueue;
QueueHandle_t ledQueue;

// Callback saat menerima pesan MQTT dari Node-RED
void mqttCallback(char* topic, byte* payload, unsigned int length) {
  String message = "";
  for (unsigned int i = 0; i < length; i++) {
    message += (char)payload[i];
  }

  // TODO: Cek apakah topik sesuai dengan topic_led, konversi pesan ("1"/"0") 
  // ke logika HIGH/LOW, lalu kirim ke ledQueue menggunakan xQueueOverwrite()
  if (String(topic) == topic_led) {
    uint8_t ledState = (message == "1") ? HIGH : LOW;
    if (ledQueue != NULL) {
      xQueueOverwrite(ledQueue, &ledState);
    }
  }
}

// Fungsi koneksi ulang ke broker MQTT
void reconnectMQTT() {
  while (!client.connected()) {
    String clientId = "ESP32-RTOS-" + String(random(0xffff), HEX);
    if (client.connect(clientId.c_str())) {
      // TODO: Subscribe ke topic_led setelah berhasil terhubung ke broker
      client.subscribe(topic_led);
    } else {
      vTaskDelay(pdMS_TO_TICKS(2000));
    }
  }
}

// Task 1: Membaca sensor DHT22 secara berkala
void TaskSensorDHT(void* pvParameters) {
  SensorData_t data;

  for (;;) {
    // TODO: Baca nilai suhu dan kelembapan dari sensor DHT22
    float h = dht.readHumidity();
    float t = dht.readTemperature();

    // TODO: Validasi hasil pembacaan (!isnan) dan kirim ke sensorQueue via xQueueOverwrite()
    if (!isnan(h) && !isnan(t)) {
      data.temperature = t;
      data.humidity = h;
      if (sensorQueue != NULL) {
        xQueueOverwrite(sensorQueue, &data);
      }
    }

    // TODO: Berikan delay antar pembacaan sensor (misal 2000 ms) menggunakan vTaskDelay()
    vTaskDelay(pdMS_TO_TICKS(2000));
  }
}

// Task 2: Mengendalikan LED berdasarkan data dari ledQueue
void TaskLED(void* pvParameters) {
  uint8_t ledState = LOW;

  for (;;) {
    // TODO: Terima status LED dari ledQueue menggunakan xQueueReceive() 
    // dan ubah kondisi LED_PIN dengan digitalWrite()
    if (xQueueReceive(ledQueue, &ledState, portMAX_DELAY) == pdPASS) {
      digitalWrite(LED_PIN, ledState);
    }
  }
}

// Task 3: Menangani koneksi jaringan dan pengiriman data MQTT
void TaskMQTT(void* pvParameters) {
  SensorData_t receivedData;

  for (;;) {
    if (WiFi.status() != WL_CONNECTED) {
      WiFi.begin(ssid, password);
      while (WiFi.status() != WL_CONNECTED) {
        vTaskDelay(pdMS_TO_TICKS(500));
      }
    }

    if (!client.connected()) {
      reconnectMQTT();
    }
    client.loop();

    // TODO: Ambil data dari sensorQueue secara non-blocking (timeout 0)
    // lalu publish nilai suhu ke topic_temp dan kelembapan ke topic_hum
    if (xQueueReceive(sensorQueue, &receivedData, 0) == pdPASS) {
      char tempStr[8];
      char humStr[8];
      dtostrf(receivedData.temperature, 1, 2, tempStr);
      dtostrf(receivedData.humidity, 1, 2, humStr);

      client.publish(topic_temp, tempStr);
      client.publish(topic_hum, humStr);
    }

    vTaskDelay(pdMS_TO_TICKS(10));
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);

  dht.begin();

  client.setServer(mqtt_server, mqtt_port);
  client.setCallback(mqttCallback);

  // TODO: Inisialisasi sensorQueue dan ledQueue menggunakan xQueueCreate()
  sensorQueue = xQueueCreate(1, sizeof(SensorData_t));
  ledQueue    = xQueueCreate(1, sizeof(uint8_t));

  // TODO: Buat dan jalankan TaskSensorDHT, TaskLED, dan TaskMQTT 
  // menggunakan xTaskCreatePinnedToCore()
  xTaskCreatePinnedToCore(TaskSensorDHT, "TaskSensorDHT", 4096, NULL, 1, NULL, 1);
  xTaskCreatePinnedToCore(TaskLED, "TaskLED", 2048, NULL, 2, NULL, 1);
  xTaskCreatePinnedToCore(TaskMQTT, "TaskMQTT", 4096, NULL, 1, NULL, 0);
}

void loop() {
  vTaskDelete(NULL);
}
```

---

### Hasil Running

Buat video pendek yang menunjukkan bahwa sistem sudah bekerja. Video harus memperlihatkan komunikasi antara rangkaian asli dan dashboard.

#### Link Video: https://youtube.com/shorts/UAoRR-cUNPg?si=aMHovnIOw5yaupXM




