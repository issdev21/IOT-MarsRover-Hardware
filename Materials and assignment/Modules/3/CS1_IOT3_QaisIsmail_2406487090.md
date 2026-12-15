---
title: CS1 Modul 3 - Memory Management & Queue

---

# CS1 Modul 3 - Memory Management & Queue

Pembuat Soal: BH

```
Nama  : Qais Ismail
NPM   : 24064870

Kelompok [Nomor Kelompok]:
1. Michael Christian - 2406348944
2. Qais Ismail - 2406487090
3. Joshua Ricardo Riangkamang - 24063463946
```

> **Catatan:** Source code dalam satu kelompok diperbolehkan sama, namun analisis wajib dikerjakan secara individu.

## Pengiriman Data Sensor DHT11 via Queue

Pada Case Study 1 ini, kalian diminta membuat sistem monitoring suhu dan kelembapan ruangan menggunakan sensor DHT11 dan ESP32. Komunikasi data antar-task wajib menggunakan FreeRTOS Queue. Terakhir, data bisa dikontrol untuk STOP atau GO melalui Serial Monitor.

### Peralatan yang Dibutuhkan

1. **ESP32**
2. **DHT11**
3. **Kabel Jumper (3 pcs)**

## Ketentuan Pengerjaan (60 Poin)

1. **Struktur Data:**
   Buat sebuah struct data untuk menyimpan informasi pembacaan sensor dengan atribut **float suhu**, **float kelembapan**, dan **uint32_t tick** (mencatat waktu tick saat data diambil).

2. **Inisialisasi Queue:**
   Buat queue menggunakan fungsi **xQueueCreate()** yang memiliki kapasitas tepat **10 item struct**. Pastikan kalian menambahkan pengecekan kondisi untuk memastikan Queue berhasil dialokasikan sebelum task dijalankan.

3. **TaskA (Producer - Pembacaan Sensor):**
   - Membaca suhu dan kelembapan dari DHT11 menggunakan fungsi **dht.readTemperature()** dan **dht.readHumidity()** secara periodik setiap **1000 ms**.
   - Memasukkan hasil bacaan ke dalam instance struct.
   - Mengirimkan data struct tersebut ke dalam Queue menggunakan fungsi **xQueueSend()**.

4. **TaskB (Consumer - Serial Display & Flow Control):**
   - Menunggu dan mengambil data dari Queue menggunakan fungsi **xQueueReceive()**, lalu mencetak nilai suhu, kelembapan, dan waktu tick ke Serial Monitor.
   - Membaca perintah teks dari Serial Monitor secara interaktif:
     - Jika pengguna mengirimkan perintah **STOP**, maka TaskB berhenti mengambil dan menampilkan data dari Queue ke Serial Monitor.
     - Jika pengguna mengirimkan perintah **GO**, maka TaskB kembali melanjutkan proses pengambilan dan pencetakan data dari Queue.
   - **Penting:** Saat TaskB berada dalam kondisi **STOP**, TaskA harus tetap berjalan dan terus mengirimkan data ke dalam Queue. Hal ini ditujukan untuk mengamati bagaimana queue menampung data yang masuk (**buffering**).

### Acceptance Criteria

1. Program berjalan pada ESP32 menggunakan framework FreeRTOS dengan 2 task (**TaskA** dan **TaskB**) serta 1 FreeRTOS Queue berkapasitas 10 item.
2. Pembacaan suhu dan kelembapan dari DHT11 berhasil dikemas dalam struct dan dikirimkan via Queue.
3. Perintah kontrol **STOP** dan **GO** pada Serial Monitor berfungsi dengan baik dan responsif.
4. TaskA tetap aktif mengirim data ke queue meskipun TaskB sedang dalam kondisi **STOP**.
5. Menampilkan informasi waktu tick, suhu, dan kelembapan secara rapi pada Serial Monitor.

Contoh format output pada Serial Monitor:

```text
[Init] Sistem monitoring DHT11 aktif.
[Init] Queue berhasil dibuat (Kapasitas: 10 item).

[1000] TaskA mengirim data -> Suhu: 28.50 °C | Kelembapan: 65.00 %
[1000] TaskB menerima data -> Suhu: 28.50 °C | Kelembapan: 65.00 %

[2000] TaskA mengirim data -> Suhu: 28.60 °C | Kelembapan: 64.80 %
[2000] TaskB menerima data -> Suhu: 28.60 °C | Kelembapan: 64.80 %

[TaskB] Perintah diterima: STOP
[2500] TaskB: Pembacaan queue dihentikan sementara.

[3000] TaskA mengirim data -> Suhu: 28.50 °C | Kelembapan: 65.20 %
[4000] TaskA mengirim data -> Suhu: 28.40 °C | Kelembapan: 65.50 %

[TaskB] Perintah diterima: GO
[4500] TaskB: Melanjutkan pembacaan dari Queue...
[4500] TaskB menerima data -> Suhu: 28.50 °C | Kelembapan: 65.20 %
[4500] TaskB menerima data -> Suhu: 28.40 °C | Kelembapan: 65.50 %
```

## Jawaban

### Kode Program

> Isi jawaban kode pada template di bawah ini. Pastikan sudah sesuai dengan ketentuan yang telah ditetapkan.

```cpp
#include <Arduino.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <DHT.h>

#define DHT11_PIN 4
#define DHT_TYPE DHT11
DHT dht(DHT11_PIN, DHT_TYPE);

typedef struct {
    float suhu;
    float kelembapan;
    uint32_t tick;
} Dht11Data;

QueueHandle_t dataQueue;

void taskReadTempFunc(void *parameters) {
    TickType_t xTick = xTaskGetTickCount();
    const TickType_t xPeriod = pdMS_TO_TICKS(1000);

    float temperature, humidity;
    while(1) {
        Dht11Data *dataPtr = new Dht11Data();
        dataPtr->suhu = dht.readTemperature();
        dataPtr->kelembapan = dht.readHumidity();
        dataPtr->tick = xTick;
        
        BaseType_t status = xQueueSend(dataQueue, &dataPtr, portMAX_DELAY);

        if (status != pdPASS) {
            delete dataPtr;
        }

        vTaskDelayUntil(&xTick, xPeriod);
    }
}

void taskDataReceiverFunc(void *parameters) {
    TickType_t xTick = xTaskGetTickCount();
    const TickType_t xPeriod = pdMS_TO_TICKS(1000);
    Dht11Data *receivedPtr = NULL;
    bool isRecieve = true; //kirim dulu

    while (1) {

        if (Serial.available() > 0) {
            String input = Serial.readStringUntil('\n');
            input.trim();
            if (input.length() > 0) {
                Serial.println(input);
                if (String(input) == "STOP" ) {
                    // stop
                    isRecieve = false;
                } else if (String(input) == "GO") {
                    // go
                    isRecieve = true;
                }
            }
        }
        
        if (xQueueReceive(dataQueue, &receivedPtr, portMAX_DELAY) == pdPASS && isRecieve) {  
            Serial.printf("[%u] TaskA mengirim data -> Suhu: %f °C | Kelembapan: %f %\n[%u] TaskB menerima data -> Suhu: %f °C | Kelembapan: %f %\n", (uint32_t)receivedPtr->tick, receivedPtr->suhu, receivedPtr->kelembapan, (uint32_t)receivedPtr->tick, receivedPtr->suhu, receivedPtr->kelembapan);

            receivedPtr = NULL;
        }
        delete receivedPtr;
        vTaskDelayUntil(&xTick, xPeriod);
    }
}

void setup() {
    Serial.begin(115200);
    delay(1000);

    Serial.printf("[Init] Sistem monitoring DHT11 aktif.\n[Init] Queue berhasil dibuat (Kapasitas: 10 item).");

    dht.begin();
    dataQueue = xQueueCreate(10, sizeof(Dht11Data *));


    if (dataQueue != NULL) {
        xTaskCreatePinnedToCore(taskReadTempFunc, "read", 2048, NULL, 2, NULL, 1);
        xTaskCreatePinnedToCore(taskDataReceiverFunc, "write", 2048, NULL, 1, NULL, 1);
    }
}

void loop() {
    vTaskDelete(NULL);
}
```

### Foto Rangkaian dan Screenshot Output

Foto Rangkaian:  
![rangkaian](https://hackmd.io/_uploads/S1IC345Yfe.jpg)


Screenshot Terminal Output:  
![output](https://hackmd.io/_uploads/S12C2Vctzl.png)


## Pertanyaan Analisis (40 Poin)

1. Jelaskan alur kerja dari kode program yang kalian buat, mulai dari inisialisasi sistem pada setup(), proses pembacaan sensor di TaskA, mekanisme pengiriman dan penyimpanan data pada Queue, hingga proses penerimaan serta pengolahan perintah di TaskB! (20 Poin)

setup inisialisasi queue dan task. TaskA membaca sensor dht11 dan datanya dimasukan ke dalam struct yang dimasukan ke dalam queue dengan pass by reference. TaskB menerima data dari queue dan printing data pada serial monitor.

2. Lakukan pengujian dengan mengirim perintah **STOP** pada Serial Monitor, biarkan sistem berjalan selama 5 sampai 10 detik, kemudian kirim perintah **GO**. Apakah ada data pembacaan sensor yang hilang selama jeda tersebut? Jelaskan fenomena yang terjadi dan sertakan bukti screenshot terminal kalian! (10 Poin)

Ya.

![output](https://hackmd.io/_uploads/S12C2Vctzl.png)

3. Berdasarkan hasil pengujian fitur **STOP** dan **GO** di atas, jelaskan manfaat utama dari penggunaan FreeRTOS Queue dalam menjaga keandalan data pada sistem multitasking! (10 Poin)

Agar data yang telah diterima oleh sensor tidak hilang karena prebedaan waktu eksekusi antar task. Dengan cara menyimpan data di queue terlebih dahulu untuk kemudian diproses nantinya.
