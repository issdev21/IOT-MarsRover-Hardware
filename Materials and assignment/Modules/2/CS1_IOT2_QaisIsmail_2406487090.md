---
title: CS1_IOT2_QaisIsmail_24064870990

---

---
title: 'CS1 Module 2 : Task Management'

---

# CS1 Modul 2 : Task Management

## <span style="color:yellow;">(SCREENSHOT TIAP LANGKAH)</span>

```text
Nama: Qais Ismail
NPM: 2406487090

Group A19:
1. Joshua Riangkamang
2. Michael Christian
3. Qais Ismail
```

---

## Tujuan Praktikum

* Paham mengenai konsep *task scheduling* pada FreeRTOS.
* Dapat mengimplementasikan lebih dari satu *task* dengan prioritas yang beragam.
* Dapat menjalankan beberapa *task* secara periodik dan stabil menggunakan mekanisme timing FreeRTOS.

---

## Kebutuhan

### Hardware

1. **(1x) ESP32**
2. **(1x) Kabel micro-USB**
3. Kabel Jumper
4. LED dan Resistor

### Software

1. Laptop dengan Arduino IDE

---

## Langkah-Langkah Praktikum

### Bagian 1: Siapkan *Software* <span style="color:red;">(20 Poin)</span>

1. Silakan buat *project* baru pada Arduino IDE.
2. Pastikan *board* ESP32 sudah *detected*.
3. Pastikan Serial Monitor dapat digunakan dengan baud rate **115200**.

---

### Bagian 2: Pembuatan *Tasks* <span style="color:red;">(60 Poin)</span>

Pada praktikum ini, ESP32 akan disimulasikan sebagai sebuah **cold storage monitoring system**.

Sistem memiliki 3 *tasks* dengan fungsi dan prioritas yang berbeda:

1. **Task 1 — `LedTask` (Low Priority):**
   LED digunakan sebagai indikator bahwa sistem masih aktif. LED harus menyala dan mati secara periodik dengan periode **1000 ms**.

2. **Task 2 — `SerialTask` (Medium Priority):**
   Membaca *input* dari Serial Monitor setiap **500 ms**. Input digunakan untuk mensimulasikan nilai **temperature threshold** pada sistem cold storage.

   Jika input merupakan angka *integer*, tampilkan:

   ```text
   Temperature threshold received: <value> C
   ```

   Jika input bukan angka *integer*, tampilkan:

   ```text
   Invalid threshold: <input>
   ```

3. **Task 3 — `TickTask` (High Priority):**
   Menjalankan *monitoring cycle* setiap **200 ms**. Setiap siklus, nilai `cycle` bertambah dan dicetak bersama nilai tick FreeRTOS.

   Contoh:

   ```text
   [tick] cycle=5 (t=1000)
   ```

Ketiga *task* harus berjalan secara periodik menggunakan **`vTaskDelayUntil()`**.

Silakan lengkapi kode berikut:

```cpp
#include <Arduino.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <string>

TaskHandle_t xLedTaskHandle    = NULL;
TaskHandle_t xSerialTaskHandle = NULL;
TaskHandle_t xTickTaskHandle   = NULL;

#ifndef LED_BUILTIN
#define LED_BUILTIN 2
#endif

static const int LED_PIN = LED_BUILTIN;

// TODO 1: Isi period time sesuai spesifikasi soal
static const uint32_t LED_PERIOD_MS    = 1000;
static const uint32_t SERIAL_PERIOD_MS = 500;
static const uint32_t TICK_PERIOD_MS   =200;


// ============================================================
// Helper Function
// ============================================================

static bool isInteger(const String& s) {

    // TODO 2: Validasi nilai integer
    //
    // HINT:
    // (1) return false jika s.length() == 0
    if (s.length() == 0) {
        return false;
    }
    // (2) loop setiap karakter
    // (3) index 0 boleh berupa '-' atau '+'
    // (4) karakter lainnya harus berupa digit (0-9)
    for (int i = 0; i < s.length(); i++) { 
        char c = s.charAt(i);
        if (i == 0 && (c == '-' || c == '+')) {
            continue;
        }
        if (!isDigit(c)) {
            return false;
        }
    }
    return true;
}


// ============================================================
// Task 1: LED (Low Priority)
// ============================================================

void vLedTask(void* pv) {

    pinMode(LED_PIN, OUTPUT);

    bool on = false;

    // TODO 3:
    // Ambil nilai tick awal dan siapkan period
    // untuk digunakan oleh vTaskDelayUntil()
    TickType_t xBaselineTime = xTaskGetTickCount();
    const TickType_t xPeriod = pdMS_TO_TICKS(LED_PERIOD_MS);
    while (true) {

        // TODO 4:
        // Toggle LED antara HIGH dan LOW
        on = !on;
        digitalWrite(LED_BUILTIN, on ? HIGH : LOW);
        Serial.printf(
            "[led] status=%d (t=%lu)\n",
            on ? 1 : 0,
            (unsigned long)xTaskGetTickCount()
        );

        // TODO 5:
        // Lakukan delay secara periodik menggunakan
        vTaskDelayUntil(&xBaselineTime, xPeriod);

    }
}


// ============================================================
// Task 2: Serial (Medium Priority)
// ============================================================

void vSerialTask(void* pv) {

    String line;

    Serial.setTimeout(5);

    // TODO 6:
    // Ambil nilai tick awal dan siapkan period
    // untuk digunakan oleh vTaskDelayUntil()
    TickType_t xBaselineTime = xTaskGetTickCount();
    const TickType_t xPeriod = pdMS_TO_TICKS(SERIAL_PERIOD_MS);
    while (true) {

        // TODO 7:
        // Jika terdapat input pada Serial,
        // baca SATU baris input
        line = Serial.readString();
        if (!line.isEmpty()) {
        // TODO 8:
        //
        // Jika input merupakan integer:
        //
        // Temperature threshold received: <value> C
        //
        // Jika bukan integer:
        //
        // Invalid threshold: <input>

            if (isInteger(line)) {
                Serial.printf("Temperature threshold received: %s C\n", line.c_str());
            }
            else {
                Serial.printf("Invalid threshold: %s\n", line.c_str());
            }

        }
        // TODO 9:
        // Lakukan delay secara periodik menggunakan
        // vTaskDelayUntil()
        vTaskDelayUntil(&xBaselineTime, xPeriod);
    }
}


// ============================================================
// Task 3: Tick (High Priority)
// ============================================================

void vTickTask(void* pv) {

    // TODO 10:
    // Ambil nilai tick awal dan siapkan period
    // untuk digunakan oleh vTaskDelayUntil()
    TickType_t xBaselineTime = xTaskGetTickCount();
    const TickType_t xPeriod = pdMS_TO_TICKS(TICK_PERIOD_MS);
    uint32_t cycle = 0;

    while (true) {

        Serial.printf(
            "[tick] cycle=%lu (t=%lu)\n",
            (unsigned long)cycle++,
            (unsigned long)xTaskGetTickCount()
        );

        // TODO 11:
        // Lakukan delay secara periodik menggunakan
        // vTaskDelayUntil()
        xTaskDelayUntil(&xBaselineTime, xPeriod);
    }
}


// ============================================================
// Setup
// ============================================================

void setup() {

    Serial.begin(115200);

    delay(100);

    // TODO 12:
    // Tentukan prioritas ketiga task sesuai spesifikasi soal

    const UBaseType_t PRIO_LED    = 1;
    const UBaseType_t PRIO_SERIAL = 2;
    const UBaseType_t PRIO_TICK   = 3;

    const uint32_t STACK_WORDS = 2048;

    // TODO 13:
    // Buat ketiga task menggunakan xTaskCreate()
    xTaskCreatePinnedToCore(vLedTask, "LedTask", STACK_WORDS, NULL, PRIO_LED, NULL, 1);
    xTaskCreatePinnedToCore(vSerialTask, "SerialTask", STACK_WORDS, NULL, PRIO_SERIAL, NULL, 1);
    xTaskCreatePinnedToCore(vTickTask, "TickTask", STACK_WORDS, NULL, PRIO_TICK, NULL, 1);
}


// ============================================================
// Loop
// ============================================================

void loop() {
    vTaskDelete(NULL);
}
```

---

### Bagian 3: Pengujian <span style="color:red;">(20 Poin)</span>

Setelah program berhasil dijalankan, lakukan pengujian berikut:

1. Jalankan program dan buka Serial Monitor dengan baud rate **115200**.

2. Pastikan `TickTask` menjalankan *monitoring cycle* secara periodik dengan interval sekitar **200 ms**.

3. Masukkan beberapa nilai melalui Serial Monitor, misalnya:

   ```text
   5
   -10
   20
   cold
   abc123
   ```

4. Pastikan `SerialTask` memeriksa input secara periodik setiap sekitar **500 ms**.

5. Pastikan input berupa *integer* menghasilkan output:

   ```text
   Temperature threshold received: <value> C
   ```

6. Pastikan input yang bukan *integer* menghasilkan output:

   ```text
   Invalid threshold: <input>
   ```

7. Pastikan `LedTask` melakukan toggle LED secara periodik setiap sekitar **1000 ms**.

8. Perhatikan nilai tick pada Serial Monitor dan pastikan ketiga *task* tetap berjalan secara bersamaan.

9. Jelaskan mengapa `LedTask` yang memiliki prioritas paling rendah tetap dapat dijalankan walaupun terdapat `SerialTask` dan `TickTask` dengan prioritas lebih tinggi.

Karena LedTask memiliki timing execution yang rendah sehingga scheduler dapat dengan mudah mengalokasikan LedTask untuk dieksekusi.

10. Menurut kalian, apa yang dapat terjadi pada `LedTask` dan `SerialTask` apabila `TickTask` menjalankan `while(true)` tanpa `vTaskDelayUntil()`, `vTaskDelay()`, atau mekanisme *blocking* lainnya?

Karena TickTask memiliki priority yang paling tinggi dan tidak di-block, dia akan starving task-task lainnya atau tidak memberikan kesempatan task lainnya untuk dieksekusi

11. Lakukan analisis dengan lengkap terhadap kode yang kalian kerjakan.

Terdapat 3 task yang dijalankan dengan management timing eksekusi menggunakan scheduler yang meng-assign priority-nya secara manual pada setup(). 

---

### Contoh Output

```text
[tick] cycle=0 (t=200)
[tick] cycle=1 (t=400)
[tick] cycle=2 (t=600)
[tick] cycle=3 (t=800)
[led] status=1 (t=1000)
[tick] cycle=4 (t=1000)

Temperature threshold received: -5 C

[tick] cycle=5 (t=1200)
[tick] cycle=6 (t=1400)

Invalid threshold: cold

[tick] cycle=7 (t=1600)
[tick] cycle=8 (t=1800)
[led] status=0 (t=2000)
[tick] cycle=9 (t=2000)
```

> **Note:** Nilai tick aktual yang muncul pada Serial Monitor dapat sedikit berbeda dari contoh output.

![ss-terminal](https://hackmd.io/_uploads/Sylof--tGx.png)

---

