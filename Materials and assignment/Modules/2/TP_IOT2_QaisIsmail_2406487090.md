---
title: Tugas Pendahuluan 2 - Task Management

---

# Tugas Pendahuluan Modul 2 - Task Management
Pembuat Soal: JD
```
Nama  : Qais Ismail
NPM   : 2406487090
```

> **Catatan:** Soal Programming tidak perlu mencantumkan referensi. Untuk setiap soal Teori, gunakan minimal 2 referensi.

## Teori

### 1. Scheduling pada Sistem IoT Real-Time (15 Poin)

Sebuah sistem *smart greenhouse* menggunakan ESP32 untuk menjalankan beberapa task secara bersamaan:

* membaca sensor suhu setiap 200 ms,
* membaca kelembapan tanah setiap 500 ms,
* mengendalikan pompa air,
* mengirim data ke server setiap 5 detik,
* print data ke Serial Monitor.

Mengenai pentingnya task management, coba jelaskan singkat:

a. apa yang dapat terjadi apabila salah satu task menggunakan CPU terlalu lama?
b. dampaknya terhadap task yang memiliki kebutuhan waktu lebih ketat?
c. bagaimana scheduler dapat membantu menjaga responsivitas sistem?

a. Beberapa task yang seharusnya dieksekusi jadi terhalangi untuk dieksekusi karena cpu sedang digunakan yang akan menyebabkan lag atau jitter.
b. task tersebut akan sering mengalami delay, lag atau jitter.
c. scheduler akan me-manage timing ekseskusi task pada cpu agar semua task tereksekusi dan tidak terlewat deadline, sehingga lag ataupun jitter tidak akan terjadi.

### Referensi:

* [1]Digilab DTE UI, ‘Log in to the Site | My Page’, Ui.ac.id. Accessed: Sep. 09, 2026. [Online]. Available: https://emas3.ui.ac.id/pluginfile.php/5445500/mod_resource/content/1/M2_Task%20Management.md
* [2]S. Abolhassani Khajeh, M. Saberikamarposhti, and A. M. Rahmani, ‘Real-Time Scheduling in IoT Applications: A Systematic Review’, Sensors, vol. 23, no. 1, p. 232, Jan. 2023, doi: 10.3390/s23010232.

---

### 2. Run-to-Completion vs Round Robin (15 Poin)

Perhatikan dua sistem berikut:

**Sistem A:**
ESP32 hanya menjalankan beberapa proses sederhana yang berlangsung sangat singkat, seperti membaca tombol, memperbarui status LED, dan memproses sebuah event sederhana.

**Sistem B:**
ESP32 menjalankan beberapa task yang aktif secara terus-menerus, misalnya membaca sensor, mengirim data melalui Wi-Fi, memperbarui display, dan melakukan logging.

Bandingkan pendekatan **Run-to-Completion (RTC)** dan **Round Robin (RR)** apabila diterapkan pada kedua sistem tersebut!

Sistem A ketika menggunakan RTC akan berjalan dengan lancar karena setiap task memiliki waktu yang singkat sehingga tidak harus mengubah urutan eksekusi task dan tidak harus meng-interupt task yang sedang dieksekusi melainkan hanya mengikuti sequence-nya saja dan bonusnya mudah diterapkan. Jika sistem A yang menggunakan RR konsekuensinya akan menambah waktu eksekusi karena selain task yang harus dijalankan, CPU juga harus melakukan context switching yang mana menambah waktu penggunaan CPU dan juga tidak hemat resource dan terlalu overkill sehingga boros dalam konsumsi daya.

Sistem B akan cocok menggunakan RR karena RR akan membagi waktu eksekusi untuk seluruh task dengan adil. RR akan menyelesaikan eksekusi task secara keseluruhan bahkan yang timing-nya panjang sekalipun dengan mencicilnya pada beberapa time slices sehingga tidak harus menunggu satu task selesai untuk mengeksekusi task lainnya, sisa dari bagian task yang belum sepenuhnya tereksekusi akan dieksekusi di lain waktu. Dari sanalah jitter atau lag dari banyaknya input atau output (task) yang diimplementasikan dapat terhindari. Jika sistem B menggunakan RTC yang akan terjadi adalah lag karena setiap task akan memiliki timing eksekusi yang berbeda-beda dan mereka dieksekusi secara sequential, setiap task dieksekusi hingga selesai dan tanpa dipecah-pecah sehingga untuk berpindah ke task selanjutnya akan memakan waktu jika eksekusi task sebelumnya memakan waktu, dari situlah lag terjadi.

### Referensi:

* [1]C. Walls, ‘The Scheduler – Implementation - Embedded’, Embedded. Accessed: Sep. 10, 2026. [Online]. Available: https://www.embedded.com/the-scheduler-implementation/
* [2]GeeksforGeeks, ‘Round Robin Scheduling in Operating System’, GeeksforGeeks. Accessed: Sep. 10, 2026. [Online]. Available: https://www.geeksforgeeks.org/operating-systems/round-robin-scheduling-in-operating-system/

---

### 3. Earliest Deadline First dalam Kondisi Overload (15 Poin)

Algoritma **Earliest Deadline First (EDF)** memilih task dengan deadline terdekat untuk dijalankan terlebih dahulu.

Mengapa EDF dapat dianggap optimal pada kondisi tertentu? apakah menurut kalian EDF selalu lebih baik dibanding scheduler berbasis fixed priority? dan dalam kondisi apa EDF buruk?

EDF akan berjalan dengan optimal pada processor dengan single core karena EDF akan men-schedule task dengan deadline terdekat sehingga dapat dipastikan tidak ada deadline yang miss. 
EDF tidak akan selalu lebih baik karena pada system yang memiliki sequence eksekusi task yang pasti, fix priority scheduling lebih baik karena tidak ada cpu overhead untuk merekalkulasi priority dari setiap task-nya seperti pada EDF yang mana menggunakan dynamic priority assignment. 
EDF buruk jika digunakan pada sebuah system IoT yang memilki input atau output yang critical, karena EDF hanya melihat urgensi berdasarkan deadline bukan berdasarkan seberapa penting actuators tersebut bekerja pada sistem tersebut, jika actuator tersebut miss deadline-nya dikarenakan task sebelumnya memiliki deadline terlebih dahulu dan time execution yang panjang, hasilnya bisa merusak sistem.

### Referensi:

* [1]GeeksforGeeks, ‘Earliest Deadline First (EDF) CPU Scheduling Algorithm’, GeeksforGeeks. Accessed: Sep. 10, 2026. [Online]. Available: https://www.geeksforgeeks.org/operating-systems/earliest-deadline-first-edf-cpu-scheduling-algorithm/
* [2]S. Datta, ‘Baeldung’, Baeldung on Computer Science. Accessed: Sep. 10, 2026. [Online]. Available: https://www.baeldung.com/cs/scheduling-earliest-deadline-first
* [3]GeeksforGeeks, ‘Fixedpriority Preemptive Scheduling’, GeeksforGeeks. Accessed: Sep. 10, 2026. [Online]. Available: https://www.geeksforgeeks.org/operating-systems/fixed-priority-pre-emptive-scheduling/

---

### 4. Priority, Starvation, dan Priority Inversion (20 Poin)

Sebuah sistem IoT memiliki tiga task:

| Task   | Fungsi                      | Karakteristik                            |
| ------ | --------------------------- | ---------------------------------------- |
| Task A | Membaca sensor keselamatan  | Harus merespons sangat cepat             |
| Task B | Mengirim data melalui Wi-Fi | Membutuhkan waktu pemrosesan cukup besar |
| Task C | Menyimpan log               | Tidak terlalu sensitif terhadap waktu    |

Jelaskan bagaimana kalian menentukan prioritas untuk ketiga task tersebut! Jangan lupakan faktor starvation, blocking, latency tinggi, dan priority inversion.

Urgensi Task A sangatlah tinggi maka akan diberikan priority tertinggi karena membutuhkan latency yang rendah. Dengan priority yang tinggi, otomatis dia akan preempt task lainnya yang sedang berjalan. Untuk menghindari starvation pada Task B dan Task C, Task A wajib dimasukan ke fase blocking setelah selesai membaca sensor. 

Task B harus diberikan medium priority karena pemrosesan Wi-Fi dan protokolnya membutuhkan waktu komputasi CPU yang besar. Memberikan Task B highest priority menyebabkan starvation pada Task A sehingga memblokir pembacaan sensor keselamatan. Tetapi memberikan Task B pada lowest priority akan membuat proses pengiriman data terus-menerus di-preempt oleh task lain yang dapat menyebabkan network timeout dan terputusnya koneksi Wi-Fi. Dengan memberikan medium priority sistem memastikan bahwa Task B hanya akan diinterupsi oleh Task A saat terjadi kondisi darurat, tetapi Task B akan menggunakan CPU untuk menyelesaikan pengiriman data tanpa diganggu oleh Task C.

Task C harus diberikan lowest priority karena logging data sama sekali tidak sensitif terhadap waktu dan tugas ini hanya dieksekusi ketika Task A dan Task B sedang berada dalam fase blocking. Memberikan Task C prioritas terendah dilakukan untuk menghindari preemption yang dapat menyebabkan latensi tinggi pada sensor keselamatan atau mengganggu throughput transmisi Wi-Fi. Tetapi untuk menghindari priority inversion ketika misal Task C sedang mengunci memori saat Task A membutuhkannya, OS wajib menggunakan protokol priority inheritance.

### Referensi:

* [1]S. Hymel, ‘RTOS Task Scheduling and Prioritization’, Digikey.com. Accessed: Sep. 10, 2026. [Online]. Available: https://www.digikey.com/en/maker/projects/introduction-to-rtos-solution-to-part-3-task-scheduling/8fbb9e0b0eed4279a2dd698f02ce125f
* [2]GeeksforGeeks, ‘Priority Scheduling in Operating System’, GeeksforGeeks. Accessed: Sep. 10, 2026. [Online]. Available: https://www.geeksforgeeks.org/operating-systems/priority-scheduling-in-operating-system/
* [3]GeeksforGeeks, ‘Priority Inversion in Operating Systems’, GeeksforGeeks. Accessed: Sep. 10, 2026. [Online]. Available: https://www.geeksforgeeks.org/operating-systems/priority-inversion/

---

## Programming

### 5. Periodic Task dan Priority pada ESP32 (35 Poin)

Buat sebuah program ESP32 menggunakan FreeRTOS yang memiliki **3 tasks** berikut:

#### 1. `LedTask`

* Prioritas paling rendah.
* Melakukan toggle `LED_BUILTIN` setiap **250 ms**.
* Harus berjalan secara periodik dan stabil.

#### 2. `SensorTask`

* Prioritas menengah.
* Tidak perlu menggunakan sensor fisik.
* Simulasikan pembacaan sensor menggunakan sebuah counter yang bertambah setiap **500 ms**.
* Cetak ke Serial:

```text
[tick] SensorTask : value = X
```

#### 3. `MonitorTask`

* Prioritas paling tinggi.
* Berjalan setiap **1000 ms**.
* Mencetak informasi berikut ke Serial:

```text
[tick] MonitorTask : system alive
```

### Acceptance Criteria

1. Ketiga task harus berjalan menggunakan FreeRTOS task (vTaskDelayUntil())
2. Masing-masing task harus memiliki prioritas berbeda.
3. Task periodik harus dijalankan secara **stable**, tidak drift.
4. Gunakan nilai tick RTOS pada output Serial.
5. Program tidak boleh menggunakan `delay()` dari Arduino.
6. Program harus tetap menjalankan ketiga task secara bersamaan.

Contoh format output:

```text
[500] SensorTask : value = 1
[1000] MonitorTask : system alive
[1000] SensorTask : value = 2
[1500] SensorTask : value = 3
[2000] MonitorTask : system alive
[2000] SensorTask : value = 4
```

### Code Kalian:

```cpp
#include <Arduino.h>

void ledTask(void *pvParameters) {
    TickType_t xBaselineTime = xTaskGetTickCount();
    const TickType_t xPeriod = pdMS_TO_TICKS(250);
    bool state = false;

    for (;;) {
        vTaskDelayUntil(&xBaselineTime, xPeriod);
        state = !state;
        digitalWrite(LED_BUILTIN, state ? HIGH : LOW); 
    }
}

void sensorTask(void *pvParameters) {
    TickType_t xBaselineTime = xTaskGetTickCount();
    const TickType_t xPeriod = pdMS_TO_TICKS(500);
    int count = 0;

    for (;;) {
        vTaskDelayUntil(&xBaselineTime, xPeriod);
        count++;
        Serial.printf("[%u] Sensor task: value = %d\n", (uint32_t)xTaskGetTickCount(), count);
    }
}

void monitorTask(void *pvParameters) {
    TickType_t xBaselineTime = xTaskGetTickCount();
    const TickType_t xPeriod = pdMS_TO_TICKS(1000);

    for (;;) {
        vTaskDelayUntil(&xBaselineTime, xPeriod);
        Serial.printf("[%u] Monitor task: system alive\n", (uint32_t)xTaskGetTickCount());
    }
}

void setup() {
    Serial.begin(115200);
    pinMode(BUILTIN_LED, OUTPUT);
    vTaskDelay(pdMS_TO_TICKS(1000));

    xTaskCreatePinnedToCore(ledTask, "LedTask", 2048, NULL, 1, NULL, 1);
    xTaskCreatePinnedToCore(sensorTask, "SensorTask", 2048, NULL, 2, NULL, 1);
    xTaskCreatePinnedToCore(monitorTask, "MonitorTask", 2048, NULL, 3, NULL, 1);
}

void loop() {
    vTaskDelete(NULL);
}
```

### Analisa Singkat

Pada kode di atas setiap task tidak berjalan di dalam loop() secara sequential melainkan mereka masing-masing mengeksekusi dirinya sendiri dengan loop-nya masing-masing. Dengan pembagian priority yang diberikan pada setup(), setiap task akan berjalan sesuai dengan priority-nya yang akan diatur oleh freeRTOS. 
