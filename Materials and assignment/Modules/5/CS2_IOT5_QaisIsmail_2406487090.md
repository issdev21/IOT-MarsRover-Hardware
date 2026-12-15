---
title: CS2 Modul 5 - Software Timer & Hardware Interrupt

---

# CS2 Modul 5 - Software Timer & Hardware Interrupt

> Pembuat Soal: RE

```
Nama    : Qais Ismail
NPM     : 2406487090
```

---

## Good Goy

![image](https://hackmd.io/_uploads/H16URoj9fx.png)

Setelah menjadi antek-antek elit global dan membantu mereka membuat sistem pemantau suhu bumi, kamu pun diperbolehkan masuk ke bunker. Akan tetapi, karena kamu bukan elit, kamu dianggap sebagai *subhuman* dan diberikan fasilitas yang tidak layak.

Setelah melayani para elit 14 jam setiap hari, kamu terpaksa tidur di kamar *trenches* berukuran 2x2 meter, tanpa pemanas/pendingin ruangan. Karena muak, kamu pun memutuskan untuk mencuri 1 unit AC dan heater dari gudang. Tapi karena ruangan kamu sangat kecil dan kamu berada di bawah tanah, perubahan suhu ruangan menjadi begitu cepat, dan kamu harus mengubah suhunya terus menerus. 

Kamu pun mendapat ide untuk membuat **"Smart Temperature Controller"** untuk mengontrol suhu secara otomatis, sehingga kamu bisa tidur nyenyak untuk menghadapi distopia di esok hari.

> Goyim tidur besok jadi budak lagi.

---

## Arsitektur Sistem

Sistem **Smart Temperature Controller** yang kamu buat mensimulasikan kontrol pemanas dan pendingin. Sistem ini mempunyai 3 mode operasi utama dan bereaksi terhadap beberapa *event*:

### State Sistem

1. **IDLE**: Mode normal. Sistem hanya memantau suhu secara berkala setiap **5 detik**. LED biru berkedip setiap **500 ms**.
2. **HEATING**: Mode pemanas. Terjadi jika suhu turun **di bawah ambang batas** (`TEMP_THRESHOLD_LOW`). Sistem menyalakan pemanas, dan LED **merah** menyala solid.
3. **COOLING**: Mode pendingin. Terjadi jika suhu naik **di atas ambang batas** (`TEMP_THRESHOLD_HIGH`). Sistem menyalakan pendingin, dan LED **biru** menyala solid.

### Event Sistem

1. **`SENSOR_READ_TICK` (Periodik)**: Sebuah Software Timer memicu pembacaan sensor DHT22 setiap 5 detik.
2. **`FORCE_READ_BUTTON_PRESS` (Interrupt)**: Tombol, jika ditekan, akan langsung memicu pembacaan sensor, tanpa menunggu timer periodik.
3. **`EMERGENCY_OVERRIDE_BUTTON_PRESS` (Interrupt)**: Tombol kedua, jika ditekan, akan langsung memaksa sistem kembali ke state **IDLE**, tidak peduli apa yang sedang terjadi. Ini adalah tombol darurat.
4. **`SENSOR_DATA_RECEIVED` (Internal)**: Sebuah event yang dikirim oleh Task Pembaca Sensor ke Task Kontrol Utama setelah data berhasil dibaca. Event ini membawa data suhu sebagai payload.

---

## Kebutuhan Sistem

### Hardware

- 1 buah ESP32
- 1 buah sensor DHT22
- 2 buah LED warna berbeda (merah dan biru)
- 2 buah Push Button
- Resistor yang sesuai (misal 220 Ohm)
- Breadboard dan kabel jumper

### Software

- Wokwi (wajib supaya tidak dicambuk)
- Arduino IDE/PlatformIO untuk compile (jika perlu)

---

## Implementasi Program

### Bagian 1: Desain State dan Event <span style=color:red;>(15 Poin)</span>

```cpp
#include <Arduino.h>
#include "DHT.h"

// --- Konfigurasi Pin ---
#define DHT_PIN           4

#define BUTTON_FORCE_PIN  5
#define BUTTON_RESET_PIN 18 // Pin berbeda untuk tombol kedua

#define LED_RED_PIN     2
#define LED_BLUE_PIN    19

#define DHT_TYPE DHT22
DHT dht(DHT_PIN, DHT_TYPE);

// --- Konfigurasi Threshold ---
#define TEMP_THRESHOLD_HIGH 30.0
#define TEMP_THRESHOLD_LOW  25.0

// TODO 1 (5 Poin): Definisikan State Sistem menggunakan enum.
// State: IDLE, HEATING, COOLING
typedef enum {
  // ...
} SystemState_t;

// TODO 2 (5 Poin): Definisikan Tipe Event menggunakan enum.
// Event: SENSOR_READ_TICK, FORCE_READ_BUTTON_PRESS, 
//        EMERGENCY_OVERRIDE_BUTTON_PRESS, SENSOR_DATA_RECEIVED
typedef enum {
  // ...
} EventType_t;

// TODO 3 (5 Poin): Definisikan struct untuk event yang akan dikirim ke Queue.
// Struct ini harus bisa membawa TIPE event dan PAYLOAD (data suhu).
typedef struct {
  // ...
} SystemEvent_t;


// Deklarasi Handle dan Variabel Global
QueueHandle_t eventQueue;
TimerHandle_t sensorReadTimer;
SystemState_t currentState = IDLE;

// Deklarasi fungsi (forward declaration)
void sensorReaderTask(void *parameter);
void controlTask(void *parameter);
void IRAM_ATTR forceReadISR();
void IRAM_ATTR emergencyResetISR();
void sensorTimerCallback(TimerHandle_t xTimer);
void ledBlinkCallback(TimerHandle_t xTimer);
```

---

### Bagian 2: Implementasi RTOS <span style=color:red;>(45 Poin)</span>

```cpp
// (Lanjutan dari kode di atas)

// ===== ISRs dan Callbacks (Producers) =====

void IRAM_ATTR forceReadISR() {
  // TODO 4 (5 Poin): Kirim event FORCE_READ_BUTTON_PRESS ke eventQueue.
  // Buat sebuah struct SystemEvent_t, isi tipenya, dan kirim dari ISR.
}

void IRAM_ATTR emergencyResetISR() {
  // TODO 5 (5 Poin): Kirim event EMERGENCY_OVERRIDE_BUTTON_PRESS ke eventQueue.
}

void sensorTimerCallback(TimerHandle_t xTimer) {
  // TODO 6 (5 Poin): Kirim event SENSOR_READ_TICK ke eventQueue.
}

void ledBlinkCallback(TimerHandle_t xTimer) {
  // TODO 7 (5 Poin): Toggle LED biru
}

// ===== Tasks (Consumers & Workers) =====

// Task ini hanya bertugas membaca sensor dan mengirim hasilnya ke controlTask
void sensorReaderTask(void *parameter) {
  for(;;) {
    // TODO 8 (5 Poin): Tunggu notifikasi untuk memulai pembacaan.
    // Gunakan ulTaskNotifyTake() untuk menunggu sinyal dari controlTask.

    // Setelah dinotifikasi, baca sensor
    float temp = dht.readTemperature();
    if (!isnan(temp)) {
      // Kirim event SENSOR_DATA_RECEIVED beserta payload suhu ke eventQueue
      SystemEvent_t dataEvent;
      dataEvent.type = SENSOR_DATA_RECEIVED;
      dataEvent.temperature_payload = temp;
      xQueueSend(eventQueue, &dataEvent, portMAX_DELAY);
    }
  }
}

// Task ini adalah otak sistem (Finite State Machine)
void controlTask(void *parameter) {
  SystemEvent_t receivedEvent;
  TaskHandle_t sensorTaskHandle = (TaskHandle_t)parameter;

  for (;;) {
    // TODO 9 (20 Poin): Implementasikan State Machine di sini.
    // 1. Tunggu event masuk dari eventQueue.
    
    // 2. Gunakan SWITCH statement pada 'receivedEvent.type'.
    
    // 3. Di dalam setiap 'case', implementasikan logika berdasarkan 'currentState'.
    //    Contoh: case SENSOR_READ_TICK:
    //              // Jika state adalah IDLE, picu pembacaan sensor
    //              xTaskNotifyGive(sensorTaskHandle);
    //              break;
    //    Contoh: case SENSOR_DATA_RECEIVED:
    //              // Baca payload: receivedEvent.temperature_payload
    //              // Jika suhu > threshold, ubah currentState ke COOLING, nyalakan LED biru.
    //              // Jika suhu < threshold, ubah currentState ke HEATING, nyalakan LED merah.
    //              break;
    //    Contoh: case EMERGENCY_OVERRIDE_BUTTON_PRESS:
    //              // Langsung ubah currentState ke IDLE, atur LED ke mode kedip.
    //              break;
    
    // Jangan lupa untuk mengelola LED sesuai dengan setiap perubahan state.
  }
}


// ===== Setup Function =====
void setup() {
  // Inisialisasi Serial, pin, DHT...
  
  // TODO 10 (Tambahan): Lakukan semua inisialisasi RTOS di sini.
  // 1. Buat eventQueue untuk menampung struct SystemEvent_t.
  // 2. Buat sensorReadTimer (periode 5 detik).
  // 3. Buat KEDUA task (sensorReaderTask dan controlTask).
  //    PENTING: Simpan handle dari sensorReaderTask dan kirimkan sebagai parameter ke controlTask.
  // 4. Pasang KEDUA interrupt pada pin tombol yang sesuai.
  // 5. Start software timer.
}

void loop() { 
    vTaskDelay(portMAX_DELAY); 
}
```

---

## Pengujian dan Analisis

### Pengujian <span style=color:red;>(20 Poin)</span>

Lakukan pengujian sistematis berikut dan sediakan bukti screenshot:

1. **Boot & IDLE State:** Tunjukkan sistem menyala, masuk ke mode IDLE, dan LED berkedip biru. <span style="color:red;">**(5 Poin)**</span>

---

![image](https://hackmd.io/_uploads/S1HExw05fx.png)

---

2. **Trigger HEATING/COOLING:** Panaskan atau dinginkan sensor DHT22 dan tekan tombol Force Read. Tunjukkan sistem berhasil masuk ke state HEATING atau COOLING. <span style="color:red;">**(5 Poin)**</span>

---

![image](https://hackmd.io/_uploads/SyynxwCqfg.png)

---

3. **Tombol Force Read:** Saat dalam mode IDLE, tekan tombol Force Read. Tunjukkan bahwa pembacaan sensor langsung terjadi di Serial Monitor. <span style="color:red;">**(5 Poin)**</span>

---

![image](https://hackmd.io/_uploads/r1vxZw09Gx.png)


---

4. **Tombol Emergency Reset:** Saat sistem dalam mode HEATING atau COOLING, tekan tombol Emergency Reset. Tunjukkan bahwa sistem langsung kembali ke mode IDLE (LED kembali berkedip biru). <span style="color:red;">**(5 Poin)**</span>

---

![image](https://hackmd.io/_uploads/r1s8-PA9fl.png)

---

#### Link Wokwi: [wokwi.com/your-project](https://wokwi.com/projects/476857402879279105)

---

### Analisis <span style=color:red;>(20 Poin)</span>

1. Jelaskan mengapa menggunakan satu Event Queue yang membawa struct event lebih *scalable* dan mudah dikelola daripada menggunakan beberapa Queue atau Semaphore terpisah untuk setiap jenis event! <span style="color:red;">(10 Poin)</span>

---

Menggunakan satu queue utama dengan struct event jauh lebih scalable dan mudah dikelola karena terdapat 1 single blocking point (xQueueReceive), sehingga controlTask tidak perlu melakukan polling yang sulit atau mengelola banyak queue/semaphore secara paralel. Urutan eksekusi menjadi terutut karena FIFO untuk seluruh event dari berbagai producer , sehingga dapat menghemat alokasi RAM FreeRTOS. Arsitektur ini juga mudah untuk di-extend karena penambahan event baru dapat dilakukan dengan menambahkan nilai pada enum dan cabang switch-case di FSM, tanpa perlu membuat objek synchronization primitive baru atau merombak alur task.

---

2. Arsitektur ini memisahkan `sensorReaderTask` (yang hanya membaca data) dari `controlTask` (yang hanya membuat keputusan). Apa keuntungan utama dari pemisahan ini, terutama jika pembacaan sensor di masa depan menjadi proses yang sangat lambat atau kompleks? <span style="color:red;">(10 Poin)</span>

---

Keuntungan adalah decoupling I/O yang lambat dari inti control logic, sehingga controlTask tidak pernah mengalami blocking saat sensor sedang membaca data. Karena dipisah, sistem tetap mempertahankan latensi rendah dan respons yang tinggi terhadap critical event real time seperti EMERGENCY_OVERRIDE_BUTTON_PRESS dari tombol. Jika proses penggunaan sensor nantinya memakan waktu lama, prioritas CPU dapat dialokasi dan manajemen timing diatur secara terpisah untuk tiap task.
