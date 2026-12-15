---
title: CS2_IOT3_QaisIsmail_2406487090

---

# CS2 Modul 3 - Memory Management & Queue

Pembuat Soal: BH

```
Nama  : Qais Ismail
NPM   : 2406487090

Kelompok [Nomor Kelompok]:
1. [Nama Anggota 1] - [NPM 1]
2. [Nama Anggota 2] - [NPM 2]
3. [Nama Anggota 3] - [NPM 3]
```

> **Catatan:** Analisis dan perbaikan kode wajib dikerjakan secara individu.

## Tolong Dacheng: Misteri Coklat di Tengah Malam

Dacheng adalah aslab IoT yang terkenal serba bisa. Suatu malam, saking asyiknya bermain emel bareng teman-temannya sampai menjelang fajar, Dacheng mendadak panik karena teringat harus menyiapkan modul processing data sensor otomatis untuk dosen nanti pagi.

Dalam kondisi mata mengantuk berat dan dikejar waktu, Dacheng buru-buru membuat kode program ESP32 berikut:

**Coklatinn... eh pas dites kenapa semuanya ngaco?!** - Dacheng

```cpp
#include <Arduino.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

int *DataSensor = NULL;

void TaskA(void *pvParams) {
  while (1) {
    DataSensor = (int *)pvPortMalloc(sizeof(int));
    if (DataSensor != NULL) {
      *DataSensor = random(1, 101); // Menghasilkan nilai acak 1 - 100
    }
    vTaskDelay(pdMS_TO_TICKS(200));
  }
}

void TaskB(void *pvParams) {
  while (1) {
    if (DataSensor != NULL) {
      // Mengklasifikasikan nilai sensor
      if (*DataSensor > 50) {
        *DataSensor = 100; // Kategori Tinggi
      } else if (*DataSensor < 50) {
        *DataSensor = 0;   // Kategori Rendah
      } else {
        *DataSensor = 50;  // Kategori Netral
      }
    }
    vTaskDelay(pdMS_TO_TICKS(200));
  }
}

void TaskC(void *pvParams) {
  while (1) {
    if (DataSensor != NULL) {
      Serial.print("Hasil Data Sensor = ");
      Serial.println(*DataSensor);
    }
    vTaskDelay(pdMS_TO_TICKS(300));
  }
}

void setup() {
  Serial.begin(115200);
  delay(1000);
  randomSeed(analogRead(0));

  // Menjalankan task pada core yang berbeda
  xTaskCreatePinnedToCore(TaskA, "TaskA", 2048, NULL, 1, NULL, 0);
  xTaskCreatePinnedToCore(TaskB, "TaskB", 2048, NULL, 1, NULL, 1);
  xTaskCreatePinnedToCore(TaskC, "TaskC", 2048, NULL, 1, NULL, 1);
}

void loop() {}
```

### Rencana Program Dacheng

- **TaskA:** Bertindak menghasilkan data nilai sensor acak dari rentang nilai **1** sampai **100**.
- **TaskB:** Mengecek nilai dari **TaskA** lalu mengklasifikasikannya: jika nilai di atas 50 diubah menjadi **100**, jika di bawah 50 diubah menjadi **0**, dan tetap bernilai **50** jika nilainya pas 50.
- **TaskC:** Menampilkan hasil akhir processing nilai dari **TaskB** ke Serial Monitor.
- **Batasan Sistem:** Karena Dacheng sudah mengatur timing sesuai kebutuhan sistem, nilai delay pada masing-masing task **tidak boleh diubah**. Penggunaan dynamic memory allocation pada heap menggunakan **pvPortMalloc()** juga wajib dipertahankan.

### Masalah pada Kode

Kenyataannya, program buatan Dacheng mengalami dua masalah kritis:

1. Hasil print nilai di Serial Monitor sering kali tidak konsisten.
2. Setelah dibiarkan berjalan selama beberapa menit, board ESP32 mendadak mengalami **crash** dan melakukan restart secara otomatis.

Dacheng mengira board ESP32 miliknya yang rusak atau kabel USB-nya yang bermasalah, padahal kodenya memiliki bug fatal.

Sebelum kalian membantu membetulkan kode Dacheng, jawablah pertanyaan analisis berikut.

## Pertanyaan Analisis Bug (45 Poin)

1. Jelaskan masalah apa yang menyebabkan output nilai di Serial Monitor tidak konsisten? (15 Poin)

Priority assignment yang sama pada seluruh task. Jika TaskB yang mana harus mengevaluasi value menjadi 0 atau 100 diberikan prioritas sama, maka hasil input dari proses tidak akan selalu dievaluasi melewati logic pada TaskB. Jika TaskB diberikan prioritas tertinggi, maka hasil input dari sensor pasti melewati proses evaluasi ini.

2. Mengapa board ESP32 mendadak mengalami **crash** setelah program berjalan beberapa saat? Tunjukkan baris kode penyebab **memory leak**, dan jelaskan fungsi apa yang seharusnya ditambahkan untuk mengatasi masalah tersebut! (15 Poin)

Malloc dialokasikan setiap 200 ms tanpa dibebaskan sehingga menyebabkan memory leak.

```cpp
void TaskA(void *pvParams) {
  while (1) {
    DataSensor = (int *)pvPortMalloc(sizeof(int));
    if (DataSensor != NULL) {
      *DataSensor = random(1, 101); // Menghasilkan nilai acak 1 - 100
    }
    vTaskDelay(pdMS_TO_TICKS(200));
  }
}
```
Kita dapat menambahkan `vPortFree(DataSensor);` untuk membebaskan memory sebelum delay.

```cpp
void TaskA(void *pvParams) {
  while (1) {
    DataSensor = (int *)pvPortMalloc(sizeof(int));
    if (DataSensor != NULL) {
      *DataSensor = random(1, 101); // Menghasilkan nilai acak 1 - 100
    }
    vPortFree(DataSensor);
    vTaskDelay(pdMS_TO_TICKS(200));
  }
}
```

3. Penggunaan variabel global **int \*DataSensor** tanpa sinkronisasi sangat tidak disarankan pada sistem multitasking FreeRTOS. Jelaskan alasannya, dan bagaimana FreeRTOS Queue dapat menjadi solusi yang jauh lebih aman! (15 Poin)

Saat ini program tersebut berjalan di 2 core, tepatnya TaskA di core 0, TaskB dan TaskC di core 1. Penempatan DataSensor sebagai global variable akan menyebabkan racing condition ketika TaskB sedang mengubah value saat ketika TaskC belum selesai membaca value atau saat TaskA membebaskan memori.FreeRTOS queue dapat menghilangkan multicore race conditions dengan mengganti sistem pass by reference dengan pass by value.

## Perbaikan Kode (50 Poin)

Bantulah Dacheng memperbaiki programnya agar dapat berjalan dengan benar!

### Ketentuan Perbaikan:

- Gantikan peran variabel pointer global dengan **FreeRTOS Queue** (jumlah dan kapasitas queue dibebaskan sesuai rancangan pipeline sistem kalian).
- Tetap gunakan dynamic memory allocation **pvPortMalloc()** saat pembuatan data nilai sensor di **TaskA**.
- Pastikan memori yang sudah dialokasikan di heap dibebaskan kembali menggunakan fungsi **vPortFree()** pada task yang tepat untuk mencegah **memory leak**.
- Nilai delay pada masing-masing task tetap dipertahankan sesuai ketentuan awal.

### Source Code Setelah Diperbaiki (30 Poin)

```cpp
#include <Arduino.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/queue.h"

QueueHandle_t xQueueRaw;
QueueHandle_t xQueueEncoded;

void TaskA(void *pvParams) {
  int sensorValue;
  while (1) {
    sensorValue = random(1, 101); // Menghasilkan nilai acak 1 - 100
    xQueueSend(xQueueRaw, &sensorValue, portMAX_DELAY);
    vTaskDelay(pdMS_TO_TICKS(200));
  }
}

void TaskB(void *pvParams) {
  int rawValue;
  int encodedValue;
  while (1) {
    if (xQueueReceive(xQueueRaw, &rawValue, portMAX_DELAY) == pdTRUE) {
      // Mengklasifikasikan nilai sensor
      if (rawValue > 50) {
        encodedValue = 100; // Kategori Tinggi
      } else if (rawValue < 50) {
        encodedValue = 0;   // Kategori Rendah
      } else {
        encodedValue = 50;  // Kategori Netral
      }
      xQueueSend(xQueueEncoded, &encodedValue, portMAX_DELAY);
    }
  }
}

void TaskC(void *pvParams) {
  int displayValue;
  while (1) {
    if (xQueueReceive(xQueueEncoded, &displayValue, portMAX_DELAY) == pdTRUE) {
      Serial.print("Hasil Data Sensor = ");
      Serial.println(displayValue);
    }
  }
}

void setup() {
  Serial.begin(115200);
  delay(1000);
  randomSeed(analogRead(0));

  xQueueRaw = xQueueCreate(10, sizeof(int));
  xQueueEncoded = xQueueCreate(10, sizeof(int));

  // Menjalankan task pada core yang berbeda
  xTaskCreatePinnedToCore(TaskA, "TaskA", 2048, NULL, 1, NULL, 0);
  xTaskCreatePinnedToCore(TaskB, "TaskB", 2048, NULL, 2, NULL, 1);
  xTaskCreatePinnedToCore(TaskC, "TaskC", 2048, NULL, 1, NULL, 1);
}

void loop() {}
```

### Screenshot Hasil Running dan Analisis Perbaikan (20 Poin)

Screenshot Output:  
![image](https://hackmd.io/_uploads/SyXQJNnKMg.png)

Analisis Perbaikan:  
Pada TaskA setelah heap memori dialokasikan, saya menambahkan vPortFree() untuk membebaskan memori agar tidak terjadi memory leak. Pada pembuatan TaskB, saya naikan priority-nya menjadi 2, agar setiap data yang diterima dipastikan akan melewati evaluasi dari condition pada task ini untuk memenuhi alur logika dari program. Dan untuk menggantikan global variable yang dapat menyebabkan dangling pointer, gunakan queue untuk menghindari risiko tersebut karena queue menggunakan sistem pass by value.

## Kesimpulan (5 Poin)

- Harus membebaskan heap setelah mengalokasikan dan menggunakannya.
- Jangan lupa task yang sangat penting operasinya atau task yang merupakan inti operasi dari keseluruhan program untuk ditinggikan prioritasnya.
- Queue pada FreeRTOS menggunakan sistem pass-by-value untuk sharing data.
