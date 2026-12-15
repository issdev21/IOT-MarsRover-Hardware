---
title: CS2_IOT10_QaisIsmail_2406487090

---

# CS2 Modul 10 - Mesh
```text
Nama : Qais Ismail
NPM : 2406487090

Group A19:

1. Michael Christian - 2406348944
2. Qais Ismail - 2406487090
3. Joshua Ricardo Riangkamang - 24063463946 
```

---

## Tujuan Praktikum

Pada CS2 ini, kita melanjutkan jaringan mesh dari CS1 dengan menambahkan **Intermediate Node**. Node ini akan berperan sebagai perantara antara *Leaf Node* dan *Root Node*. Data yang diterima dari Leaf Node (suhu & kelembaban) akan diproses terlebih dahulu sebelum dikirim ke Root Node.

**Modifikasi utama:**
- Data dari Leaf node dikirimkan ke Intermediate node terlebih dahulu. Tidak harus pakai DHT.
- Data suhu (°C) dari Leaf Node dikonversi menjadi suhu (°F) pada Intermediate Node.
- Intermediate Node lalu meneruskan data hasil konversi ke Root Node agar ditampilkan di dashboard.

---


## Rumus Konversi

Rumus untuk mengubah suhu dari Celsius (°C) ke Fahrenheit (°F) adalah:

$$°F = (°C \times \frac{9}{5}) + 32$$

---



## Bagian 1: Kode Intermediate Node & Implementasi Task Scheduling <span style="color:red;">(60 Poin)</span>

Buatlah program untuk **Intermediate Node** pada ESP32. Program ini harus memiliki logika untuk melakukan tugas-tugas berikut:
1.  **Inisialisasi Mesh:** Bergabung ke jaringan mesh dengan `PREFIX` dan `PASSWORD` yang sama dengan node lainnya.
2.  **Menerima Pesan:** Gunakan fungsi `receivedCallback` untuk menangkap data yang dikirim oleh Leaf Node. 
3.  **Parsing Data:** parsing data pesan yang diterima (contoh: `"Leaf1,28.5,65.0"`) untuk mendapatkan nilai suhu dalam Celsius dan kelembaban.
4.  **Konversi Suhu:** Terapkan rumus konversi untuk mengubah suhu dari Celsius menjadi Fahrenheit.
5.  **Membuat Pesan Baru:** Susun pesan baru dengan format `"Intermediate1,SUHU_F,KELEMBABAN"`.
6.  **Mengirim Pesan:** Kirim pesan baru tersebut ke seluruh jaringan mesh menggunakan `mesh.sendBroadcast()`. Jika pengiriman berhasil maka nyalakan LED built in dari ESP32 sebanyak 2 kali.

Tambahkan Task Scheduling untuk pengiriman data dan penyalaan LED built in nya pada Intermediate Node. Gunakan priority task (pengiriman data lebih tinggi daripada LED).

```cpp
#include <Arduino.h>
#include <painlessMesh.h>

// --- Konfigurasi ---
#define MESH_PREFIX "grup19"     // Ubah
#define MESH_PASSWORD "qois1234"     // Ubah
#define MESH_PORT 5555           

// TUGAS 1: Ganti angka saja pada node ini jika kalian pakai lebih dari 1 node
#define NODE_ID "Intermediate1"

painlessMesh mesh;
QueueHandle_t LEDTrigger, processingQueue;

void receivedCallback(uint32_t from, String &msg)
{
    Serial.printf("Pesan diterima dari node %u: %s\n", from, msg.c_str());

    // Sinyalin task sending
    std::string *sendMsg = new std::string(msg.c_str());
    xQueueSend(processingQueue, &sendMsg, portMAX_DELAY);

    // Sinyalin task blinking
    bool signalLED = true;
    xQueueSend(LEDTrigger, &signalLED, portMAX_DELAY);
}

void ProcessingTask(void*) {
  std::string *receivedMessage;
  while (1) {
    if (xQueueReceive(processingQueue, &receivedMessage, portMAX_DELAY) == pdTRUE) {
      float temperature, humidity;
      char nodeName[100];
      
      // Parsing data
      sscanf(receivedMessage->c_str(), "%99[^,],%f,%f", nodeName, &temperature, &humidity);

      delete receivedMessage; // Free memory yang dibuat buat message (string shi)
  
      float temperatureFahrenheit = (temperature * 9.0 / 5.0) + 32.0; // Konversi
      
      // Tugas 2: Buat msg dengan format NODE_ID,TEMPERATUR_FAHRENHEIT,KELEMBAPAN
      String msg = String(NODE_ID) + ", " + String(temperatureFahrenheit, 2) + ", " + String(humidity, 2);

      // Tugas 3: Kirimkan kembali message dengan sendBroadcast()
      mesh.sendBroadcast(msg);
  
      vTaskDelay(100);
    }
  }
}

void BlinkTask(void*) {
  bool signalReceived = false;
  while (1) {
    if (xQueueReceive(LEDTrigger, &signalReceived, portMAX_DELAY) == pdTRUE) {
      // Blink kalo dikasih sinyal
      for (int i = 0; i < 2; i++) {
        vTaskDelay(20);
        digitalWrite(LED_BUILTIN, HIGH);
        vTaskDelay(20);
        digitalWrite(LED_BUILTIN, LOW);
      }
    }
  }
}

void setup()
{
  Serial.begin(115200);
  pinMode(LED_BUILTIN, OUTPUT);

  LEDTrigger = xQueueCreate(10, sizeof(bool));
  processingQueue = xQueueCreate(10, sizeof(std::string *));

  mesh.setDebugMsgTypes(ERROR | STARTUP | CONNECTION);

  mesh.init(MESH_PREFIX, MESH_PASSWORD, MESH_PORT);
  mesh.onReceive(receivedCallback);

  xTaskCreate(ProcessingTask, "Processing Task", 4096, NULL, 2, NULL);
  xTaskCreate(BlinkTask, "LED Task", 4096, NULL, 1, NULL);
}

void loop()
{
  mesh.update();
}
```

---

## Bagian 2: Pengujian <span style="color:red;">(20 Poin)</span>

1.  **Upload kode** ke masing-masing board:
    * Root Node (ESP32)
    * Leaf Node (ESP32)
    * Intermediate Node (ESP32)
2.  **Jalankan server Flask** di laptop Anda dengan membuka terminal pada direktori proyek dan menjalankan perintah `python app.py`.
3.  Hubungkan laptop ke jaringan Wi-Fi yang dibuat oleh Root Node.
4.  Buka browser dan akses alamat `http://localhost:5000` atau `http://{IP_LAPTOP}:5000`.
5.  **Amati dashboard** dan pastikan alur data berjalan dengan benar:
    * **Leaf Node** → mengirim suhu dalam **°C**.
    * **Intermediate Node** → menerima, mengonversi ke **°F**, lalu mengirim ulang.
    * **Root Node & Flask** → menampilkan data dari Intermediate Node (suhu dalam °F).

---

## Bagian 3 : Tampilan Dashboard (Simulasi Leaf vs. Intermediate) <span style="color:red;">(20 Poin)</span>

Dashboard baru akan menampilkan data dari Intermediate Node :

1.  **Tanpa Intermediate Node (Seperti CS1):** Dashboard akan menampilkan data suhu langsung dari Leaf Node dalam Celsius.
    * `Node ID: Leaf1`
    * `Suhu: 28.50 °C`
    * `Kelembaban: 65.00 %`

2.  **Dengan Intermediate Node (Tugas CS2):** Dashboard menampilkan data yang telah diproses oleh Intermediate Node. Suhu kini dalam Fahrenheit.
    * `Node ID: Intermediate1`
    * `Suhu: 83.30 °F` *(hasil konversi dari 28.50 °C)*
    * `Kelembaban: 65.00 %`

## Screenshot 
![Cuplikan layar 2026-11-25 111354](https://hackmd.io/_uploads/ryrSQJEJXl.png)
