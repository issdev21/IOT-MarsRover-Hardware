---
title: TP_IOT7_QaisIsmail_2406487090

---

# TP Modul 7 - MQTT, HTTP, WiFi

> Pembuat Soal: **RE**

```
Nama    : Qais Ismail
NPM     : 2406487090
```

---

## Part 1 - Teori (60 Poin)

### 1. Berikan perbandingan antara arsitektur request-response dan arsitektur publish-subscribe dalam konteks sistem IoT! <span style="color:red;">(10 Poin)</span>

---

Arsitektur request-response dan publish-subscribe memiliki perbedaan dalam cara data dialirkan pada sistem IoT. Pada arsitektur request-response, komunikasi terjadi secara langsung dan tightly coupled antara klien dan server. Klien harus mengetahui alamat server secara spesifik dan mengirimkan request, lalu menunggu hingga server selesai memproses dan mengembalikan respons jawaban. Pendekatan ini kurang cocok untuk perangkat IoT yang hemat daya karena klien harus sering melakukan polling atau pengecekan berkala yang membuang bandwidth dan baterai hanya untuk mencari tahu apakah ada data baru.

Sebaliknya, arsitektur publish-subscribe memisahkan pengirim dan penerima melalui perantara pesan bernama broker. Perangkat pengirim yang bertindak sebagai publisher hanya perlu mempublikasikan data ke suatu topik tertentu tanpa perlu tahu siapa yang menerima, sedangkan perangkat penerima atau subscriber akan mendapatkan data secara otomatis begitu ada pesan baru pada topik yang diikutinya. Pola publish-subscribe ini jauh lebih efisien untuk IoT karena sifatnya yang asinkron atau tidak memblokir proses lain, menggunakan ukuran paket yang jauh lebih ringan, serta sangat mudah mendistribusikan data ke banyak perangkat sekaligus tanpa membebani microcontroller.

### Referensi:

- [1]GeeksforGeeks, ‘Communication Models in IoT (Internet of Things )’, GeeksforGeeks. Accessed: Oct. 29, 2026. [Online]. Available: https://www.geeksforgeeks.org/computer-science-fundamentals/communication-models-in-iot-internet-of-things/
- [2]GeeksforGeeks, ‘What Is Pub/Sub Architecture?’, GeeksforGeeks. Accessed: Oct. 29, 2026. [Online]. Available: https://www.geeksforgeeks.org/system-design/what-is-pub-sub/

---

### 2. Jelaskan cara melakukan parsing data dengan format JSON di ESP32! Analisis apa yang terjadi jika ESP32 menerima payload JSON yang sangat besar atau kompleks! <span style="color:red;">(10 Poin)</span>

> **Hint**: Library ArduinoJSON

---

Untuk melakukan parsing data JSON di ESP32, kita menggunakan library ArduinoJson. Langkah pertamanya adalah menyiapkan memori berupa dokumen JSON menggunakan objek JsonDocument. Setelah itu, string data atau payload yang diterima dari jaringan dimasukkan ke dalam fungsi deserializeJson bersama objek dokumen tersebut. Fungsi ini membaca string teks JSON dan memetakan struktur data ke memori ESP32. Jika proses deserialisasi berhasil tanpa error, nilai data di dalamnya dapat diakses langsung  berdasarkan nama key, misal doc["id"] atau doc["character"].

Jika ESP32 menerima payload JSON yang ukurannya sangat besar atau strukturnya terlalu kompleks dan bertingkat banyak, perangkat berisiko mengalami masalah memori. Apabila dokumen dialokasikan pada stack memory task FreeRTOS yang ukurannya terbatas, payload besar akan menyebabkan stack overflow yang akan men-trigger panic handler ESP32 sehingga microcontroller mengalami crash dan melakukan restart otomatis. Sedangkan jika dokumen dialokasikan pada heap memory, payload berukuran besar dapat menyebabkan heap RAM habis atau gagal karena fragmentasi memori, sehingga alokasi memori baru gagal dan fungsi deserializeJson menghasilkan error NoMemory. Selain itu, proses parsing struktur yang sulit membutuhkan waktu komputasi intensif pada CPU yang dapat memicu Watchdog Timer untuk mereset ESP32 karena proses tersebut memblokir job sistem terlalu lama.

### Referensi:

- [1]Wordpress, ‘ESP32: Parsing JSON’, techtutorialsx. Accessed: Oct. 29, 2026. [Online]. Available: https://techtutorialsx.wordpress.com/2017/04/26/esp32-parsing-json/
- [2]BenoitBlanchon, ‘Why Does My Device Crash or Reboot?’, ArduinoJson. Accessed: Oct. 29, 2026. [Online]. Available: https://arduinojson.org/v6/issues/crash-or-reboot/

---

### 3. Jelaskan apa itu 'Topic' dalam MQTT! Bagaimana struktur hierarkis 'Topic' yang dikombinasikan dengan *wildcard* dapat menyederhanakan logika program saat perangkat perlu merespons berbagai jenis data? <span style="color:red;">(10 Poin)</span>

---

Topic dalam protokol MQTT adalah string teks berbasis UTF-8 yang berfungsi sebagai saluran atau alamat logis untuk menyalurkan pesan. Pengirim pesan pada MQTT tidak mengirim data langsung ke alamat fisik perangkat lain, melainkan menaruhnya ke suatu topic di broker, dan broker akan meneruskan data tersebut ke semua perangkat yang berlangganan pada topic bersangkutan. Topic dirancang dengan struktur berjenjang seperti folder, seperti gedung/lantai2/ruang101/suhu.

Struktur hierarki yang dikombinasikan dengan wildcard dapat menyederhanakan logika pemrograman ketika perangkat perlu mengelola banyak jenis data. Wildcard adalah karakter khusus untuk menyaring beberapa tingkatan topic sekaligus saat berlangganan, terdiri dari tanda tambah untuk mencocokkan tepat satu tingkatan dan tanda hashtag untuk mencocokkan seluruh tingkatan di bawahnya (multi-level). Karnea fitur ini, program ESP32 tidak perlu membuat banyak fungsi langganan terpisah untuk setiap sensor di jaringan. Perangkat cukup melakukan satu kali subscribe, misalnya ke gedung/lantai2/+/suhu, lalu pada fungsi callback penerima pesan program hanya perlu memeriksa nama topic yang masuk untuk membedakan asal perangkatnya. Hal ini membuat logika kode jauh lebih ringkas, menghemat konsumsi memori, serta memudahkan penambahan perangkat baru tanpa perlu mengubah baris kode langganan yang sudah berjalan.

### Referensi:

- [1]OASIS, ‘MQTT Version 5.0’, docs.oasis-open.org. Accessed: Oct. 29, 2026. [Online]. Available: https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html
- [2]HiveMQ, ‘MQTT Essentials - All Core Concepts Explained’, www.hivemq.com. Accessed: Oct. 29, 2026. [Online]. Available: https://www.hivemq.com/mqtt/

---

### 4. Sebutkan dan jelaskan level QoS yang tersedia pada protokol MQTT! Jika kita ingin merancang sistem yang dapat memastikan data yang dikirim benar-benar sudah diterima dan diproses oleh sistem tujuan, level manakah yang harus kita pilih? Berikan alasannya! <span style="color:red;">(10 Poin)</span>

---

Terdapat tiga level Quality of Service (QoS) pada MQTT:
- QoS 0 (At most once): Message dikirim satu kali tanpa acknowledgement (fire and forget), sehingga ada risiko message hilang jika koneksi bermasalah.
- QoS 1 (At least once): Message dijamin terkirim minimal satu kali dengan balasan PUBACK, namun ada potensi duplicate message di sisi receiver jika ACK hilang di jaringan.
- QoS 2 (Exactly once): Message dijamin sampai tepat satu kali tanpa duplikasi melalui four-way handshake antara sender dan broker.

Level yang harus dipilih adalah QoS 2. Level ini memastikan data pasti sampai dan mencegah duplicate message pada sistem tujuan, sehingga instruksi krusial seperti aktuasi hardware atau logging transaksi tidak akan dieksekusi lebih dari satu kali.

### Referensi:

- [1]GeeksforGeeks, ‘Fundamental Features of MQTT’, GeeksforGeeks. Accessed: Oct. 29, 2026. [Online]. Available: https://www.geeksforgeeks.org/computer-networks/fundamental-features-of-mqtt/
- [2]AWS, ‘What Is MQTT? MQTT Explained - AWS’, Amazon Web Services, Inc. Accessed: Oct. 29, 2026. [Online]. Available: https://aws.amazon.com/what-is/mqtt/

---

### 5. Untuk melakukan komunikasi HTTPS dan MQTTS, ESP32 perlu memverifikasi identitas server. Jelaskan apa fungsi dari CA Certificate, cara mendapatkannya, dan cara menggunakan sertifikat tersebut untuk ESP32! <span style="color:red;">(10 Poin)</span>

---

CA Certificate (Certificate Authority Certificate) berfungsi memverifikasi keaslian public key dan domain server saat proses TLS handshake, sehingga mencegah serangan Man-in-the-Middle (MITM) berupa eavesdropping atau impersonation oleh server palsu.

Cara mendapatkannya adalah dengan mengekspor Root Certificate server langsung dari browser (klik icon gembok pada URL address bar lalu simpan certificate sebagai file .pem atau .crt), atau mengunduh Root CA resmi dari provider terkait seperti Let's Encrypt atau Google Trust Services.

Cara menggunakannya pada ESP32 adalah dengan mendefinisikan string sertifikat PEM tersebut di flash memory menggunakan PROGMEM, kemudian memanggil method setCACert() pada instance WiFiClientSecure sebelum melakukan request HTTPS via HTTPClient atau koneksi MQTTS via PubSubClient.

### Referensi:

- [1]Cloudflare, ‘What Is an SSL Certificate? | How to Get a Free SSL Certificate | Cloudflare’, Cloudflare. Accessed: Oct. 29, 2026. [Online]. Available: https://www.cloudflare.com/learning/ssl/what-is-an-ssl-certificate/
- [2]GeeksforGeeks, ‘What Are Digital Certificates?’, GeeksforGeeks. Accessed: Oct. 29, 2026. [Online]. Available: https://www.geeksforgeeks.org/computer-networks/what-are-digital-certificates/

---

### 6. Selain HTTP dan MQTT, terdapat protokol lain yang dirancang untuk IoT. Sebutkan dan jelaskan minimal 2 protokol lain yang biasa digunakan dalam IoT! <span style="color:red;">(10 Poin)</span>

---

Dua protokol IoT lain yang umum digunakan adalah:
- CoAP (Constrained Application Protocol): Protokol application layer berbasis request-response yang berjalan di atas transport UDP. CoAP menggunakan format binary header yang sangat kecil sehingga hemat bandwidth dan power, sangat ideal untuk constrained devices.
- AMQP (Advanced Message Queuing Protocol): Protokol application layer berbasis TCP yang berfokus pada message queuing, routing fleksibel melalui exchange dan queues, serta reliability tinggi untuk integrasi device IoT dengan backend cloud industri.

### Referensi:

- [1]S. Robinson, ‘Common Application Layer Protocols in IoT Explained’, TechTarget. Accessed: Oct. 29, 2026. [Online]. Available: https://www.techtarget.com/news/Common-application-layer-protocols-in-IoT-explained/871731/
- [2]GeeksforGeeks, ‘Session Layer Messaging Protocols in IoT’, GeeksforGeeks. Accessed: Oct. 29, 2026. [Online]. Available: https://www.geeksforgeeks.org/computer-networks/session-layer-messaging-protocols-in-iot/

---

## Part 2 - Praktik (40 Poin)

### 6. Buatlah sebuah program yang dapat menjalankan MQTTS dan HTTPS di ESP32!

#### Ketentuan Program:

- Terdapat 3 buah task, yaitu `vSerialTask`, `vHTTPSTask`, `vMQTTSTask`
- Priority untuk tiap task tentukan sendiri
- Kriteria `vSerialTask`:
  - Menerima input dari Serial monitor
    - Format input yang valid adalah `GET {angka}` (angka yang valid adalah 1 - 50)
  - Melakukan delay 1000ms di akhir task
- Kriteria `vHTTPSTask` :
  - Wajib menggunakan **HTTPS** connection, tidak boleh HTTP
  - Melakukan **GET** request ke `https://happy-end.onrender.com/api/logs/{id}` dengan ID adalah angka yang diinput oleh user.
    - Format output mengikuti contoh dibawah:
      ```json
      {
         "id": 12,
         "character": "Student A",
         "dialog": "Life isn't fair at all. Nothing at all is equal."
      }
      ```
  - **GET** request hanya dilakukan ketika ada input dari user
- Kriteria `vMQTTSTask`:
  - Wajib menggunakan **MQTTS** connection, tidak boleh MQTT
  - Akan mempublish sebuah **message** ke topic `Modul7/TP/logs` berdasarkan hasil dari **GET** request
    - Format messagenya adalah `{character} said to herself, [{dialog}].`
    - Contoh message:
      `Student A said to herself, [Life isn't fair at all. Nothing at all is equal.]`
  - Subscribe ke topic `Modul7/TP/logs`
    - Jika menerima message dari topic tersebut cukup print saja ke serial monitor dengan format `[MQTT Subscribe] {message}`.
  - MQTT broker yang kalian gunakan bebas.

---

#### Kode Program <span style="color:red;">[20 Poin]</span>

```cpp
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>

const char* ssid = "Redmi Note 13";
const char* password = "issm2115";

const char* mqtt_server = "broker.hivemq.com";
const int mqtt_port = 8883;
const char* mqtt_topic = "Modul7/TP/logs";

struct DialogData {
  char character[32];
  char dialog[256];
};

QueueHandle_t xHttpQueue;
QueueHandle_t xMqttQueue;

WiFiClientSecure mqttWifiClient;
PubSubClient mqttClient(mqttWifiClient);

void mqttCallback(char* topic, byte* payload, unsigned int length) {
  String message = "";
  for (unsigned int i = 0; i < length; i++) {
    message += (char)payload[i];
  }
  Serial.printf("[MQTT Subscribe] %s\n", message.c_str());
}

void reconnectMqtt() {
  while (!mqttClient.connected()) {
    String clientId = "ESP32Client-" + String(random(0xffff), HEX);
    if (mqttClient.connect(clientId.c_str())) {
      mqttClient.subscribe(mqtt_topic);
    } else {
      vTaskDelay(pdMS_TO_TICKS(5000));
    }
  }
}

void vSerialTask(void* pvParameters) {
  for (;;) {
    if (Serial.available() > 0) {
      String input = Serial.readStringUntil('\n');
      input.trim();

      if (input.length() > 0) {
        String numStr = "";
        if (input.startsWith("GET ") || input.startsWith("get ")) {
          numStr = input.substring(4);
          numStr.trim();
        } else {
          numStr = input;
        }

        bool isNumeric = (numStr.length() > 0);
        for (size_t i = 0; i < numStr.length(); i++) {
          if (!isDigit(numStr[i])) {
            isNumeric = false;
            break;
          }
        }

        if (isNumeric) {
          int id = numStr.toInt();
          if (id >= 1 && id <= 50) {
            xQueueSend(xHttpQueue, &id, portMAX_DELAY);
          } else {
            Serial.printf("[Serial] Error: ID %d di luar rentang valid (1 - 50)!\n", id);
          }
        } else {
          Serial.printf("[Serial] Error: Input '%s' tidak valid! Format: GET {angka} (1 - 50)\n", input.c_str());
        }
      }
    }
    vTaskDelay(pdMS_TO_TICKS(1000));
  }
}

void vHTTPSTask(void* pvParameters) {
  WiFiClientSecure httpsClient;
  httpsClient.setInsecure();

  for (;;) {
    int id = 0;
    if (xQueueReceive(xHttpQueue, &id, portMAX_DELAY) == pdPASS) {
      HTTPClient http;
      String url = "https://happy-end.onrender.com/api/logs/" + String(id);

      if (http.begin(httpsClient, url)) {
        int httpCode = http.GET();
        if (httpCode == HTTP_CODE_OK) {
          String payload = http.getString();
          JsonDocument doc;
          DeserializationError error = deserializeJson(doc, payload);

          if (!error) {
            int resId = doc["id"];
            const char* character = doc["character"];
            const char* dialog = doc["dialog"];

            Serial.println("{");
            Serial.printf("   \"id\": %d,\n", resId);
            Serial.printf("   \"character\": \"%s\",\n", character);
            Serial.printf("   \"dialog\": \"%s\"\n", dialog);
            Serial.println("}");

            DialogData data;
            strncpy(data.character, character, sizeof(data.character) - 1);
            data.character[sizeof(data.character) - 1] = '\0';
            strncpy(data.dialog, dialog, sizeof(data.dialog) - 1);
            data.dialog[sizeof(data.dialog) - 1] = '\0';

            xQueueSend(xMqttQueue, &data, portMAX_DELAY);
          }
        }
        http.end();
      }
    }
  }
}

void vMQTTSTask(void* pvParameters) {
  mqttWifiClient.setInsecure();
  mqttClient.setServer(mqtt_server, mqtt_port);
  mqttClient.setCallback(mqttCallback);
  mqttClient.setBufferSize(512);

  for (;;) {
    if (WiFi.status() == WL_CONNECTED) {
      if (!mqttClient.connected()) {
        reconnectMqtt();
      }
      mqttClient.loop();

      DialogData data;
      if (xQueueReceive(xMqttQueue, &data, pdMS_TO_TICKS(50)) == pdPASS) {
        char message[384];
        snprintf(message, sizeof(message), "%s said to herself, [%s]", data.character, data.dialog);
        Serial.printf("[MQTT Publish] %s\n", message);
        mqttClient.publish(mqtt_topic, message);
      }
    }
    vTaskDelay(pdMS_TO_TICKS(50));
  }
}

void setup() {
  Serial.begin(115200);

  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi connected!");
  Serial.print("IP Address: ");
  Serial.println(WiFi.localIP());

  xHttpQueue = xQueueCreate(5, sizeof(int));
  xMqttQueue = xQueueCreate(5, sizeof(DialogData));

  xTaskCreate(vSerialTask, "vSerialTask", 4096, NULL, 1, NULL);
  xTaskCreate(vHTTPSTask, "vHTTPSTask", 8192, NULL, 2, NULL);
  xTaskCreate(vMQTTSTask, "vMQTTSTask", 8192, NULL, 2, NULL);
}

void loop() {
  vTaskDelete(NULL);
}
```

---

#### Screenshot Output <span style="color:red;">[20 Poin]</span>

| Input | Hasil Get Request | Hasil MQTT Publish |
| :---: | :---------------: | :----------------: |
| 5 |![image](https://hackmd.io/_uploads/HyRO8l-azl.png) |![image](https://hackmd.io/_uploads/ByOYUx-aGg.png)|
| 99 | ![image](https://hackmd.io/_uploads/ByyS_g-pGx.png) | ![Uploading file..._gj94lyt23]()|
| AIA | ![image](https://hackmd.io/_uploads/ryqD_eW6zx.png)| ![Replace Me]() |
| -67 | ![image](https://hackmd.io/_uploads/HyBFOl-aze.png) | ![Replace Me]() |
| 042 | ![image](https://hackmd.io/_uploads/S1WsdxbaMx.png)| ![image](https://hackmd.io/_uploads/S1Q2OgZ6Gl.png)|

---

### Bonus: Baca dialog dari awal (`id: 1`) sampai akhir (`id: 50`). Identifikasi siapakah Student A dan Student B? <span style="color:lime;">(+5 Poin)</span>

---