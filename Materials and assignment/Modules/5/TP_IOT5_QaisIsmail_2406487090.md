---
title: TP Modul 5 - Hardware Interupt & Software Timer

---

# TP Modul 5 - Hardware Interupt & Software Timer

> Pembuat Soal: RE

```
Nama  : Qais Ismail
NPM   : 2406487090
```

---

## Teori (70 Poin)

### 1. Jelaskan masalah utama dari penggunaan fungsi `delay()` pada sistem multitasking RTOS, mengapa fungsi ini tergolong *blocking*, serta bagaimana alternatif *non-blocking* dari RTOS mengatasinya? <span style="color:red;">(10 Poin)</span>

---

Masalah utama penggunaan fungsi delay() pada RTOS adalah fungsi ini melakukan polling CPU yang secara terus-menerus memakan cycle CPU core. Hal ini menghalangi RTOS scheduler untuk mengalokasikan eksekusi ke task lain yang memiliki prioritas sama atau lebih rendah pada core tersebut, sehingga merusak efisiensi multitasking dan pemrosesan real-time.

Fungsi delay() masuk blocking karena menahan eksekusi task secara paksa tanpa melepaskan kontrol CPU ke scheduler kernel menyebabkan task tetap berada dalam state running dan tidak pernah berpindah ke state blocked.

Alternatif non-blocking dari RTOS adalah menggunakan vTaskDelay() atau vTaskDelayUntil(). Fungsi ini mengubah state task dari running menjadilocked selama jumlah tick tertentu. Selama task berada dalam state Blocked, scheduler RTOS dapat melakukan context switch untuk memberikan siklus CPU kepada task lain yang berada pada state Ready.

### Referensi:

- [1]Digikey, ‘FreeRTOS Software Timers’, Digikey.com. Accessed: Sep. 29, 2026. [Online]. Available: https://www.digikey.com/en/maker/projects/introduction-to-rtos-solution-to-part-8-software-timers/0f64cf758da440a29476165a5b2e577e
- [2]FreeRTOS, ‘vTaskDelay() - FreeRTOSTM’, Freertos.org. Accessed: Sep. 29, 2026. [Online]. Available: https://www.freertos.org/Documentation/02-Kernel/04-API-references/02-Task-control/01-vTaskDelay 

---

### 2. Bandingkan Software Timer dan Hardware Interrupt pada FreeRTOS di ESP32 berdasarkan trigger, prioritas & latency, serta kasus penggunaannya! Berikan satu contoh skenario konkret untuk masing-masing. <span style="color:red;">(15 Poin)</span>

---

Software Timer di-trigger oleh RTOS tick timer melalui daemon task `prvTimerTask` dan berjalan di task context dengan prioritas terbatas, sehingga menghasilkan latency lebih tinggi karena overhead dari queue dan context switching. Hardware Interrupt di-trigger langsung oleh sinyal dari peripheral seperti perubahan sinyal GPIO atau hardware timer expiry dan dieksekusi dalam interrupt context di atas seluruh prioritas task sehingga jauh lebih cepat.

Software Timer digunakan untuk blinking lampu LED setiap 2 detik. Hardware Interrupt digunakan untuk pemrosesan sinyal tombol emergency stop pada krl.

### Referensi:

- [1]Digikey, ‘FreeRTOS Software Timers’, Digikey.com. Accessed: Sep. 29, 2026. [Online]. Available: https://www.digikey.com/en/maker/projects/introduction-to-rtos-solution-to-part-8-software-timers/0f64cf758da440a29476165a5b2e577e
- [2]FreeRTOS, ‘FreeRTOS Software Timers - FreeRTOSTM’, Freertos.org. Accessed: Sep. 29, 2026. [Online]. Available: https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/05-Software-timers/03-Timer-daemon-configuration
---

### 3. Sebutkan dan jelaskan minimal tiga aturan dari "The Golden Rules of ISRs". Mengapa aturan-aturan ini sangat krusial untuk dipatuhi saat menulis kode interrupt? <span style="color:red;">(15 Poin)</span>

---

The Golden Rules of ISRs:

1. Keep ISR short and fast, kode di dalam ISR harus mengeksekusi sesingkat dan secepat mungkin. Jangan ada komputasi berat, loop panjang atau matematika yang kompleks.

2. Do not call blocking API, dilarang calling fungsi yang bersifat blocking seperti delay(), vTaskDelay(), atau I/O yang lambat seperti Serial.print(). Gunakan API RTOS khusus ISR yang berakhiran xxxFromISR().

3. Defer work to a task, pindahkan (defer) pemrosesan data berat dari ISR ke task yang memiliki prioritas tinggi menggunakan queue, semaphore, atau task notification.

Karena ISR dieksekusi dengan prioritas tertinggi di luar task scheduler. Jika ISR berjalan terlalu lama atau ter-block, semua task lain dan interrupt yang prioritasnya rendah akan tertahan sehingga akan terjadi watchdog timer reset, merusak stack, merusak real-time sistem dan sistem bisa crash.

### Referensi:

- [1]University of Wisconsin–Madison, ‘ECE353: Introduction to Microprocessor Systems’, ECE353: Introduction to Microprocessor Systems. Accessed: Sep. 29, 2026. [Online]. Available: https://ece353.engr.wisc.edu/freertos/freertos-interrupt-management/
- [2]FreeRTOS, ‘Deferred Interrupt Handling - FreeRTOSTM’, Freertos.org. Accessed: Sep. 29, 2026. [Online]. Available: https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/11-Deferred-interrupt-handling

---

### 4. Jelaskan perbedaan *execution context* antara ISR dan *callback function* Software Timer. Mengapa "The Golden Rules of ISRs" jauh lebih ketat dibanding *callback*, dan apa dampak buruk pada sistem jika operasi *blocking* dipanggil pada masing-masing konteks tersebut? <span style="color:red;">(15 Poin)</span>

---

Perbedaan execution context:
ISR berjalan pada Interrupt Context di level hardware di luar kontrol RTOS task scheduler, menggunakan interrupt stack tersendiri, dan menyelak eksekusi task yang sedang berjalan.

Callback software timer berjalan pada task context di dalam environment timer service/daemon task `prvTimerTask` yang diatur langsung oleh scheduler FreeRTOS.

Aturan ISR lebih ketat karena ISR mengeksekusi di level hardware interrupt dan menginterupsi scheduler kernel itu sendiri. Kesalahan pada ISR dapat merusak sistem. Callback software timer berjalan sebagai task biasa, sehingga tidak menginterupsi level hardware interrupt.

Dampak Buruk Operasi Blocking-nya:
Pada ISR memanggil fungsi blocking akan mengunci CPU pada hardware interrupt context. Scheduler RTOS tidak dapat melakukan context switch, interrupt lain terhalang, dan men-trigger interrupt watchdog timeout yang menyebabkan sistem crash.

Pada callback software timer, memanggil fungsi blocking akan memblokir Timer Daemon Task menyebabkan seluruh software timer lain di dalam sistem tidak dapat diproses dan timer queue akan stall.

### Referensi:

- [1]FreeRTOS, ‘FreeRTOS Software Timers - FreeRTOSTM’, Freertos.org. Accessed: Sep. 29, 2026. [Online]. Available: https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/05-Software-timers/02-Timer-service-daemon-task
- [2]Digikey, ‘FreeRTOS Software Timers’, Digikey.com. Accessed: Sep. 29, 2026. [Online]. Available: https://www.digikey.com/en/maker/projects/introduction-to-rtos-solution-to-part-8-software-timers/0f64cf758da440a29476165a5b2e577e
---

### 5. Berdasarkan prinsip *"deferring work from ISR to a task"*, perhatikan pseudocode berikut yang melanggar aturan tersebut: <span style="color:red;">(15 Poin)</span>

```cpp
// DESAIN YANG SALAH
void IRAM_ATTR on_button_press_isr() {
  // Melakukan operasi yang lambat di dalam ISR
  float temperature = dht.readTemperature(); 
  
  // Melakukan operasi I/O yang blocking di dalam ISR
  Serial.printf("Tombol ditekan! Suhu saat ini: %.2f C\n", temperature); 
}
```

- Sebutkan minimal dua aturan "Golden Rules of ISRs" yang dilanggar.
- Perbaiki pseudocode di atas menggunakan arsitektur yang benar (menggunakan ISR, Task, dan mekanisme sinkronisasi seperti Queue).
- Jelaskan keunggulan arsitektur baru tersebut dari segi stabilitas dan responsivitas sistem.

---

Melakukan pemerosesan I/O blocking yaitu Serial.printf di dalam ISR.
Melakukan operasi pembacaan sensor yang lambat dht.readTemperature() di dalam ISR.
Tidak memisahkan pemrosesan berat ke task context.

```cpp
QueueHandle_t buttonQueue;

void IRAM_ATTR on_button_press_isr() {
  BaseType_t xHigherPriorityTaskWoken = pdFALSE;
  bool event = true;
  xQueueSendFromISR(buttonQueue, &event, &xHigherPriorityTaskWoken);
  portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}

void buttonTask(void *pvParameters) {
  bool event;
  while (1) {
    if (xQueueReceive(buttonQueue, &event, portMAX_DELAY) == pdTRUE) {
      float temperature = dht.readTemperature();
      Serial.printf("Button pressed, current temperature: %.2f C\n", temperature);
    }
  }
}
```
ISR mengeksekusi dengan cepat karena hanya mengirim sinyal ke queue menghindari watchdog timer reset dan tidak memblokir interrupt hardware lainnya. Sinyal dari tombol yang ditekan dapat ditangkap secara real-time oleh ISR, sementara pemrosesan lambat di-deferred untuk dijalankan di task context.

### Referensi:

- [1]SourceVu, ‘portYIELD_FROM_ISR - Syntax, References, Description’, Sysprogs.com. Accessed: Sep. 29, 2026. [Online]. Available: https://sourcevu.sysprogs.com/stm32/Libraries/FreeRTOS/macros/portYIELD_FROM_ISR
- [2]FreeRTOS, ‘xQueueSendFromISR - FreeRTOSTM’, Freertos.org. Accessed: Sep. 29, 2026. [Online]. Available: https://www.freertos.org/Documentation/02-Kernel/04-API-references/06-Queues/04-xQueueSendFromISR
---

## Programming (30 Poin)

### 6. Buatlah program multitasking pada ESP32 yang menjalankan 3 tugas secara independen menggunakan **3 buah Software Timer**: <span style="color:red;">(30 Poin)</span>

#### Ketentuan Utama:

- Dilarang keras menggunakan `delay()` atau `vTaskDelay()` di dalam *callback function*.

#### Spesifikasi Program:

1. Kedipkan **built-in LED** ESP32 dengan interval **500 ms**.
2. Tampilkan pesan `[INFO] System is running...` pada Serial Monitor setiap 3 detik.
3. Tampilkan pesan `[WARN] System check on odd second: [timestamp]` khusus pada detik genap (detik ke-2, 4, 6, dst.), dengan `[timestamp]` berisi waktu berjalan dalam ms.

#### Output yang Diharapkan:

1. **Kode program**.
2. **Screenshot Serial Monitor** yang menunjukkan kedua pesan `[INFO]` dan `[WARN]` muncul dengan interval yang benar.
3. **Video pendek** yang menunjukkan LED berkedip cepat secara konstan, sementara pesan di Serial Monitor muncul sesuai jadwal, membuktikan semua task berjalan secara independen dan non-blocking.

---

#### Contoh *Output*:

![Contoh Output](https://hackmd.io/_uploads/HJ0gAPB9Mg.png)

---

#### Kode Template:
```cpp
#include <Arduino.h>

// --- Konfigurasi Pin ---
#define LED_PIN 2

// TODO 1: Deklarasikan TIGA handle untuk Software Timer.
// Beri nama yang deskriptif untuk setiap timer (LED, Info, dan Warning).
TimerHandle_t ledTimerHandle;
TimerHandle_t infoTimerHandle;
TimerHandle_t warnTimerHandle;


// --- Fungsi Callback ---

// TODO 2: Buat callback untuk timer LED.
// Dipanggil setiap 500ms untuk membalik (toggle) state LED.
void ledTimerCallback(TimerHandle_t xTimer) {
  // Isi kode di sini
}

// TODO 3: Buat callback untuk timer pesan INFO.
// Dipanggil setiap 3000ms untuk mencetak pesan [INFO] System is running...
void infoTimerCallback(TimerHandle_t xTimer) {
  // Isi kode di sini
}

// TODO 4: Buat callback untuk timer pesan WARNING.
// Timer ini di-set untuk berjalan setiap 1000ms (1 detik).
// Gunakan millis() untuk mendapatkan timestamp (dalam detik).
// Cek apakah timestamp (dalam detik) adalah angka GENAP (detik ke-2, 4, 6, dst.).
// Jika ya, cetak pesan: [WARN] System check on odd second: [timestamp]
void warnTimerCallback(TimerHandle_t xTimer) {
  // Isi kode di sini
}


void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  Serial.println("--- Tugas Pendahuluan Modul 5 ---");

  // TODO 5: Buat dan konfigurasikan KETIGA software timer dengan xTimerCreate().
  // - ledTimer : 500ms
  // - infoTimer: 3000ms
  // - warnTimer: 1000ms
  
  // TODO 6: Start ketiga timer yang sudah dibuat menggunakan xTimerStart().
  // Pastikan untuk memeriksa apakah handle timer tidak NULL sebelum memanggil xTimerStart().
  
}

void loop() {
  // Dibiarkan kosong. Semua pekerjaan ditangani oleh RTOS Timers.
  vTaskDelay(portMAX_DELAY);
}
```
---

#### Kode Praktikan

```cpp
#include <Arduino.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>

// --- Konfigurasi Pin ---
#define LED_PIN 2

// TODO 1: Deklarasikan TIGA handle untuk Software Timer.
// Beri nama yang deskriptif untuk setiap timer (LED, Info, dan Warning).
TimerHandle_t ledTimerHandle;
TimerHandle_t infoTimerHandle;
TimerHandle_t warnTimerHandle;


// --- Fungsi Callback ---

// TODO 2: Buat callback untuk timer LED.
// Dipanggil setiap 500ms untuk membalik (toggle) state LED.
void ledTimerCallback(TimerHandle_t xTimer) {
  digitalWrite(LED_PIN, !digitalRead(LED_PIN));
}

// TODO 3: Buat callback untuk timer pesan INFO.
// Dipanggil setiap 3000ms untuk mencetak pesan [INFO] System is running...
void infoTimerCallback(TimerHandle_t xTimer) {
  Serial.println("[INFO] System is running...");
}

// TODO 4: Buat callback untuk timer pesan WARNING.
// Timer ini di-set untuk berjalan setiap 1000ms (1 detik).
// Gunakan millis() untuk mendapatkan timestamp (dalam detik).
// Cek apakah timestamp (dalam detik) adalah angka GENAP (detik ke-2, 4, 6, dst.).
// Jika ya, cetak pesan: [WARN] System check on odd second: [timestamp]
void warnTimerCallback(TimerHandle_t xTimer) {
  uint32_t timestamp_ms = millis();
  uint32_t seconds = timestamp_ms / 1000;
  
  if (seconds % 2 == 0) {
    Serial.printf("[WARN] System check on even second: %u\n", timestamp_ms);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  Serial.println("--- Tugas Pendahuluan Modul 5 ---");

  // TODO 5: Buat dan konfigurasikan KETIGA software timer dengan xTimerCreate().
  // - ledTimer : 500ms
  // - infoTimer: 3000ms
  // - warnTimer: 1000ms
  ledTimerHandle = xTimerCreate("LED Timer", pdMS_TO_TICKS(500), pdTRUE, (void *)0, ledTimerCallback);
  infoTimerHandle = xTimerCreate("Info Timer", pdMS_TO_TICKS(3000), pdTRUE, (void *)1, infoTimerCallback);
  warnTimerHandle = xTimerCreate("Warn Timer", pdMS_TO_TICKS(1000), pdTRUE, (void *)2, warnTimerCallback);
  
  // TODO 6: Start ketiga timer yang sudah dibuat menggunakan xTimerStart().
  // Pastikan untuk memeriksa apakah handle timer tidak NULL sebelum memanggil xTimerStart().
  if (ledTimerHandle != NULL)  xTimerStart(ledTimerHandle, 0);
  if (infoTimerHandle != NULL) xTimerStart(infoTimerHandle, 0);
  if (warnTimerHandle != NULL) xTimerStart(warnTimerHandle, 0);
}

void loop() {
  // Dibiarkan kosong. Semua pekerjaan ditangani oleh RTOS Timers.
  vTaskDelay(portMAX_DELAY);
}
```

---

#### Output Serial

![image](https://hackmd.io/_uploads/SJ6gGHYqMg.png)

---

#### Video Singkat

**Link YouTube:** https://youtu.be/3xNWp1rHFm4

---

#### Analisis Kode: 

Program ini mengeksekusi tiga concurrent scheduling. Software Timer digunakan untuk mengatasi masalah dari delay() dengan membuat tiga handle xTimerCreate(). Setiap timer men-trigger fungsinya masing-masing di 500ms untuk callback LED, 3000ms callback INFO, dan timer log WARNING di 1000ms. Seluruh pemrosesan timer dikontrol oleh task sistem Timer Daemon Task di background RTOS.
