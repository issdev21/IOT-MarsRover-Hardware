---
title: Tugas Pendahuluan Modul 3 - Memory Management & Queue

---

# Tugas Pendahuluan Modul 3 - Memory Management & Queue

Pembuat Soal: BH

```
Nama  : Qais Ismail
NPM   : 2406487090
```

> **Catatan:** Soal Programming tidak perlu mencantumkan referensi. Untuk setiap soal Teori, gunakan minimal 2 referensi.

## Teori

### 1. Static Memory, Stack, dan Heap (20 Poin)

Misalkan kalian sedang merancang sistem IoT berbasis ESP32 yang punya tiga kebutuhan penyimpanan data:

1. **Konfigurasi Perangkat:** Device ID dan tabel kalibrasi sensor yang nilainya tetap konstan sepanjang alat menyala.
2. **Filter Sensor:** Buffer array data berukuran besar untuk komputasi filter sinyal yang dipanggil secara periodik.
3. **Komunikasi Cloud:** Paket data JSON dari server MQTT dengan ukuran payload yang berubah-ubah dan tidak pasti.

Dari skenario di atas, coba jawab pertanyaan berikut:  
a. Tentukan tipe alokasi memori yang paling tepat (**Static Memory**, **Stack**, atau **Heap**) untuk masing-masing kebutuhan data tersebut, dan jelaskan alasannya!  
b. Apa yang bakal terjadi kalau buffer filter sensor dialokasikan begitu saja di variabel lokal stack tanpa memperbesar nilai **usStackDepth** saat pembuatan task? Gimana cara FreeRTOS mendeteksi kondisi ini?

a1. Static memory karena device id dan tabel kalibrasi ukurannya telah diketahui dan nilainya tetap dan tidak akan berubah selama program berjalan.
a2. Static memory karena buffer ukurannya sudah pasti dan tidak akan berubah sepanjang program berjalan, sehingga mengurangi penggunaan local stack dari task dan juga menghindari fragmentasi yang dapat terjadi pada heap jika sering digunakan secara periodik.
a3. Heap karena heap memang dirancang agar dapat dialokasikan secara dinamis sehingga cocok untuk menyimpan data yang ukurannya baru diketahui saat runtime.

b. Akan mengalami stack overflow. Cara FreeRTOS mendeteksinya adalah dengan mengisi seluruh stack dengan data yang memiliki pola yang dikenali, kemudian jika terdapat perubahan pada data yang berada pada ujung stack, artinya data yang disimpan sudah melewati batas stack.

### Referensi

- [1]Digikey, ‘FreeRTOS Memory Management’, Digikey.com. Accessed: Sep. 16, 2026. [Online]. Available: https://www.digikey.com/en/maker/projects/introduction-to-rtos-solution-to-part-4-memory-management/6d4dfcaa1ff84f57a2098da8e6401d9c
- [2]freertos, ‘FreeRTOS Heap Memory Management - FreeRTOSTM’, Freertos.org. Accessed: Sep. 16, 2026. [Online]. Available: https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/09-Memory-management/01-Memory-management

### 2. Manajemen Heap FreeRTOS (10 Poin)

Perhatikan tiga skenario sistem embedded berikut:

- **Sistem A:** Perangkat medis yang membuat semua task dan queue saat **booting**, lalu tidak pernah menambah atau menghapus alokasi memori lagi selama berjalan.
- **Sistem B:** Gateway IoT yang sering buka-tutup koneksi socket secara dinamis, sehingga rutin melakukan alokasi dan dealokasi buffer memori dengan ukuran bervariasi.
- **Sistem C:** Perangkat pengolah citra yang memorinya terbagi di dua wilayah fisik terpisah, yaitu internal SRAM 512 KB dan eksternal PSRAM 4 MB.

Dari karakteristik ketiga sistem tersebut, coba analisis pemilihan skema **heap_1** sampai **heap_5**:  
a. Tentukan skema heap FreeRTOS mana yang paling pas untuk masing-masing **Sistem A**, **Sistem B**, dan **Sistem C**, lalu jelaskan pertimbangan teknisnya!  
b. Apa bahayanya kalau **Sistem B** dipaksa memakai **heap_2**? Mengapa fitur **coalescence** pada **heap_4** jauh lebih aman untuk mencegah sistem kehabisan memori?

aA. heap_1, karena heap_1 secara explicit dijelaskan bahwa dia dapat dialokasikan memorinya tanpa membebaskannya dan alat medis tidak boleh dihapus datanya.
aB. heap_4, karena heap_4 melakukan malloc() dan free() dan juga melakukan yang namanya coalescene terhadap free memory yang adjacent dan diisikan dengan buffer yang ukurannya berbeda-beda. 
aC. heap_5, karena heap_5 memiliki fitur untuk menggabungkan memory yang terfragmentasi menjadi satu.

b. Bisa gagal memberikan memory untuk buffer karena ukuran buffer yang bervariasi membutuhkan continous memory space yang bervariasi juga, oleh karena itu memory continous yang sering dibuat dengan fitur coalescenes dapat menghindari gagalnya penyimpanan buffer, sehingga lebih aman.

### Referensi

- [1]Digilab, ‘Log in to the Site | My Page’, Ui.ac.id. Accessed: Sep. 16, 2026. [Online]. Available: https://emas3.ui.ac.id/mod/resource/view.php?id=3135303
- [2]freertos, ‘FreeRTOS Heap Memory Management - FreeRTOSTM’, Freertos.org. Accessed: Sep. 16, 2026. [Online]. Available: https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/09-Memory-management/01-Memory-management

### 3. Queue dan Sinkronisasi Data (20 Poin)

Sebuah perangkat pemantau cuaca IoT memiliki dua task yang berjalan bersamaan:

- **SensorTask (Producer):** Membaca data anemometer setiap 50 ms. Saat ada hembusan angin kencang, data bisa masuk secara beruntun dan cepat (**burst**).
- **StorageTask (Consumer):** Menulis data ke SD Card dan mengirimkannya ke cloud, dengan waktu proses sekitar 300 ms.

Awalnya, developer cuma memakai variabel global biasa **struct WeatherData g_data;** dan penanda flag **bool is_ready;** tanpa memakai Queue sama sekali.

Coba analisis desain sistem tersebut:  
a. Masalah apa saja yang berpotensi muncul kalau cuma mengandalkan variabel global biasa?  
b. Gimana cara FreeRTOS Queue menyelesaikan masalah-masalah di atas?

a. Data loss karena sensor membaca setiap 50 ms sedangkan StorageTask hanya dapat memproses data selama 300 ms terlebih lagi jika sedang dalam keadaan data burst. Kemudian karena menggunakan variable global yang diakses secara bersamaan, lagi-lagi karena perbedaan timing eksekusi, ada kemungkinan mengalami race condition karena data belum diproses tetapi sudah di-update terlebih dahulu oleh sensor.
b. Dengan queue data yang dihasilkan oleh sensor tadi dapat dikumpulkan terlebih dahulu di dalam buffer dan dieksekusi satu-satu oleh StorageTask tanpa harus kehilangan data terlebih ketika mengalami burst data. 

### Referensi

- [1]FreeRTOS, ‘FreeRTOS Queues - FreeRTOSTM’, Freertos.org. Accessed: Sep. 16, 2026. [Online]. Available: https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/02-Queues-mutexes-and-semaphores/01-Queues
- [2]ShawnHymel, ‘Introduction to RTOS - Solution to Part 5 (FreeRTOS Queue Example)’, DigiKey. Accessed: Sep. 16, 2026. [Online]. Available: https://www.digikey.com/en/maker/projects/introduction-to-rtos-solution-to-part-5-freertos-queue-example/72d2b361f7b94e0691d947c7c29a03c9

### 4. Pola Antrean MPSC dan Interrupt (10 Poin)

Sebuah sistem pengunci pintu pintar memiliki beberapa sumber event yang mengirim data ke satu **CentralControllerTask** (Consumer):

- **KeypadTask:** Mengirimkan PIN saat tombol ditekan pengguna (Prioritas Rendah).
- **RFIDTask:** Mengirimkan ID kartu saat kartu di-**tap** ke reader (Prioritas Menengah).
- **DoorSensor_ISR:** Mendeteksi pintu dibuka paksa lewat interrupt GPIO secara instan (Hardware ISR).

Berdasarkan skenario di atas, coba analisis penggunaan Queue berikut:  
a. Gimana cara satu Queue FreeRTOS menangani pola **Multiple Producers to Single Consumer** (MPSC) pada sistem ini, dan apa keuntungannya dibanding kalau task pengontrol harus **polling** ke tiap sumber satu per satu?  
b. Kenapa pengiriman data dari **DoorSensor_ISR** wajib memakai fungsi **xQueueSendFromISR()** dan tidak boleh memakai **xQueueSend()** biasa? Apa akibat fatalnya kalau aturan ini dilanggar?

a. Queue akan menampung data yang dihasilkan dari keypad dan rfid untuk selanjutnya diproses satu persatu berdasarkan antrian oleh "consumer". Keuntungannya adalah dapat terhindar dari konflik data yang oleh beberapa producer ke satu consumer dan menghemat penggunaan cpu cycle karena tidak menggunakan polling yang harus selalu looping walaupun tidak ada perubahan yang terjadi.
b. DoorSensor_ISR merupakan interupt dari hardware dan memiliki prioritas di atas segalanya. Jika dipaksakan dengan xQueueSend() saat queue sedang penuh misalnya, fungsi tersebut akan menginstruksikan OS untuk mem-blokir task saat ini. Karena OS masih membaca task yang diinterupsi sebagai proses aktif, OS akan menidurkan task yang salah dan melakukan context switch. Akibatnya OS salah menyimpan memory address interupt ke dalam TCB(Task Control Block). Pointer akan menunjuk ke memory ini dan menyebabkan corrupt membuat seluruh sistem crash.

### Referensi

- [1]FreeRTOS, ‘xQueueSend - FreeRTOSTM’, Freertos.org. Accessed: Sep. 16, 2026. [Online]. Available: https://www.freertos.org/Documentation/02-Kernel/04-API-references/06-Queues/03-xQueueSend
- [2]FreeRTOS, ‘xQueueSendFromISR - FreeRTOSTM’, Freertos.org. Accessed: Sep. 16, 2026. [Online]. Available: https://www.freertos.org/Documentation/02-Kernel/04-API-references/06-Queues/04-xQueueSendFromISR
- [3]Digilab, ‘Log in to the Site | My Page’, Ui.ac.id. Accessed: Sep. 16, 2026. [Online]. Available: https://emas3.ui.ac.id/mod/resource/view.php?id=3135303

## Programming

### 5. Transfer Struct via Queue (Pass by Reference) (40 Poin)

Buatlah program ESP32 menggunakan FreeRTOS untuk mentransfer data struct antar-dua task menggunakan Queue secara **Pass by Reference**.

#### Ketentuan Program:

1. **Struktur Data:** Buat struct dengan atribut **String pesan** dan **bool ada_angka** (bernilai **true** kalau pesan ada angka **0** sampai **9**, dan **false** kalau tidak ada angka).
2. **InputTask (Producer):** Membaca input string dari Serial Monitor, mengecek apakah ada karakter angka di dalamnya, lalu mengirimkan **pointer struct** ke antrean Queue (**pass by reference**).
3. **ReceiverTask (Consumer):** Menunggu data dari Queue secara **blocking** (**portMAX_DELAY**), mencetak pesan, status angka, alamat pointer, dan waktu tick RTOS ke Serial Monitor, lalu membebaskan memori struct.
4. **Ukuran Queue:** Ditentukan dari digit terakhir NPM kalian:
   - Kalau digit terakhir **0** atau **1** $\rightarrow$ kapasitas = **10**.
   - Kalau digit terakhir **2 sampai 9** $\rightarrow$ kapasitas = **digit terakhir NPM**.

#### Acceptance Criteria:

1. Program memakai 2 task (**InputTask** dan **ReceiverTask**) serta 1 FreeRTOS Queue.
2. Pengiriman data ke Queue wajib memakai metode **Pass by Reference** (mengirim pointer atau alamat memori struct).
3. Kapasitas Queue wajib sesuai dengan aturan digit terakhir NPM kalian.
4. Manajemen memori harus aman: bebas dari **dangling pointer** dan tidak terjadi **memory leak**.
5. Task penerima wajib bekerja secara **blocking** (**portMAX_DELAY**) tanpa menggunakan fungsi **delay()** bawaan Arduino.

Contoh format output:

```text
[Init] Queue dibuat dengan kapasitas: 5 item.

[InputTask] Masukkan pesan: Halo Praktikum IoT
[1450] ReceiverTask menerima data:
  -> Pesan          : Halo Praktikum IoT
  -> Ada Angka      : false
  -> Alamat Pointer : 0x3ffe4210

[InputTask] Masukkan pesan: ESP32 Modul 3 Berhasil
[3820] ReceiverTask menerima data:
  -> Pesan          : ESP32 Modul 3 Berhasil
  -> Ada Angka      : true
  -> Alamat Pointer : 0x3ffe4210

[InputTask] Masukkan pesan: Queue FreeRTOS Aman
[6150] ReceiverTask menerima data:
  -> Pesan          : Queue FreeRTOS Aman
  -> Ada Angka      : false
  -> Alamat Pointer : 0x3ffe4210

[InputTask] Masukkan pesan: Sensor Suhu 28 Derajat
[9400] ReceiverTask menerima data:
  -> Pesan          : Sensor Suhu 28 Derajat
  -> Ada Angka      : true
  -> Alamat Pointer : 0x3ffe4210
```

### Kode Program

```cpp
#include <Arduino.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>

typedef struct {
    String message;
    bool number_exist = false;
} SensorData;

QueueHandle_t dataQueue;

void vInputTask(void *parameters) {
    TickType_t xTick = xTaskGetTickCount();
    const TickType_t xPeriod = pdMS_TO_TICKS(100);

    Serial.printf("[InputTask] Masukan pesan: ");

    while(1) {
        if (Serial.available() > 0) {
            String input = Serial.readStringUntil('\n');
            input.trim();

            if (input.length() > 0) {
                Serial.println(input);
                SensorData *dataPtr = new SensorData();
                dataPtr->message = input;

                for (char c : input) {
                    if (isDigit(c)) {
                        dataPtr->number_exist = true;
                        break;
                    }
                }

                BaseType_t status = xQueueSend(dataQueue, &dataPtr, portMAX_DELAY);

                if (status != pdPASS) {
                    delete dataPtr;
                }
                
                vTaskDelay(pdMS_TO_TICKS(50));
                Serial.print("\n[InputTask] Masukkan pesan: ");
            }
        }
        vTaskDelayUntil(&xTick, xPeriod);
    }
}

void vReceiverTask(void *parameters) {
    SensorData *receivedPtr = NULL;

    while (1) {
        if (xQueueReceive(dataQueue, &receivedPtr, portMAX_DELAY) == pdPASS) {
            Serial.printf("[%u] ReceiverTask menerima data:\n", (uint32_t)xTaskGetTickCount());
            Serial.printf("-> Pesan          : %s\n", receivedPtr->message.c_str());
            Serial.printf("-> Ada Angka      : %s\n", receivedPtr->number_exist ? "true" : "false");
            Serial.printf("-> Alamat Pointer : %p\n\n", (void*)receivedPtr);
            receivedPtr = NULL;
        }
        delete receivedPtr;
    }
}

void setup() {
    Serial.begin(115200);
    delay(1000);
    //NPM:2406487090
    dataQueue = xQueueCreate(10, sizeof(SensorData *));
    Serial.printf("[Init] Queue dibuat dengan kapasitas: 10\n\n");

    if (dataQueue != NULL) {
        xTaskCreatePinnedToCore(vInputTask, "Input", 2048, NULL, 1, NULL, 1);
        xTaskCreatePinnedToCore(vReceiverTask, "Receive", 2048, NULL, 2, NULL, 1);
    }
}

void loop() {
    vTaskDelete(NULL);
}
```

### Gambar Output Kode

![image](https://hackmd.io/_uploads/rk_cJXtYMl.png)
![image](https://hackmd.io/_uploads/HklskmKFzx.png)

### Analisis Singkat
Program melakukan transfer data struct antar-task dengan pass by reference menggunakan queue FreeRTOS. vReceiverTask berjalan menggunakan constant portMAX_DELAY untuk menunggu kiriman data dari vInputTask tanpa membuang CPU cycle dengan polling ataupun fungsi delay().