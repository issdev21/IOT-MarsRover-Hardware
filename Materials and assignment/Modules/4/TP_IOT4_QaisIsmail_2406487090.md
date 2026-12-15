---
title: Tugas Pendahuluan Modul 4 - Deadlock & Synchronization

---

# Tugas Pendahuluan Modul 4 - Deadlock & Synchronization

Pembuat Soal: CH

```
Nama  : Qais Ismail
NPM   : 2406487090
```

### A. Teori (60 poin)

1. Jelaskan perbedaan antara paralelisme dan konkurensi dalam eksekusi task/program! [10 poin]

Paralelisme mengeksekusi beberapa task benar-benar secara parallel atau task dieksekusi secara bersamaan, sedangkan konkurensi artinya cpu core mengeksekusi beberapa task secara bergantian atau preemptive menggunakan context switching dengan sangat cepat sehingga terlihat seperti berjalan secara parallel.

### Referensi
* [1]GeeksforGeeks, ‘Difference Between Concurrency and Parallelism’, GeeksforGeeks. Accessed: Sep. 22, 2026. [Online]. Available: https://www.geeksforgeeks.org/operating-systems/difference-between-concurrency-and-parallelism/
* [2]Core Dumped, The Most Successful Idea in Computer Science, (Sep. 25, 2024). Accessed: Sep. 22, 2026. [Video]. Available: https://www.youtube.com/watch?v=LDhoD4IVElk


2. Jelaskan bagaimana interaksi antar task yang berjalan secara konkurensi dapat menimbulkan masalah Race Condition saat mengakses shared resources[10 poin]

Misal terdapat 2 tasks, task A dan task B yang menggunakan global variable yang sama. Ketika task A ingin menggunakan value di dalam variable tersebut tiba-tiba task A dihentikan untuk menjalankan task B. Task B meng-update value dari global variable tersebut dan selesai menjalankan eksekusi, kemudian ketika giliran task A yang menjalankan eksekusi, nilai pada global variable telah berubah dan tentunya mempengaruhi hasil dari perhitungan pada task B.

### Referensi
* [1]Digikey, ‘FreeRTOS Mutex Example’, Digikey.com. Accessed: Sep. 22, 2026. [Online]. Available: https://www.digikey.com/en/maker/projects/introduction-to-rtos-solution-to-part-6-freertos-mutex-example/c6e3581aa2204f1380e83a9b4c3807a6
* [2]Race Conditions, ‘Race Conditions’, ECE353: Introduction to Microprocessor Systems. Accessed: Sep. 22, 2026. [Online]. Available: https://ece353.engr.wisc.edu/freertos/race-conditions/


3. Jelaskan cara kerja mutex dan bagaimana hal tersebut dapat mencegah race condition. [10 poin]

Mutex akan memberikan giliran eksekusi dari beberapa task yang memiliki critical section (bagian program yang dapat mengubah nilai global variable) yang sama. Ketika suatu task sedang menjalankan critical section, task lainnya tidak dapat menjalankna critical section tersebut ketika dijadwalkan untuk eksekusi dan diarahkan untuk mengeksekusi fungsi yang lain dari task tersebut sehingga mencegah race condition. 

### Referensi
* [1]GeeksforGeeks, ‘Mutex Lock for Linux Thread Synchronization’, GeeksforGeeks. Accessed: Sep. 22, 2026. [Online]. Available: https://www.geeksforgeeks.org/linux-unix/mutex-lock-for-linux-thread-synchronization/
* [2]Digikey, ‘FreeRTOS Mutex Example’, Digikey.com. Accessed: Sep. 22, 2026. [Online]. Available: https://www.digikey.com/en/maker/projects/introduction-to-rtos-solution-to-part-6-freertos-mutex-example/c6e3581aa2204f1380e83a9b4c3807a6


4. Penggunaan mutex dapat menimbulkan masalah baru, yaitu Priority Inversion. Jelaskan apa itu Priority Inversion dengan memberikan skenario yang melibatkan tiga task (prioritas rendah, sedang, dan tinggi). [10 poin]

Sesuai dengan namanya priority inversion adalah suatu skenario di mana task dengan prioritas tinggi di-block untuk dieksekusi karena task dengan prioritas rendah sedang dieksekusi yang mana menyalahi aturan bahwa prioritas tertinggi harus didahulukan untuk dieksekusi, dalam konteks mutex, prioritas tertinggi di-block oleh cpu untuk mengeksekusi critical section karena task dengan prioritas rendah memiliki lock dan sedang mengeksekusi critical section tersebut. 

Terdapat 3 task, sebut saja taskT(tinggi), taskM(medium), taskR(rendah). taskR kebetulan sedang memiliki kunci dari mutex tersebut, kemudian taskM meng-interrupt taskR dengan waktu eksekusi sesuai taskM itu sendiri yang bisa berbeda-beda sesuai durasi yang di-assign. Ketika taskM meng-interrupt taskL, taskT otomatis ter-block dari eksekusi juga. Di sinilah terjadi priority inversion, yang mana seharusnya taskT yang sedang dieksekusi.

### Referensi
* [1]S. Hymel, ‘Introduction to RTOS - Solution to Part 11 (Priority Inversion)’, www.digikey.com. Accessed: Sep. 22, 2026. [Online]. Available: https://www.digikey.com/en/maker/projects/introduction-to-rtos-solution-to-part-11-priority-inversion/abf4b8f7cd4a4c70bece35678d178321
* [2]GeeksforGeeks, ‘Priority Inversion in Operating Systems’, GeeksforGeeks. Accessed: Sep. 22, 2026. [Online]. Available: https://www.geeksforgeeks.org/operating-systems/priority-inversion/


5. Bandingkan dan jelaskan perbedaan dari Mutex dan Binary Semaphore! [10 poin]

Mutex menggunakan lock untuk memberikan akses atau tidak pada critical section, sedangkan binary semaphore menggunakan signal 1/0 untuk memberitahu apakah critical section bisa diakses atau tidak. Yang pada intinya binary section menggunakan sinyal untuk koordinasi antar thread, sedangkan mutex memberikan mutual exclusion agar thread dengan aman dapat mengakses critical section.

### Referensi
* [1]GeeksforGeeks, ‘Difference Between Binary Semaphore and Mutex’, GeeksforGeeks. Accessed: Sep. 22, 2026. [Online]. Available: https://www.geeksforgeeks.org/operating-systems/difference-between-binary-semaphore-and-mutex/
* [2]R. Barnes, ‘Mutex Vs Semaphore’, Tutorialspoint.com. Accessed: Sep. 22, 2026. [Online]. Available: https://www.tutorialspoint.com/article/mutex-vs-semaphore


6. Dalam menerapkan critical section, terdapat dua metode paling dasar dalam FreeRTOS yang dapat digunakan, yaitu macro (`taskENTER_CRITICAL()` dan `taskEXIT_CRITICAL()`) dan Mutex. Jelaskan pro dan kontra dari masing masing metode [10 poin].

taskENTER_CRITICAL() dan taskEXIT_CRITICAL() pro-nya adalah eksekusi waktu yang cepat karena hanya memakan beberapa cycle, sedangkan kontranya adalah dapat menaikan latency interrupt karena interrupt bisa diblock.

Mutex pro-nya adalah hanya mem-block task yang memiliki critical section yang sama, selain itu seperti interrupt atau task dengan prioritas lebih tinggi dapat dieksekusi tanpa terganggu. Kontranya adalah memiliki banyak overhead sehingga waktu eksekusi lebih lama.

### Referensi
* [1]FreeRTOS, ‘taskENTER_CRITICAL(), taskEXIT_CRITICAL() - FreeRTOSTM’, Freertos.org. Accessed: Sep. 22, 2026. [Online]. Available: https://freertos.org/Documentation/02-Kernel/04-API-references/04-RTOS-kernel-control/01-taskENTER_CRITICAL_taskEXIT_CRITICAL
* [2]FreeRTOS, ‘xSemaphoreCreateMutex - FreeRTOSTM’, Freertos.org. Accessed: Sep. 22, 2026. [Online]. Available: https://www.freertos.org/Documentation/02-Kernel/04-API-references/10-Semaphore-and-Mutexes/06-xSemaphoreCreateMutex

### B. Praktik (40 poin) [Bagian B tidak memperlukan referensi]

Buatlah sebuah program yang mensimulasikan adanya Race Condition dan cara mengatasinya menggunakan Mutex. Program ini akan melibatkan dua buah task yang memodifikasi sebuah global variable secara bersamaan. Program harus terdiri dari :

- Sebuah global variable `int counter`.
- Task 1:
  - Membaca nilai `int counter`
  - Melakukan delay 100 Tick.
  - Increment nilai dari pembacaan `int counter` sebelumnya dan assign nilai tersebut ke `int counter`.
  - Print nilai `int counter` dengan format `Task 1: counter = [nilai counter]`
- Task 2:
  - Membaca nilai `int counter`
  - Melakukan delay 100 Tick.
  - Decrement nilai dari pembacaan `int counter` sebelumnya dan assign nilai tersebut ke `int counter`.
  - Print nilai `int counter` dengan format `Task 2: counter = [nilai counter]`
- Priority Task 1 dan Task 2 dibuat sama.
- Task 1 dijalankan pada core 0, sedangkan Task 2 dijalankan pada core 1

1. Buatlah Kode untuk program tersebut! [20 poin]

```cpp
#include <Arduino.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>

int volatile counter = 0;

void taskA(void* parameters) {
    TickType_t xTick = xTaskGetTickCount();
    TickType_t xPeriod = pdMS_TO_TICKS(100);
    while (1) {
        int count = counter + 1;
        vTaskDelayUntil(&xTick, xPeriod);
        counter = count;
        printf("Task 1: counter = %d\n", counter);
    }
}

void taskB(void* parameters) {
    TickType_t xTick = xTaskGetTickCount();
    TickType_t xPeriod = pdMS_TO_TICKS(100);
    while (1) {
        int count = counter - 1;
        vTaskDelayUntil(&xTick, xPeriod);
        counter = count;
        printf("Task 2: counter = %d\n", counter);
    }
}

void setup() {
    Serial.begin(115200);
    delay(1000);

    xTaskCreatePinnedToCore(taskA, "Task A", 2048, NULL, 1, NULL, 0);
    xTaskCreatePinnedToCore(taskB, "Task B", 2048, NULL, 1, NULL, 1);
    vTaskDelete(NULL);
}

void loop() {}
```

2. Tunjukan race condition yang terjadi dan jelaskan mengapa hal tersebut terjadi (Sertakan screenshot) [5 poin]

![image](https://hackmd.io/_uploads/r1Sr_Jycze.png)

Terlihat dari hasilnya bahwa task A untuk increment dan task B untuk decrement seakan-akan seperti melakukan operasi terhadap variable mereka sendiri, bukan global, seperti pada task A +1, +1, +1... dan task B -1, -1, -1.... Yang sebenarnya terjadi, jika dimulai dari line pertama adalah count = counter + 1, delay, counter = count, dan langsung loop back ke count = counter + 1, sehingga count pada task A menyimpan nilai counter + 1, kemudian delay tanpa update counter = count secara langsung. Di saat yang sama task B melakukan hal yang sama dan men-overwrite counter dengan variable local count-nya. Karena kedua task menggunakan local variable count yang mana menyimpan state mereka sendiri dan meng-overwrite global variable, mereka seakan-akan beroperasi dengan variable global yang berbeda padahal yang sebenarnya terjadi adalah counter = count dilakukan setelah delay. Agar lebih jelas berikut visualisasinya:

![image](https://hackmd.io/_uploads/BkWIdJk9Me.png)

3. Implementasikan solusi untuk menyelesaikan masalah diatas dan berikan kode yang baru! [10 poin]

```cpp
#include <Arduino.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>

SemaphoreHandle_t xMutex = NULL;
int volatile counter = 0;

void taskA(void* parameters) {
    TickType_t xTick = xTaskGetTickCount();
    TickType_t xPeriod = pdMS_TO_TICKS(100);

    while (1) {
        if (xSemaphoreTake(xMutex, portMAX_DELAY) ==  pdTRUE) {
            int count = counter + 1;
            vTaskDelayUntil(&xTick, xPeriod);
            printf("Task 1 woke up, counter currently holds: %d. Overwrites it with: %d\n", counter, count);
            counter = count;
            printf("Task 1: counter = %d\n", counter);

            xSemaphoreGive(xMutex);
        }
        
        vTaskDelayUntil(&xTick, xPeriod);
    }
}

void taskB(void* parameters) {
    TickType_t xTick = xTaskGetTickCount();
    TickType_t xPeriod = pdMS_TO_TICKS(100);

    while (1) {
        if (xSemaphoreTake(xMutex, portMAX_DELAY) == pdTRUE) {
            int count = counter - 1;
            vTaskDelayUntil(&xTick, xPeriod);
            printf("Task 2 woke up, counter currently holds: %d. Overwrites it with: %d\n", counter, count);
            counter = count;
            printf("Task 2: counter = %d\n", counter);

            xSemaphoreGive(xMutex);
        }

        vTaskDelayUntil(&xTick, xPeriod);
    }
}

void setup() {
    Serial.begin(115200);
    delay(1000);

    xMutex = xSemaphoreCreateMutex();

    if (xMutex != NULL) {
        xTaskCreatePinnedToCore(taskA, "Task A", 2048, NULL, 1, NULL, 0);
        xTaskCreatePinnedToCore(taskB, "Task B", 2048, NULL, 1, NULL, 1);
        vTaskDelete(NULL);
    } else {
        printf("Failed to create mutex\n");
    }

    vTaskDelete(NULL);
}

void loop() {}
```

![image](https://hackmd.io/_uploads/H1j8dy19Ml.png)


4. Jelaskan solusi yang anda terapkan untuk menyelesaikan masalah diatas [5 poin]

Saya menerapkan mutex pada program tersebut sehingga taskB harus menunggu taskA selesai mengeksekusi critical section-nya baru taskB diperbolehkan mengeksekusi critical section-nya. Sehingga value pada counter tidak lagi mengalami racing condition yang menyebabkan value counter saling ditumpang tindih sama masing-masing task. Dengan mutex, taskA dan taskB sama-sama mengisi counter tetapi bergantian.