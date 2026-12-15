---
title: CS1_Modul4

---

---
title: CS1_Modul4
---

# CS1 Modul 4 - Deadlock & Synchronization

Pembuat: CH

Nama: Qais Ismail
NPM: 2406487090

Group A19 :

1. Michael Christian - 2406348944
2. Qais Ismail - 2406487090
3. Joshua Ricardo Riangkamang - 24063463946 

## Peralatan yang diperlukan

- ESP32 (1)
- Breadboard (1)
- Jumper cable Female to Female (3)
- Jumper cable Female to Male (3)
- Resistor (1)

## Case Study

Pada praktikum kali ini, kalian ditugaskan untuk melakukan debugging pada source code - source code yang telah disediakan. Source code - source code dibawah memiliki bug. Kalian harus dapat mengidentifikasi masalah yang ada dan memperbaiki source code - source code tersebut. Pastikan kalian membaca peraturan yang ada dan note pada setiap case yang diberikan. Good luck, have fun!!!

---

### Peraturan Case Study :

- Dilarang **menghapus** atau **mengubah** isi kode yang sudah ada
- Hanya diperbolehkan untuk **mengubah urutan** kode yang telah diberikan atau **menambah** kode baru
- Source code dalam kelompok diperbolehkan sama, tetapi analisis tetap dilakukan secara individu
- Baca dengan baik note yang diberikan untuk setiap casenya

---

### Case 1

**Note** :

- String yang diprint ke serial monitor **boleh** untuk diubah asalkan isi dari pesan tersebut masih sesuai (contoh ada dibawah code)

**Code** :x

```cpp
#include <Arduino.h>

SemaphoreHandle_t xAWPSemaphore;
SemaphoreHandle_t xMIDSemaphore;

void vGreenTask(void *pvParameter){
  while (1){
    Serial.println("[Green] Try to buy AWP"); //Boleh ubah isinya
    if(xSemaphoreTake(xAWPSemaphore, portMAX_DELAY) == pdTRUE){
      Serial.println("[Green] bought AWP"); //Boleh ubah isinya
      vTaskDelay(100 / portTICK_PERIOD_MS);

      Serial.println("[Green] wants to go MID"); //Boleh ubah isinya
      if(xSemaphoreTake(xMIDSemaphore, portMAX_DELAY) == pdTRUE){
        Serial.println("[Green] died"); //Boleh ubah isinya

        xSemaphoreGive(xMIDSemaphore);
      }
      xSemaphoreGive(xAWPSemaphore);
    }
    vTaskDelay(500 / portTICK_PERIOD_MS);
  }
}

void vLegTask(void *pvParameter){
  while(1){
    Serial.println("[Leg] wants to go MID"); //Boleh ubah isinya
    if(xSemaphoreTake(xMIDSemaphore, portMAX_DELAY) == pdTRUE){
      Serial.println("[Leg] made it to MID"); //Boleh ubah isinya
      vTaskDelay(100 / portTICK_PERIOD_MS);


      Serial.println("[Leg] Try to loot AWP"); //Boleh ubah isinya
      if(xSemaphoreTake(xAWPSemaphore, portMAX_DELAY) == pdTRUE){
        Serial.println("[Leg] died"); //Boleh ubah isinya

        xSemaphoreGive(xAWPSemaphore);
      }
      xSemaphoreGive(xMIDSemaphore);
    }
    vTaskDelay(500 / portTICK_PERIOD_MS);
  }
}

void setup(){
  Serial.begin(115200);

  xAWPSemaphore = xSemaphoreCreateMutex();
  xMIDSemaphore = xSemaphoreCreateMutex();

  xTaskCreatePinnedToCore(
    vGreenTask,
    "Green Task",
    2048,
    NULL,
    1,
    NULL,
    0
  );

  xTaskCreatePinnedToCore(
    vLegTask,
    "Leg Task",
    2048,
    NULL,
    1,
    NULL,
    1
  );

  vTaskDelete(NULL);
}

void loop() {}
```

---

### Case 2

**Note** :

- Jikalau `LED_BUILTIN` pada esp32 kalian tidak dapat bekerja, kalian dapat menggunakan 2 LED eksternal saja. Tandai pada jawaban kalian jika menggunakan 2 Led Eksternal
- Efesiensi pada solusi akan dinilai

**Code** :

```cpp
#include <Arduino.h>

#define LED_RED 4

SemaphoreHandle_t xLEDMutex;

void vBlueLEDTask(void *pvParameters){
  const TickType_t xDelay = 500 / portTICK_PERIOD_MS;

  while(1){
    if(xSemaphoreTake(xLEDMutex, portMAX_DELAY) == pdTRUE){
      digitalWrite(LED_BUILTIN, HIGH);
      vTaskDelay(xDelay);

      digitalWrite(LED_BUILTIN, LOW);
      vTaskDelay(xDelay);

      xSemaphoreGive(xLEDMutex);
    }
  }
}

void vRedLEDTask(void *pvParameters){
  const TickType_t xDelay = 500 / portTICK_PERIOD_MS;

  while(1){
    if(xSemaphoreTake(xLEDMutex, portMAX_DELAY) == pdTRUE){
      digitalWrite(LED_RED, HIGH);
      vTaskDelay(xDelay);

      digitalWrite(LED_RED, LOW);
      vTaskDelay(xDelay);

      xSemaphoreGive(xLEDMutex);
    }
  }
}

void setup(){
  Serial.begin(115200);

  pinMode(LED_BUILTIN, OUTPUT);
  pinMode(LED_RED, OUTPUT);

  xLEDMutex = xSemaphoreCreateMutex();

  xTaskCreatePinnedToCore(
    vBlueLEDTask,
    "Blue Task",
    2048,
    NULL,
    1,
    NULL,
    0
  );

  xTaskCreatePinnedToCore(
    vRedLEDTask,
    "Red Task",
    2048,
    NULL,
    1,
    NULL,
    1
  );

  vTaskDelete(NULL);
}

void loop() {}
```

## Pertanyaan

### Case 1 (50 Poin)

1. Jalankan kode diatas TANPA DIPERBAIKI dan perhatikan hasil dari serial monitor
![output1cs1](https://hackmd.io/_uploads/By7A6vmqMg.jpg)

   _Note: Kalo rangakaian asli foto rangkaian beserta serial monitor dalam satu image. Kalo wokwi, screenshot rangkaian dan serial monitor dalam satu image (APUS NOTE INI DIJAWABAN KALIAN)_

2. Tunjukan masalah yang dihasilkan oleh kode diatas dan Identifikasi apa yang salah dari hal tersebut

   Terlihat dari kedua task. Keduanya tidak berhasil mengeksekusi critical section yaitu print "died" karena masalah race condition dari mutex-nya.

3. Jelaskan problem yang muncul dalam program tersebut!

```cpp=
// void vGreenTask(void *pvParameter){
//   while (1){
//     Serial.println("[Green] Try to buy AWP"); //Boleh ubah isinya
    if(xSemaphoreTake(xAWPSemaphore, portMAX_DELAY) == pdTRUE){
//       Serial.println("[Green] bought AWP"); //Boleh ubah isinya
//       vTaskDelay(100 / portTICK_PERIOD_MS);

//       Serial.println("[Green] wants to go MID"); //Boleh ubah isinya
      if(xSemaphoreTake(xMIDSemaphore, portMAX_DELAY) == pdTRUE){
//         Serial.println("[Green] died"); //Boleh ubah isinya

        xSemaphoreGive(xMIDSemaphore);
//       }
      xSemaphoreGive(xAWPSemaphore);
//     }
//     vTaskDelay(500 / portTICK_PERIOD_MS);
//   }
// }

// void vLegTask(void *pvParameter){
//   while(1){
//     Serial.println("[Leg] wants to go MID"); //Boleh ubah isinya
    if(xSemaphoreTake(xMIDSemaphore, portMAX_DELAY) == pdTRUE){
//       Serial.println("[Leg] made it to MID"); //Boleh ubah isinya
//       vTaskDelay(100 / portTICK_PERIOD_MS);


//       Serial.println("[Leg] Try to loot AWP"); //Boleh ubah isinya
      if(xSemaphoreTake(xAWPSemaphore, portMAX_DELAY) == pdTRUE){
//         Serial.println("[Leg] died"); //Boleh ubah isinya

        xSemaphoreGive(xAWPSemaphore);
//       }
      xSemaphoreGive(xMIDSemaphore);
//     }
//     vTaskDelay(500 / portTICK_PERIOD_MS);
//   }
// }
```

Kondisi yang terjadi adalah race condition dan deadlock karena taskA ingin menggunakan mutex taskB yang sedang dipakai dan juga taskB ingin menggunakan mutex taskA yang sedang dipakai.

4. Jelaskan solusi yang dapat diterapkan untuk memperbaiki kode diatas!

Setiap mutex setelah menyelesaikan critical section, semaphore atau mutex langsung di-give atau dilepas. Yang harus dilakukan pada source code adalah kita harus melakukan xSemaphoreGive() sesaat setelah critical section pada semaphore / mutex yang sama selesai. Seperti di bawah ini:
```cpp
    if(xSemaphoreTake(xAWPSemaphore, portMAX_DELAY) == pdTRUE){
//       Serial.println("[Green] bought AWP"); //Boleh ubah isinya
//       vTaskDelay(100 / portTICK_PERIOD_MS);
         xSemaphoreGive(xAWPSemaphore);
```

5. Berikan dan jalankan kode yang sudah diperbaiki

```cpp
#include <Arduino.h>

SemaphoreHandle_t xAWPSemaphore;
SemaphoreHandle_t xMIDSemaphore;

void vGreenTask(void *pvParameter){
  while (1){
    Serial.println("[Green] Try to buy AWP"); //Boleh ubah isinya
    if(xSemaphoreTake(xAWPSemaphore, portMAX_DELAY) == pdTRUE){
      Serial.println("[Green] bought AWP"); //Boleh ubah isinya
      vTaskDelay(100 / portTICK_PERIOD_MS);
      xSemaphoreGive(xAWPSemaphore);

      Serial.println("[Green] wants to go MID"); //Boleh ubah isinya
      if(xSemaphoreTake(xMIDSemaphore, portMAX_DELAY) == pdTRUE){
        Serial.println("[Green] died"); //Boleh ubah isinya

        xSemaphoreGive(xMIDSemaphore);
      }
    }
    vTaskDelay(500 / portTICK_PERIOD_MS);
  }
}

void vLegTask(void *pvParameter){
  while(1){
    Serial.println("[Leg] wants to go MID"); //Boleh ubah isinya
    if(xSemaphoreTake(xMIDSemaphore, portMAX_DELAY) == pdTRUE){
      Serial.println("[Leg] made it to MID"); //Boleh ubah isinya
      vTaskDelay(100 / portTICK_PERIOD_MS);
      xSemaphoreGive(xMIDSemaphore);


      Serial.println("[Leg] Try to loot AWP"); //Boleh ubah isinya
      if(xSemaphoreTake(xAWPSemaphore, portMAX_DELAY) == pdTRUE){
        Serial.println("[Leg] died"); //Boleh ubah isinya

        xSemaphoreGive(xAWPSemaphore);
      }
    }
    vTaskDelay(500 / portTICK_PERIOD_MS);
  }
}

void setup(){
  Serial.begin(115200);

  xAWPSemaphore = xSemaphoreCreateMutex();
  xMIDSemaphore = xSemaphoreCreateMutex();

  xTaskCreatePinnedToCore(
    vGreenTask,
    "Green Task",
    2048,
    NULL,
    1,
    NULL,
    0
  );

  xTaskCreatePinnedToCore(
    vLegTask,
    "Leg Task",
    2048,
    NULL,
    1,
    NULL,
    1
  );

  vTaskDelete(NULL);
}

void loop() {}
```
![output2cs1](https://hackmd.io/_uploads/BJ3_e_7cfl.jpg)

### Case 2 (50 Poin)

1. Jalankan kode diatas TANPA DIPERBAIKI dan perhatikan hasil dari serial monitor

![output1cs2](https://hackmd.io/_uploads/r1cKB_7qMl.jpg)


2. Tunjukan masalah yang dihasilkan oleh kode diatas dan Identifikasi apa yang salah dari hal tersebut

   Led yang terhubung pada pin 4 tidak blinking.

3. Jelaskan problem yang muncul dalam program tersebut!

Setelah mutex dilepas, while loop balik ke atas dan langsung mengambil mutex itu kembali sehingga mem-block mutex dari task2. Karena race condition, task1 akan terus menerus mendapatkan mutex-nya. Masalah ini bisa terjadi karena setelah mutex dilepas tidak di-delay dulu pada program-nya.

```cpp=
// #include <Arduino.h>

// #define LED_RED 4

// SemaphoreHandle_t xLEDMutex;

void vBlueLEDTask(void *pvParameters){
//   const TickType_t xDelay = 500 / portTICK_PERIOD_MS;

  while(1){
    if(xSemaphoreTake(xLEDMutex, portMAX_DELAY) == pdTRUE){
//       digitalWrite(LED_BUILTIN, HIGH);
//       vTaskDelay(xDelay);

//       digitalWrite(LED_BUILTIN, LOW);
//       vTaskDelay(xDelay);

      xSemaphoreGive(xLEDMutex);
    }
  }
}

void vRedLEDTask(void *pvParameters){
//   const TickType_t xDelay = 500 / portTICK_PERIOD_MS;

  while(1){
    if(xSemaphoreTake(xLEDMutex, portMAX_DELAY) == pdTRUE){
//       digitalWrite(LED_RED, HIGH);
//       vTaskDelay(xDelay);

//       digitalWrite(LED_RED, LOW);
//       vTaskDelay(xDelay);

      xSemaphoreGive(xLEDMutex);
    }
  }
}
```

4. Jelaskan solusi yang dapat diterapkan untuk memperbaiki kode diatas!

Kami hanya memindahkan delay yang sebelumnya ada setelah led off, sekarang diletakan setelah xSemaphoreGive seperti berikut:

```cpp=
// #include <Arduino.h>

// #define LED_RED 4

// SemaphoreHandle_t xLEDMutex;

void vBlueLEDTask(void *pvParameters){
//   const TickType_t xDelay = 500 / portTICK_PERIOD_MS;

  while(1){
    if(xSemaphoreTake(xLEDMutex, portMAX_DELAY) == pdTRUE){
//       digitalWrite(LED_BUILTIN, HIGH);
//       vTaskDelay(xDelay);

//       digitalWrite(LED_BUILTIN, LOW);
      
      xSemaphoreGive(xLEDMutex);
    }
    vTaskDelay(xDelay);
  }
}

void vRedLEDTask(void *pvParameters){
//   const TickType_t xDelay = 500 / portTICK_PERIOD_MS;

  while(1){
    if(xSemaphoreTake(xLEDMutex, portMAX_DELAY) == pdTRUE){
//       digitalWrite(LED_RED, HIGH);
//       vTaskDelay(xDelay);

//       digitalWrite(LED_RED, LOW);
      
      xSemaphoreGive(xLEDMutex);
    }
    vTaskDelay(xDelay);
  }
}
```


5. Berikan dan jalankan kode yang sudah diperbaiki

```cpp
#include <Arduino.h>

#define LED_RED 4

SemaphoreHandle_t xLEDMutex;

void vBlueLEDTask(void *pvParameters){
  const TickType_t xDelay = 500 / portTICK_PERIOD_MS;

  while(1){
    if(xSemaphoreTake(xLEDMutex, portMAX_DELAY) == pdTRUE){
      digitalWrite(LED_BUILTIN, HIGH);
      vTaskDelay(xDelay);

      digitalWrite(LED_BUILTIN, LOW);
      
      xSemaphoreGive(xLEDMutex);
    }
    vTaskDelay(xDelay);
  }
}

void vRedLEDTask(void *pvParameters){
  const TickType_t xDelay = 500 / portTICK_PERIOD_MS;

  while(1){
    if(xSemaphoreTake(xLEDMutex, portMAX_DELAY) == pdTRUE){
      digitalWrite(LED_RED, HIGH);
      vTaskDelay(xDelay);

      digitalWrite(LED_RED, LOW);
      
      xSemaphoreGive(xLEDMutex);
    }
    vTaskDelay(xDelay);
  }
}

void setup(){
  Serial.begin(115200);

  pinMode(LED_BUILTIN, OUTPUT);
  pinMode(LED_RED, OUTPUT);

  xLEDMutex = xSemaphoreCreateMutex();

  xTaskCreatePinnedToCore(
    vBlueLEDTask,
    "Blue Task",
    2048,
    NULL,
    1,
    NULL,
    0
  );

  xTaskCreatePinnedToCore(
    vRedLEDTask,
    "Red Task",
    2048,
    NULL,
    1,
    NULL,
    1
  );

  vTaskDelete(NULL);
}

void loop() {}

```
![output2cs2](https://hackmd.io/_uploads/rkNNrOXqMx.jpg)
![output22cs2](https://hackmd.io/_uploads/HklqVHumqfx.jpg)

