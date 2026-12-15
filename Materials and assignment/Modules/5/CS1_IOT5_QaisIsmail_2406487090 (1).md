---
title: CS1_IOT5_QaisIsmail_2406487090

---

# CS1 Modul 5 - Software Timer & Hardware Interrupt

> Pembuat Soal: RE

```
Nama    : Qais Ismail
NPM     : 2406487090

Group A19 :

1. Michael Christian - 2406348944
2. Qais Ismail - 2406487090
3. Joshua Ricardo Riangkamang - 24063463946 
```

---

## Things to Come

![Things-to-Come-H.G.-Wells-William-Cameron-Menzies-5-1024x735](https://hackmd.io/_uploads/SJqKgPscfx.jpg)

Saat ini tahun 2045. 15 tahun lalu, Agenda 2030 berhasil dicapai. Seluruh dunia dikontrol oleh segelintir elit global. Mata uang tersentralisasi, *mass surveillance*, kontrol penuh terhadap kebutuhan primer. Orang-orang biasa seperti kamu mengalami kesulitan ekonomi yang luar biasa. "*You own nothing and you must be happy.*" 

10 tahun lalu, terjadi perang nuklir yang meluluh-lantakkan negara-negara superpower di Dunia, tentunya untuk keuntungan para elit. Karena tentu saja, 100 miliar dolar tidak cukup untuk 1 orang kan?

5 tahun lalu, terjadi kiamat iklim akibat perusakan lingkungan yang berkepanjangan. Suhu bumi naik secara eksponensial, es di kutub mencair, kekeringan dan kelaparan terjadi dimana-mana. Tetapi, para elit global sudah bersiap. Mereka sudah masuk ke bunker-bunker yang secara khusus disiapkan untuk zaman ini. 

Sambil menunggu bumi pulih dengan sendirinya, mereka secara sengaja membiarkan orang-orang di luar bunker "punah" sambil menikmati semua *resource* yang sebelumnya mereka kumpulkan. Mereka juga menjual air bersih kepada orang-orang non-elit, karena tentu saja, air bersih sangat dibutuhkan untuk bertahan hidup. Lumayan, uang tambahan 1 triliun dolar.

Kamu adalah salah satu orang biasa tersebut. Luntang-lantung di luar bunker, melihat "kiamat" semakin mendekat ke tempat kamu tinggal. Tetapi, kebetulan kamu kenal salah satu elit global, dan dia mau membiarkan kamu masuk bunker mereka, dengan 1 syarat:

> Buat sistem IoT untuk memantau suhu bumi saat ini, supaya kami tahu kapan harus keluar dan membentuk tatanan dunia yang baru. Dunia di bawah kontrol penuh kami.

---

## Kebutuhan Sistem

### Hardware
- 1 buah ESP32
- 1 buah sensor DHT11/DHT22
- 1 buah push button
- Kabel Jumper secukupnya
- Breadboard

### Software
- Arduino IDE/PlatformIO

---

## Ketentuan Sistem

Buatlah sistem monitor suhu bumi yang bisa diakses dari dalam bunker dengan ketentuan berikut:

- Sebuah **push button** yang terhubung dengan **GPIO 5** berfungsi untuk mengaktifkan **hardware interrupt**. Interrupt tersebut berperan sebagai ***producer*** yang mengirimkan command melalui sebuah **queue**
- Sebuah function ***consumer*** `sensorReaderTask()` akan menerima *command* tersebut dari queue, kemudian membaca sensor DHT yang terhubung ke **GPIO 4**. **Sensor dibaca hanya jika ada command yang masuk**
- Di saat bersamaan, **software timer** akan menjalankan **task heartbeat** yang non-kritikal, yaitu mengedipkan **LED built-in** (GPIO 2) setiap **1 detik**
- Gunakan function yang **ISR-safe** untuk hardware interrupt (`...FromISR()`)

---

## Implementasi Program <span style=color:red;>(50 Poin)</span>

```cpp
#include <Arduino.h>
#include "DHT.h"
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"
#include "freertos/timers.h"
#include "freertos/task.h"

// --- Konfigurasi Pin Hardware ---
#define DHT_PIN       4
#define LED_PIN       2
#define BUTTON_PIN    5
#define DHT_TYPE      DHT11

DHT dht(DHT_PIN, DHT_TYPE);

// TODO 1: Deklarasikan Handle untuk RTOS Objects.
// Beri nama yang deskriptif, contoh: 'surfaceTempQueue' dan 'heartbeatTimer'.
QueueHandle_t surfaceTempQueue;
TimerHandle_t heartbeatTimer;

// ===== Interrupt Service Routine (ISR) =====
void IRAM_ATTR buttonISR() {
  // TODO 2: Kirim command pembacaan sensor ke Queue menggunakan fungsi khusus ISR.
  BaseType_t xHigherPriorityTaskWoken = pdFALSE;
  uint8_t cmd = 1; // command dummy: "baca sensor sekarang"
  xQueueSendFromISR(surfaceTempQueue, &cmd, &xHigherPriorityTaskWoken);
  portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}

// ===== Software Timer Callback =====
void heartbeatCallback(TimerHandle_t xTimer) {
  // TODO 3: Toggle status LED sebagai indikator heartbeat sistem.
  static bool ledState = false;
  ledState = !ledState;
  digitalWrite(LED_PIN, ledState);
}

// ===== Task Utama Pemantau Lingkungan =====
void surfaceMonitorTask(void *parameter) {
  uint8_t cmd;
  for (;;) {
    // TODO 4: Kunci task dalam status 'Blocked' hingga menerima sinyal dari Queue.
    if (xQueueReceive(surfaceTempQueue, &cmd, portMAX_DELAY) == pdTRUE) {
      // Setelah menerima sinyal dari queue, jalankan pembacaan sensor:
      Serial.println("[SCAN] Perintah diterima! Memindai kondisi atmosfer...");
      float humidity = dht.readHumidity();
      float temperature = dht.readTemperature();

      if (isnan(humidity) || isnan(temperature)) {
        Serial.println("[ERROR] Gagal mengambil data dari sensor!");
      } else {
        Serial.printf("[DATA SENSOR] Suhu: %.2f °C | Kelembaban: %.2f %%\n", temperature, humidity);
      }
    }
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  dht.begin();

  Serial.println("--- Surface Climate Monitor Pro Max ---");
  Serial.println("Tekan tombol untuk membaca suhu lingkungan.");

  // TODO 5: Konfigurasi dan aktifkan seluruh subsistem RTOS:
  // 1. Buat Queue perintah pembacaan sensor.
  surfaceTempQueue = xQueueCreate(10, sizeof(uint8_t));

  // 2. Buat Software Timer heartbeat (periodik 1000 ms).
  heartbeatTimer = xTimerCreate(
    "Heartbeat",
    pdMS_TO_TICKS(1000),
    pdTRUE,
    (void *)0,
    heartbeatCallback
  );

  // 3. Buat Task untuk membaca sensor suhu lingkungan.
  xTaskCreate(
    surfaceMonitorTask,
    "SurfaceMonitor",
    4096,
    NULL,
    1,
    NULL
  );

  // 4. Hubungkan ISR ke pin tombol (FALLING karena INPUT_PULLUP).
  attachInterrupt(digitalPinToInterrupt(BUTTON_PIN), buttonISR, FALLING);

  // 5. Jalankan Software Timer heartbeat yang telah dibuat.
  if (heartbeatTimer != NULL) {
    xTimerStart(heartbeatTimer, 0);
  }
}

void loop() {
  // Biarkan kosong, seluruh pekerjaan dikontrol oleh RTOS.
  vTaskDelay(portMAX_DELAY);
}
```

## Hasil dan Analisis

### 1. Screenshot Serial Monitor <span style=color:red;>(10 Poin)</span>

![image](https://hackmd.io/_uploads/SJHKti3qGl.png)

---

### 2. Video singkat yang membuktikan: <span style=color:red;>(10 Poin)</span>
- LED "heartbeat" berkedip secara teratur dan konstan.
- Saat tombol ditekan, data sensor langsung muncul di Serial Monitor.
- Kedipan LED tidak berhenti atau terganggu saat tombol ditekan dan sensor sedang dibaca.

### Link YouTube: [youtube.com/your-video](https://youtube.com/shorts/0LUfROCtg-U?si=Py21WxaXqKqq4YXm)

---

### 3. Jelaskan mengapa Queue lebih tepat digunakan dibanding variabel global biasa untuk komunikasi antara ISR dan Task pada sistem ini! Kaitkan jawaban kamu dengan konsep race condition. <span style=color:red;>(10 Poin)</span>

Ketika task membaca variabel global dan tiba-tiba ada ISR, datanya bisa terlewat. Jika tombol ditekan dengan cepat sebelum Task diproses, variabel global hanya menyimpan nilai terakhir dan data yang sebelumnya dikirim hilang. Dengan queue data dari ketika tombol ditekan terus menerus akan antre dan diproses satu per satu. Dan juga dengan Queue, Task bisa xQueueReceive(..., portMAX_DELAY) dan masuk ke state blocked dan CPU diberikan ke Task lain sampai ISR membangunkannya agar tidak ada racing condition juga.

---

### 4. Mengapa pembacaan sensor harus ditempatkan di dalam Task (`surfaceMonitorTask()`) dan bukan di dalam ISR (`buttonISR()`)? Sebutkan dan jelaskan minimal dua Golden Rules of ISRs yang mendasari keputusan ini! <span style=color:red;>(10 Poin)</span>

ISR hanya mengirim command 1 byte melalui Queue, pekerjaan berat didelegasikan ke Task. Dua Golden Rules yang dilanggar jika dht.readTemperature() + Serial.printf() ditaruh di buttonISR():

- Pembacaan DHT11/DHT22 sangat lambat. Jika dieksekusi di ISR, CPU ditahan cukup lama, interrupt lain yang lebih penting tertahan, dan watchdog timer ESP32 bisa me-reset sistem.
- Serial.printf() bersifat blocking dan memakai interrupt UART + buffer internal. Memanggilnya di dalam ISR menyebabkan deadlock. Fungsi yang dipanggil dari ISR harus memakai ...FromISR().

---

### 5. Jelaskan perbedaan tujuan dan cara kerja antara Hardware Interrupt (push button) dan Software Timer (LED heartbeat) dalam konteks sistem ini! <span style=color:red;>(10 Poin)</span>

Hardware Interrupt
men-interrupt task saat tombol ditekan.
Cara kerjanya langsung menghentikan CPU dan melompat ke buttonISR() di konteks hardware, mengabaikan scheduler. 
Merespons permintaan yang sangat dibutuhkan.

Software Timer
Dijalankan sebagai Timer Service/Daemon Task dengan prioritas menengah. Callback heartbeatCallback() berjalan di konteks Task yang diatur scheduler. Tujuannya menampilkan status tanpa memblokir Task utama.