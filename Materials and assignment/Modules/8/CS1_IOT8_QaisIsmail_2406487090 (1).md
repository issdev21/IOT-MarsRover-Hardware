---
title: Untitled

---

---
title: "CS1 Modul 8 : Power Management"
---

# CS1 Modul 8 : Power Management

Nama: Qais Ismail
NPM: 2406487090

Group A19 :

1. Michael Christian - 2406348944
2. Qais Ismail - 2406487090
3. Joshua Ricardo Riangkamang - 24063463946 

**BOLEH SATU ESP PER KELOMPOK. ANALISIS DILAKUKAN SECARA INDIVIDU. TIDAK BISA PAKAI WOKWI**

# Eksplorasi Light Sleep dan Deep Sleep

Pada CS modul ini, dilakukan konversi program yang mengakses WiFi kedalam bentuk light sleep dan deep sleep.

Efek dari konversi ini adalah konservasi daya, dikarenakan modul Wi-Fi hanya akan dinyalakan ketika digunakan untuk mengirimkan HTTP request.

# Kode Program

Program sederhana ini hanya membaca data dari Serial Monitor dan mengirimkannya dengan HTTP method POST ke *https://httpbin.org/post*. Data yang dikirim hanyalah data ke-5 dari data serial yang dibaca.

## Template Kode Normal

Berikut adalah bentuk kode yang belum menerapkan power management:

```cpp
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

// --------------------------------------------------------------------
// Wi-Fi credentials, nyalain hotspot. pastikan tidak 5 GHz
// --------------------------------------------------------------------
const char* ssid = "Robert'sWifi";
const char* password = "roberthon944";

// --------------------------------------------------------------------
// HTTP endpoint (echoes back what we post)
// --------------------------------------------------------------------
const char* postURL = "https://httpbin.org/post";

// --------------------------------------------------------------------
// Globabl variables
// --------------------------------------------------------------------
volatile int messageCount = 0;
String latestMessage = "";

// --------------------------------------------------------------------
// Connect to Wi-Fi
// --------------------------------------------------------------------
void connectWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);
  Serial.print("Connecting to Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nConnected!");
  Serial.flush();
}

// --------------------------------------------------------------------
// Send a POST request with JSON body
// --------------------------------------------------------------------
void postMessage(const String& message) {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("Wi-Fi not connected, reconnecting...");
    connectWiFi();
  }

  HTTPClient http;
  http.begin(postURL);
  http.addHeader("Content-Type", "application/json");

  StaticJsonDocument<200> doc;
  doc["message"] = message;
  doc["count"] = messageCount;
  String requestBody;
  serializeJson(doc, requestBody);

  Serial.println("\n--- Sending POST ---");
  Serial.println(requestBody);

  int httpCode = http.POST(requestBody);

  if (httpCode > 0) {
    Serial.printf("HTTP %d\n", httpCode);
    String response = http.getString();
    Serial.println("\n--- Response ---");
    Serial.println(response);
  } else {
    Serial.printf("HTTP Error: %d\n", httpCode);
  }

  http.end();
}

// --------------------------------------------------------------------
// Task: Serial reader
// --------------------------------------------------------------------
void SerialTask(void* parameter) {
  while (true) {
    if (Serial.available() > 0) {
      String msg = Serial.readStringUntil('\n');
      msg.trim();
      if (msg.length() > 0) {
        latestMessage = msg;
        messageCount++;
        Serial.printf("Received message #%d: %s\n", messageCount, msg.c_str());
      }
    }
    vTaskDelay(100 / portTICK_PERIOD_MS);
  }
}

// --------------------------------------------------------------------
// Task: HTTP poster
// --------------------------------------------------------------------
void HttpTask(void* parameter) {
  while (true) {
    if (messageCount > 0 && messageCount % 5 == 0) {
      Serial.println("→ This is the 5th message. Sending POST...");
      postMessage(latestMessage);
      vTaskDelay(2000 / portTICK_PERIOD_MS);
    }
    vTaskDelay(500 / portTICK_PERIOD_MS);
  }
}

// --------------------------------------------------------------------
// Setup
// --------------------------------------------------------------------
void setup() {
  Serial.begin(115200);
  delay(1000);
  Serial.println("ESP32 HTTP POST Task Version (no semaphore)");

  connectWiFi();

  // Create two tasks
  xTaskCreatePinnedToCore(SerialTask, "Serial Reader", 4096, NULL, 1, NULL, 1);
  xTaskCreatePinnedToCore(HttpTask, "HTTP Poster", 8192, NULL, 1, NULL, 1);
}

// --------------------------------------------------------------------
// Loop (not used)
// --------------------------------------------------------------------
void loop() {}

```

## Implementasi Light Sleep (20 poin)

Pada bagian kode light sleep, anda akan menerapkan wakeup berdasarkan UART. Dapat melihat [referensi berikut](https://https://randomnerdtutorials.com/esp32-light-sleep-arduino/#uart-wake-up).

Untuk meningkatkan efisiensi, anda perlu menerapkan bagian kode yang mematikan Wi-Fi. Bila ingin, anda juga dapat menambahkan bagian kode yang mengurangi ukuran frekuensi CPU mikrokontroler (perlu diingat batas ukuran frekuensi adalah >= 80MHz dikarenakan program menggunakan komunikasi WiFi). Anda juga dapat mematikan komponen bluetooth yang tidak digunakan.

```cpp
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include "esp_sleep.h"
#include "driver/uart.h"

// Wi-Fi credentials
const char* ssid = "Redmi Note 13";
const char* password = "issm2115";

// HTTP endpoint
const char* postURL = "https://httpbin.org/post";

volatile int messageCount = 0;
String latestMessage = "";
volatile bool isPosting = false;

// Connect to Wi-Fi on-demand
void connectWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);
  Serial.print("Connecting to Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nConnected!");
  Serial.flush();
}

// Send POST request with JSON body, then power down Wi-Fi
void postMessage(const String& message) {
  connectWiFi();

  HTTPClient http;
  http.begin(postURL);
  http.addHeader("Content-Type", "application/json");

  StaticJsonDocument<200> doc;
  doc["message"] = message;
  doc["count"] = messageCount;
  String requestBody;
  serializeJson(doc, requestBody);

  Serial.println("\n--- Sending POST ---");
  Serial.println(requestBody);

  int httpCode = http.POST(requestBody);
  if (httpCode > 0) {
    Serial.printf("HTTP %d\n", httpCode);
    String response = http.getString();
    Serial.println("\n--- Response ---");
    Serial.println(response);
  } else {
    Serial.printf("HTTP Error: %d\n", httpCode);
  }
  http.end();

  // Turn off Wi-Fi radio to conserve power
  WiFi.disconnect(true);
  WiFi.mode(WIFI_OFF);
  Serial.println("Wi-Fi disconnected and powered down.");
  Serial.flush();
}

void SerialTask(void* parameter) {
  while (true) {
    Serial.println("Waiting for serial message...");
    Serial.flush();

    while (Serial.available() == 0) {
      vTaskDelay(50 / portTICK_PERIOD_MS);
    }

    String msg = Serial.readStringUntil('\n');
    msg.trim();
    if (msg.length() > 0) {
      latestMessage = msg;
      messageCount++;
      Serial.printf("Received message #%d: %s\n", messageCount, msg.c_str());
      Serial.flush();

      // Trigger HttpTask on the 5th message and wait until it finishes
      if (messageCount % 5 == 0) {
        isPosting = true;
        while (isPosting) {
          vTaskDelay(100 / portTICK_PERIOD_MS);
        }
      }

      // Delay 5 seconds before entering light sleep
      Serial.println("Entering light sleep in 5 seconds. Send any character to wake up.");
      Serial.flush();
      vTaskDelay(5000 / portTICK_PERIOD_MS);

      Serial.println("Entering light sleep now...");
      Serial.flush();

      // Enter light sleep mode
      esp_light_sleep_start();

      // Execution resumes here after UART wake-up
      vTaskDelay(50 / portTICK_PERIOD_MS);
      while (Serial.available() > 0) {
        Serial.read(); // Discard the character that woke up the chip
      }
      Serial.println("\nWoke up from light sleep!");
      Serial.flush();
    }
  }
}


void HttpTask(void* parameter) {
  while (true) {
    if (isPosting) {
      Serial.println("→ This is the 5th message. Sending POST...");
      Serial.flush();
      postMessage(latestMessage);
      isPosting = false; // Finished posting
    }
    vTaskDelay(100 / portTICK_PERIOD_MS);
  }
}

void setup() {
  // Lower CPU frequency to 80 MHz to save power
  setCpuFrequencyMhz(80);

  // Disable Bluetooth to save power
  btStop();

  // Ensure Wi-Fi radio starts in OFF state
  WiFi.mode(WIFI_OFF);

  Serial.begin(115200);
  delay(1000);
  Serial.println("ESP32 Light Sleep Mode");
  Serial.flush();

  // Configure UART0 wakeup threshold
  uart_set_wakeup_threshold(UART_NUM_0, 3);
  esp_sleep_enable_uart_wakeup(UART_NUM_0);

  xTaskCreatePinnedToCore(SerialTask, "Serial Reader", 4096, NULL, 1, NULL, 1);
  xTaskCreatePinnedToCore(HttpTask, "HTTP Poster", 8192, NULL, 1, NULL, 1);
}

void loop() {}
```
## Implementasi Deep Sleep (20 poin)

Bagian kode deep sleep serupa dengan light sleep, namun terdapat perbedaan penting, yakni pada kondisi deep sleep, ESP32 tidak dapat membaca UART, sehingga bentuk wakeup serial tidak dapat digunakan.

Sebagai gantinya, kita menerapkan Touch wakeup, yang akan mengaktifkan ESP ketika bagian atas dari pin disentuh (gunakan sentuhan pena bila sentuhan jari tidak dapat mengaktifkan Touch wakeup). Gunakan [ini](https://randomnerdtutorials.com/esp32-deep-sleep-arduino-ide-wake-up-sources/#touch-wake-up) sebagai referensi.

Silahkan gunakan pin compatible manapun untuk diset sebagai touch pin. Setelah dibangunkan ESP32 dapat menerima pesan serial dan akan memasuki mode sleep 5 detik setelah pengiriman pesan.
![ESP32-DevKit-V1-Pinout-Diagram](https://hackmd.io/_uploads/BkPXVRcJZl.png)

Selain itu, karena pada mode ini ESP32 tidak dapat menyimpan variable selain pada RTC, anda perlu menyimpan counter pengiriman pesan pada RTC.

```cpp
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include "esp_sleep.h"

// Wi-Fi credentials
const char* ssid = "Redmi Note 13";
const char* password = "issm2115";

// HTTP endpoint
const char* postURL = "https://httpbin.org/post";

#define TOUCH_PIN T3
#define TOUCH_THRESHOLD 40

// In deep sleep, normal RAM is lost. Store counter in RTC memory.
RTC_DATA_ATTR int messageCount = 0;
String latestMessage = "";
volatile bool isPosting = false;

// Dummy callback for touch interrupt
void callback() {}

// Connect to Wi-Fi on-demand
void connectWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);
  Serial.print("Connecting to Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nConnected!");
  Serial.flush();
}

// Send POST request with JSON body, then power down Wi-Fi
void postMessage(const String& message) {
  connectWiFi();

  HTTPClient http;
  http.begin(postURL);
  http.addHeader("Content-Type", "application/json");

  StaticJsonDocument<200> doc;
  doc["message"] = message;
  doc["count"] = messageCount;
  String requestBody;
  serializeJson(doc, requestBody);

  Serial.println("\n--- Sending POST ---");
  Serial.println(requestBody);

  int httpCode = http.POST(requestBody);
  if (httpCode > 0) {
    Serial.printf("HTTP %d\n", httpCode);
    String response = http.getString();
    Serial.println("\n--- Response ---");
    Serial.println(response);
  } else {
    Serial.printf("HTTP Error: %d\n", httpCode);
  }
  http.end();

  // Turn off Wi-Fi radio to conserve power
  WiFi.disconnect(true);
  WiFi.mode(WIFI_OFF);
  Serial.println("Wi-Fi disconnected and powered down.");
  Serial.flush();
}

void SerialTask(void* parameter) {
  Serial.printf("Current message count (from RTC RAM): %d\n", messageCount);
  Serial.println("Waiting for serial message...");
  Serial.flush();

  while (Serial.available() == 0) {
    vTaskDelay(50 / portTICK_PERIOD_MS);
  }

  String msg = Serial.readStringUntil('\n');
  msg.trim();
  if (msg.length() > 0) {
    latestMessage = msg;
    messageCount++;
    Serial.printf("Received message #%d: %s\n", messageCount, msg.c_str());
    Serial.flush();

    // Trigger HttpTask on the 5th message and wait until it finishes
    if (messageCount % 5 == 0) {
      isPosting = true;
      while (isPosting) {
        vTaskDelay(100 / portTICK_PERIOD_MS);
      }
    }
  }

  // Delay 5 seconds before entering deep sleep
  Serial.println("Going to deep sleep in 5 seconds. Touch pin T3 (GPIO 15) to wake up.");
  Serial.flush();
  vTaskDelay(5000 / portTICK_PERIOD_MS);

  // Configure TouchPad wake-up source
  touchAttachInterrupt(TOUCH_PIN, callback, TOUCH_THRESHOLD);
  esp_sleep_enable_touchpad_wakeup();

  Serial.println("Entering deep sleep now...");
  Serial.flush(); // Ensure TX buffer is fully flushed before power down

  // Enter deep sleep mode
  esp_deep_sleep_start();

  vTaskDelete(NULL);
}


void HttpTask(void* parameter) {
  while (true) {
    if (isPosting) {
      Serial.println("→ This is the 5th message. Sending POST...");
      Serial.flush();
      postMessage(latestMessage);
      isPosting = false; // Finished posting
    }
    vTaskDelay(100 / portTICK_PERIOD_MS);
  }
}

void setup() {
  // Lower CPU frequency to 80 MHz to save power
  setCpuFrequencyMhz(80);

  // Disable Bluetooth to save power
  btStop();

  // Ensure Wi-Fi starts in OFF state
  WiFi.mode(WIFI_OFF);

  Serial.begin(115200);
  delay(1000);

  // Check wake-up source
  esp_sleep_wakeup_cause_t wakeup_reason = esp_sleep_get_wakeup_cause();
  if (wakeup_reason == ESP_SLEEP_WAKEUP_TOUCHPAD) {
    Serial.println("Woke up from Deep Sleep via TouchPad!");
  } else {
    Serial.println("Initial power-on boot.");
  }
  Serial.flush();

  xTaskCreatePinnedToCore(SerialTask, "Serial Reader", 4096, NULL, 1, NULL, 1);
  xTaskCreatePinnedToCore(HttpTask, "HTTP Poster", 8192, NULL, 1, NULL, 1);
}

void loop() {}

```

# Analisis (60 poin)

### 1. SS Hasil running anda, apakah sudah sesuai dengan kode awal? Jelaskan apa saja perbedaan dibandingkan kode awal! (20 poin)

**Light sleep mode:**
![image](https://hackmd.io/_uploads/HyvNbFiaGg.png)
![image](https://hackmd.io/_uploads/rJOw-Fjafl.png)

**Deep sleep mode:**
![image](https://hackmd.io/_uploads/SyysmtiTfl.png)
![image](https://hackmd.io/_uploads/BJg2XKj6Gl.png)
![image](https://hackmd.io/_uploads/BJlF3Qtiafx.png)


Hasil running program sudah sesuai dengan kode awal karena mikrokontroler berhasil membaca pesan serial dan hanya mengirimkan HTTP POST setiap pesan kelima menggunakan task FreeRTOS. Perbedaannya adalah kode awal membiarkan Wi-Fi dan CPU 240 MHz terus aktif sepanjang waktu tanpa sleep, sedangkan kode ini menurunkan clock ke 80 MHz, mematikan Wi-Fi saat idle, serta memasukkan ESP32 ke mode sleep setelah 5 detik. Struktur multitasking FreeRTOS tetap dipertahankan dengan task Serial dan HTTP, namun ditambahkan koordinasi state agar proses pengiriman POST tuntas sebelum task pengendali mengeksekusi instruksi sleep.

---

### 2. Jelaskan penerapan light sleep dan deep sleep yang anda lakukan, highlight bagian kode penting dalam penerapan tersebut! (20 poin)

Pada light sleep, perangkat dibangunkan oleh sinyal serial menggunakan `uart_set_wakeup_threshold(UART_NUM_0, 3)` dan `esp_sleep_enable_uart_wakeup()`, di mana clock CPU dimatikan sementara melalui `esp_light_sleep_start()` tetapi memori SRAM tetap utuh sehingga program langsung lanjut berjalan. Sementara pada deep sleep, sistem dimatikan hampir seluruhnya dan dibangunkan via sentuhan pin T3 (GPIO 15) menggunakan `esp_sleep_enable_touchpad_wakeup()`, yang menyebabkan ESP32 me-restart eksekusi dari fungsi `setup()`. Karena memori SRAM utama mati saat deep sleep, nilai counter pesan wajib disimpan pada memori RTC menggunakan `RTC_DATA_ATTR int messageCount` agar tidak hilang.

---

### 3. Jelaskan dari hasil CS ini, apakah kekurangan dari penerapan Power Management pada ESP32? (20 poin)

Kekurangan utamanya adalah timbulnya latensi beberapa detik untuk re-koneksi Wi-Fi dan reboot saat bangun, serta hilangnya kemampuan menerima data jaringan masuk (inbound) selama radio dimatikan. Selain itu, terdapat risiko bit serial pertama hilang saat bangun dari light sleep, sedangkan pada deep sleep periferal UART mati total sehingga tidak bisa dijadikan sumber wake-up. Kapasitas penyimpanan selama deep sleep juga sangat terbatas karena memori lambat RTC hanya berukuran 8 KB untuk menyimpan variabel.
