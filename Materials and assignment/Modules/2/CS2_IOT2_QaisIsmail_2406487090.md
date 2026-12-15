---
title: CS2_IOT2_QaisIsmail_2406487090

---

---
title: 'CS2 Modul 2 : Task Management'

---

# CS2 Modul 2 : Task Management

## <span style="color:yellow;">(SCREENSHOT TIAP LANGKAH)</span>

```text
Nama: Qais Ismail
NPM: 2406487090
```

---

## Tujuan Praktikum

* Paham mengenai konsep *task scheduling* pada FreeRTOS.
* Dapat mengimplementasikan lebih dari satu *task* dengan prioritas yang beragam.
* Dapat memahami bagaimana satu *task* dapat memengaruhi perilaku *task* lainnya melalui perubahan nilai pada sistem.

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

### Bagian 1: Pembuatan *Task*

Pada praktikum ini, ESP32 akan disimulasikan sebagai sebuah **cold storage temperature warning system**.

Buatlah dua buah *tasks*:

### 1. `SerialTask`

Task ini digunakan untuk membaca *input* dari Serial Monitor dengan format:

```text
Temperature:XX
```

Nilai `XX` merepresentasikan suhu pada ruang cold storage.

Contoh input:

```text
Temperature:3
Temperature:10
Temperature:20
Temperature:-5
```

`SerialTask` bertugas membaca input tersebut dan memperbarui nilai suhu sistem.

![image](https://hackmd.io/_uploads/S1R8LTzKze.png)
![image](https://hackmd.io/_uploads/BkfRIpMKGg.png)

---

### 2. `LedTask`

Task ini digunakan sebagai indikator kondisi suhu cold storage.

Interval blink LED berubah sesuai kategori suhu berikut:

* **Temperature ≤ 5°C**
  Status: **NORMAL**
  LED blink lambat dengan interval **1000 ms**.

* **5°C < Temperature < 15°C**
  Status: **WARNING**
  LED blink sedang dengan interval **500 ms**.

* **Temperature ≥ 15°C**
  Status: **CRITICAL**
  LED blink cepat dengan interval **200 ms**.

Setiap perubahan status harus ditampilkan pada Serial Monitor.

Contoh output:

```text
[NORMAL] Temperature=3 C | LED interval=1000 ms
```

```text
[WARNING] Temperature=10 C | LED interval=500 ms
```

```text
[CRITICAL] Temperature=20 C | LED interval=200 ms
```

Pastikan informasi mengenai suhu, status, dan interval LED dapat diamati melalui Serial Monitor.

![image](https://hackmd.io/_uploads/BklB2Aztzg.png)
![image](https://hackmd.io/_uploads/SkDLn0GYze.png)
![image](https://hackmd.io/_uploads/Hyzs20ftMe.png)


---

## Bagian 2: *Error Handling*

Program harus menangani kondisi berikut:

1. Jika input Serial tidak sesuai format:

```text
Temperature:XX
```

maka input tersebut harus **diabaikan**.

Contoh input tidak valid:

```text
Temp:10
temperature:5
Hello
Temperature:
```

![image](https://hackmd.io/_uploads/Hyz0VyXYzx.png)
![image](https://hackmd.io/_uploads/B1IlSkQtze.png)

2. Jika nilai suhu lebih kecil dari **-20°C**, maka nilai suhu diset menjadi:

```text
-20°C
```

3. Jika nilai suhu lebih besar dari **50°C**, maka nilai suhu diset menjadi:

```text
50°C
```
![image](https://hackmd.io/_uploads/BkJSHJXtMe.png)

4. Pastikan interval LED tidak pernah kurang dari **100 ms**.
![image](https://hackmd.io/_uploads/B1MvHy7Yfg.png)

---

## Bagian 3: Pengujian

Jalankan program dan lakukan seluruh pengujian berikut.

### 1. Kondisi Default

Anggap suhu awal sistem adalah:

```text
5°C
```

Expected behavior:

```text
Status: NORMAL
LED interval: 1000 ms
```

---

### 2. Kondisi NORMAL

Input:

```text
Temperature:3
```

Expected output:

```text
[NORMAL] Temperature=3 C | LED interval=1000 ms
```

LED harus blink lambat.

---

### 3. Kondisi WARNING

Input:

```text
Temperature:10
```

Expected output:

```text
[WARNING] Temperature=10 C | LED interval=500 ms
```

LED harus blink sedang.

---

### 4. Kondisi CRITICAL

Input:

```text
Temperature:20
```

Expected output:

```text
[CRITICAL] Temperature=20 C | LED interval=200 ms
```

LED harus blink cepat.

---

### 5. Pengujian Batas Minimum

Input:

```text
Temperature:-30
```

Expected behavior:

```text
Temperature diset menjadi -20°C
```

Status:

```text
NORMAL
```

---

### 6. Pengujian Batas Maksimum

Input:

```text
Temperature:60
```

Expected behavior:

```text
Temperature diset menjadi 50°C
```

Status:

```text
CRITICAL
```

---

### 7. Pengujian Input Tidak Valid

Input:

```text
Temp:10
```

Expected behavior:

```text
Input diabaikan.
```

Nilai suhu sebelumnya tidak berubah.

---

### 8. Bukti Pengujian

Ambil screenshot untuk seluruh kondisi pengujian dan pastikan terlihat:

* input Serial,
* nilai suhu,
* status cold storage,
* interval LED,
* serta perilaku LED.

![image](https://hackmd.io/_uploads/HJ-gYJ7FGx.png)
![image](https://hackmd.io/_uploads/rk7ZF1mtMg.png)
![image](https://hackmd.io/_uploads/SkefK1mtGg.png)
![image](https://hackmd.io/_uploads/HkhMFJQtMx.png)
![image](https://hackmd.io/_uploads/By2BF1QKfx.png)
![image](https://hackmd.io/_uploads/HyOQYJXKzg.png)

* https://drive.google.com/file/d/1PKlAPZZWIt7FaQbQ0lA2mUpWYGUBfdjR/view?usp=sharing
* https://drive.google.com/file/d/15m10384N32YGUfl6069HrGG_UgnVTxL_/view?usp=sharing
* https://drive.google.com/file/d/1z2VsoJnh95hQ4C76xgB-W2n3r7A5YP_M/view?usp=sharing

---

## Bagian 4: Analisis

### 1. Implementasi Program <span style="color:red;">(50 Poin)</span>

Masukkan seluruh kode program kalian pada bagian ini.

```cpp
#include <Arduino.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <String>

TaskHandle_t xSerialTaskHandle = NULL;
TaskHandle_t xLedTaskHandle = NULL;

#ifndef LED_BUILTIN
#define LED_BUILTIN 2
#endif

static const int LED_PIN = LED_BUILTIN;

// mainly used for inter-task temperature data exchange
volatile int globalTemperature = 5;

// get the temperature number from the user input
int extractTempFromBuffer(char* buffer) {
    // if the user only typed in "Temperature:", the previos that condition execute this function
    // will be passed and set the temperature to 0, because I set the digits to 0 initially.
    // So to handle this edge case I deny it as follows:
    if (buffer[12] == '\0') { // "Temperature:" is on 0-11 indexes, then index 12 is '\0'
        return globalTemperature; // returns current temperature
    }

    int digits = 0;
    int sign = 1;

    for (int i = 0; buffer[i] != '\0'; i++) {
        // if the user typed in negative number
        if (buffer[i] == '-') {
            sign = -1;
        }

        if (buffer[i] >= '0' && buffer[i] <= '9') {
            digits = (digits * 10) + (buffer[i] - '0'); //convert
        }
    }

    // multiply digits with sign first then return it
    digits *= sign;
    // if temperature given is below -20 or above 50, handle it accordingly
    if (digits < -20) {
        return -20;
    } else if (digits > 50) {
        return 50;
    } else {
        return digits; 
    }
}

void vSerialTask(void* pv) {
    TickType_t xBaseTimeline = xTaskGetTickCount();
    const TickType_t xPeriod = pdMS_TO_TICKS(1000);

    char input;
    static char buffer[100];
    // setting the format target (can only be passed with pointer)
    static char* target = "Temperature:";
    static int index = 0;

    while(true) {
        while(Serial.available() > 0) {
            input = Serial.read();
            // the user needs to press enter for the input
            if (input == '\n') {
                buffer[index] = '\0';
                // use strncmp for matching the "Temperature:" format. 
                // 12 means the first 12 char in that buffer which is the length of "Temperature:".
                if (strncmp(buffer, target, 12) == 0) {
                    globalTemperature = extractTempFromBuffer(buffer);
                    Serial.printf("%s\n", buffer);
                } else {
                    continue;
                }
                
                // to use the same buffer for the next input I have to reset the index
                index = 0; 
                break;
            // filter carriage return because pressing enter mean "\n\r"
            } else if (input != '\r') {
                // preventing overflow
                if (index < 99) {
                    buffer[index] = input;
                    index++;
                } 
            }
        }
        vTaskDelayUntil(&xBaseTimeline, xPeriod);
    }
}

void vLedTask(void* pv) {
    pinMode(LED_PIN, OUTPUT);
    bool on = false;

    TickType_t xBaseTimeline = xTaskGetTickCount();
    TickType_t xPeriod;

    const int normalPeriod = 1000;
    const int warningPeriod = 500;
    const int criticalPeriod = 200;

    
    while(true) {
        // printing status and blinking led according to its speed
        if (globalTemperature <= 5) {
            //toggle led
            on = !on;
            digitalWrite(LED_PIN, on ? HIGH : LOW);
            // modify the period according to the globalTemperature
            xPeriod = pdMS_TO_TICKS(normalPeriod);
            Serial.printf("[NORMAL] Temperature=%d C | LED interval=%d ms\n", globalTemperature, normalPeriod);
        } else if (globalTemperature > 5 && globalTemperature < 15) {
            on = !on;
            digitalWrite(LED_PIN, on ? HIGH : LOW);

            xPeriod = pdMS_TO_TICKS(warningPeriod);
            Serial.printf("[Warning] Temperature=%d C | LED interval=%d ms\n", globalTemperature, warningPeriod);
        } else if (globalTemperature >= 15) {
            on = !on;
            digitalWrite(LED_PIN, on ? HIGH : LOW);

            xPeriod = pdMS_TO_TICKS(criticalPeriod);
            Serial.printf("[CRITICAL] Temperature=%d C | LED interval=%d ms\n", globalTemperature, criticalPeriod);
        }
        vTaskDelayUntil(&xBaseTimeline, xPeriod);
    }
}  

void setup() {
    Serial.begin(115200);
    delay(100);

    const UBaseType_t PRIO_SERIAL = 2;
    const UBaseType_t PRIO_LED = 1;

    const uint32_t STACK_WORDS = 2048;

    xTaskCreatePinnedToCore(vSerialTask, "SerialTask", STACK_WORDS, NULL, PRIO_SERIAL, NULL, 1);
    xTaskCreatePinnedToCore(vLedTask, "LedTask", STACK_WORDS, NULL, PRIO_LED, NULL, 1);
}

void loop() {
    vTaskDelete(NULL);
}
```

---

### 2. Pengaruh Prioritas Task <span style="color:red;">(10 Poin)</span>

Jika prioritas `LedTask` dibuat lebih tinggi dibandingkan `SerialTask`, apa yang akan terjadi pada sistem?

Dari pengamatan user baik dari led maupun serial monitor tidak ada yang berubah. 
Dari sisi scheduler jika timer delay `LedTask` habis saat SerialTask sedang berjalan, scheduler akan menghentikan eksekusi `SerialTask` dan akan mengedipkan LED. 


---

### 3. `vTaskDelay()` vs `vTaskDelayUntil()` <span style="color:red;">(20 Poin)</span>

Dalam FreeRTOS, delay dapat dilakukan menggunakan beberapa metode, antara lain:

```cpp
vTaskDelay()
```

dan

```cpp
vTaskDelayUntil()
```

Apa perbedaan perilaku keduanya apabila digunakan pada `LedTask` dalam sistem cold storage ini?

`vTaskDelay` akan menidurkan task setelah mengeksekusi task tersebut dan membangunkan task tersebut selama periode delay yang telah ditentukan, secara matematis dijelaskan sebagai berikut `T_period = T_execution + T_delay`. 
Sedangkan `vTaskDelayUntil` akan mengeksekusi dan menidurkan task selama di dalam periode yang telah ditentukan yang secara matematis dijelaskan sebagai berikut `T_sleep = T_period - T_exec`

Akibatnya `LedTask` yang menggunakan `vTaskDelay` lama-kelamaan akan drifting dari periode atau interval di mana `LedTask` itu dieksekusi karena akumulasi dari periode LED ketika dieksekusi yang menyebabkan LED blinking lebih lama. `vTaskDelayUntil` tidak akan menyebabkan drifting karena eksekusi dan juga waktu sleep dari task masuk ke dalam periode yang telah ditentukan dari awal.

---

### 4. Penentuan Prioritas <span style="color:red;">(20 Poin)</span>

Menurut kalian, pada sistem cold storage ini, task mana yang sebaiknya memiliki prioritas lebih tinggi:

```text
LedTask
```

atau

```text
SerialTask
```
`SerialTask` harusnya lebih tinggi karena dia adalah secara hipotetis merupakan alat peraba atau alat untuk sensing suatu sistem, jika alat peraba itu memiliki delay otomatis LED atau reaksinya juga akan mengalami delay untuk meng-update kecepatan blinking-nya (bukan eksekusinya) dan karena LED blinking memiliki waktu eksekusi yang lebih cepat dibandingkan dengan `SerialTask` maka tidak akan berpengaruh apapun terhadap LED-nya dari prespektif scheduling. 

---