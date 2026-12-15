---
title: CS2_IOT4_QaisIsmail_2406487090

---

---
title: CS2_Modul4
---

# CS2 Modul 4 - Deadlock & Synchronization

Pembuat: CH

Nama: Qais Ismail
NPM: 2406487090

### Sepatu Bebek

![picture 1](https://i.imgur.com/qy84yxX.png)

> "Tahukah kamu? Bebek memiliki kaki simetri bilateral, artinya kaki kanan dan kiri memiliki bentuk yang sama tidak seperti manusia"

Ada 3 bebek yang tidak pernah berhenti berlari. Namun sayang mereka hanya memiliki 3 buah sepatu.

Ketiga bebek ingin berlari bersamaan.

Bebek1 ingin menggunakan sepatu 1 dan 2.
Bebek2 ingin menggunakan sepatu 2 dan 3.
Bebek3 ingin menggunakan sepatu 3 dan 1.

Mereka akan terpaksa bergantian menggunakan sepatu agar semua bisa berlari. Coba simulasikan situasi ini.

### Ketentuan Program (60 poin)

> PASTIKAN MENGIKUTI ARAHAN INI DENGAN SAMA PERSIS (spoiler: arahan belum benar)

1. Buatlah sebuah array global yang berisi 3 Semaphore sebagai kunci untuk setiap sepatu.

2. Buatlah Task Generic (vTaskBebek) dengan ketentuan:
   - Priority : 1
   - Functionality :
   - Inisialisasi sepatu pertama sesuai parameter ID bebek
   - Tentukan sepatu kedua yang akan diambil
   - Lakukan print `Bebek ke {nomor} ingin mengakses sepatu {nomor sepatu pertama}`
   - Kunci semaphore untuk sepatu pertama
   - Jika berhasil, lakukan print `Bebek ke {nomor} mendapatkan akses ke sepatu {nomor sepatu pertama}`
     - Lakukan delay 200ms
   - Lakukan print `Bebek ke {nomor} ingin mengakses sepatu {nomor sepatu kedua}`
   - Kunci semaphore untuk sepatu kedua
   - Jika berhasil mengunci keduanya, lakukan print `Bebek ke {nomor} sedang berlari menggunakan sepatu {nomor sepatu pertama} dan sepatu {nomor sepatu kedua}`
     - Lakukan delay 200ms
     - Lepaskan kedua kunci
   - Perbarui sepatu pertama untuk iterasi berikutnya
     - Lakukan delay 200ms
     - Ulangi ke langkah kedua

3. Buatlah bagian setup
   - Mulai serial dengan baud rate 115200
   - Inisialisasi ketiga semaphore dengan loop
   - Inisialisasi ketiga task dengan loop dengan ID yang berbeda beda di parameternya (1, 2, dan 3)

Code :

```cpp
#include <Arduino.h>

SemaphoreHandle_t xShoe[3];

void vTaskBebek(void* parameters) {
    // (int)(uintptr_t)parameters: parameters (8 bytes) -> (uintptr_t) parameters (4 bytes) = bebekId (4 bytes)
    int bebekID = (int)(uintptr_t)parameters;
    
    int shoe1 = bebekID - 1;

    while(1) {
        int shoe2 = (shoe1 + 1) % 3;

        Serial.printf("1. Bebek ke %d ingin mengakses sepatu %d\n", bebekID, shoe1 + 1);
        if(xSemaphoreTake(xShoe[shoe1], portMAX_DELAY) == pdTRUE) {
            Serial.printf("Bebek ke %d mendapatkan akses ke sepatu %d\n", bebekID, shoe1 + 1);
            vTaskDelay(pdMS_TO_TICKS(200));
            
            Serial.printf("2. Bebek ke %d ingin mengakses sepatu %d\n", bebekID, shoe2 + 1);
            if (xSemaphoreTake(xShoe[shoe2], portMAX_DELAY) == pdTRUE) {
                Serial.printf("Bebek ke %d sedang berlari menggunakan sepatu %d dan sepatu %d\n", bebekID, shoe1 + 1, shoe2 + 1);
                vTaskDelay(pdMS_TO_TICKS(200));
                
                xSemaphoreGive(xShoe[shoe1]);
                xSemaphoreGive(xShoe[shoe2]);
            }
        }
        
        shoe1 = shoe2;
        vTaskDelay(pdMS_TO_TICKS(200));
    }
}

void setup() {
    Serial.begin(115200);
    delay(1000);

    for (int i = 0; i < 3; i++) {
        xShoe[i] = xSemaphoreCreateMutex();
    }

    for (int i = 1; i <= 3; i++) {
        // (void *)(uintptr_t)i: i (4 bytes) -> (uintptr) i (8 bytes) = void * (8 bytes)
        xTaskCreatePinnedToCore(vTaskBebek, "TaskBebek", 2048, (void *)(uintptr_t)i, 1, NULL, 1);
    }

    vTaskDelete(NULL);
}

void loop() {

}
```

Hasil running:
![image](https://hackmd.io/_uploads/H11ahBHqfe.png)

### Leg tampil (40 poin)

1. Jalankan kode dan lakukanlah observasi. Tunjukkan saat program tidak berjalan dengan baik dan beritahu apa yang terjadi program tersebut (10 poin)

Program berhenti berjalan saat ingin mengambil mutex ke 2 kalinya.

2. Apakah yang menjadi pemicu utama yang menjadi penyebab kegagalan program? Jelaskanlah alasan dibalik kegagalan yang terjadi pada sistem! (10 poin)

Terlihat semua mutex terhenti dan tidak ada yang mengeksekusi xSemaphoreTake condition kedua karena seluruh mutex sedang digunakan pada xSemaphoreTake condition yang pertama dan terjadi deadlock karena seluruh mutex hanya dikembalikan jika xSemaphoreTake condition yang kedua tereksekusi, sedangkan xSemaphoreTake condition yang kedua tidak bisa digunakan karena, balik lagi, semua mutex sedang dipakai di xSemaphoreTake condition yang pertama.

3. Tuliskanlah kembali `vTaskBebek` yang bekerja dengan baik! (15 poin)
   _NOTE: DILARANG MENAMBAHKAN ATAU MENGHAPUS SEMAPHORE YANG SUDAH ADA._
   
```cpp=
#include <Arduino.h>

SemaphoreHandle_t xShoe[3];

void vTaskBebek(void* parameters) {
    // (int)(uintptr_t)parameters: parameters (8 bytes) -> (uintptr_t) parameters (4 bytes) = bebekId (4 bytes)
    int bebekID = (int)(uintptr_t)parameters;
    
    int shoe1 = bebekID - 1;

    while(1) {
        int shoe2 = (shoe1 + 1) % 3;

        int lock1 = (shoe1 < shoe2) ? shoe1 : shoe2;
        int lock2 = (shoe1 < shoe2) ? shoe2 : shoe1;

        Serial.printf("1. Bebek ke %d ingin mengakses sepatu %d\n", bebekID, shoe1 + 1);
        if(xSemaphoreTake(xShoe[lock1], portMAX_DELAY) == pdTRUE) {
            Serial.printf("Bebek ke %d mendapatkan akses ke sepatu %d\n", bebekID, shoe1 + 1);
            vTaskDelay(pdMS_TO_TICKS(200));
            
        
            Serial.printf("2. Bebek ke %d ingin mengakses sepatu %d\n", bebekID, shoe2 + 1);
            if (xSemaphoreTake(xShoe[lock2], portMAX_DELAY) == pdTRUE) {
                Serial.printf("Bebek ke %d sedang berlari menggunakan sepatu %d dan sepatu %d\n", bebekID, shoe1 + 1, shoe2 + 1);
                vTaskDelay(pdMS_TO_TICKS(200));
                
                xSemaphoreGive(xShoe[lock1]);
                xSemaphoreGive(xShoe[lock2]);
            }
        }
        
        shoe1 = shoe2;
        vTaskDelay(pdMS_TO_TICKS(200));
    }
}

void setup() {
    Serial.begin(115200);
    delay(1000);

    for (int i = 0; i < 3; i++) {
        xShoe[i] = xSemaphoreCreateMutex();
    }

    for (int i = 1; i <= 3; i++) {
        // (void *)(uintptr_t)i: i (4 bytes) -> (uintptr) i (8 bytes) = void * (8 bytes)
        xTaskCreatePinnedToCore(vTaskBebek, "TaskBebek", 2048, (void *)(uintptr_t)i, 1, NULL, 1);
    }

    vTaskDelete(NULL);
}

void loop() {

}


```

4. Screenshot hasil program yang telah diperbaiki! (5 poin)

![image](https://hackmd.io/_uploads/S1URMIHcMx.png)