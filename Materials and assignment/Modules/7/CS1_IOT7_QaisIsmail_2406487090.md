---
title: 'CS1 Modul 7 - MQTT, HTTP, WiFi'

---

# CS1 Modul 7 - MQTT, HTTP, WiFi

> Pembuat Soal: **RE**

```
Nama   : Qais Ismail
NPM    : 2406487090
```

---

## ○ thinking...

![Limoges](https://hackmd.io/_uploads/BJGjbEgpMx.png)

Enam bulan berlalu sejak kamu masuk ke bunker elit global. Bulan ini, rencana elit global mencapai puncaknya. Para elit tua bangka itu ingin meng-*upload* kesadaran mereka ke Data Center agar mereka bisa hidup abadi di dalamnya sambil mengatur tatanan dunia dari dalam sistem. Sebagai anak IT, kamu dipercaya untuk memastikan proses tersebut berhasil. Jika tidak, kamu akan langsung dieksekusi mati.

Singkat cerita, proses *upload* berhasil. Setelah itu kamu dapat kabar burung:

> "Orang-orang di luar bunker berhasil mengaktifkan kembali infrastruktur internet yang sebelumnya rusak total. Mereka sedang menghimpun kekuatan baru."

Mendengar hal tersebut, kamu mendapat harapan baru. Bermodalkan pengetahuanmu soal infrastruktur jaringan dalam bunker, kamu pun berhasil membuat "tunnel" yang menghubungkan kedua dunia. Selanjutnya, tinggal buat platform untuk bekerja sama dengan orang luar bunker.

> "Sistem haram ini harus dihancurkan sampai ke akar-akarnya," ucapmu dalam hati.

---

## Ketentuan Sistem

Kamu memutuskan untuk mengembangkan papan pesan berbasis terminal IoT. Setiap perangkat ESP32 berfungsi sebagai terminal memungkinkan semua orang, baik di dalam maupun di luar bunker, untuk login, membaca pesan terbaru, dan mengirim pesan mereka sendiri. 

ESP32 kamu harus dapat :
- **Login** ke server untuk mendapatkan token akses
- **Mengambil** daftar pesan yang ada (hanya jika sudah login)
- **Mengirim** pesan ke papan (hanya jika sudah login)
- **Menerima** notifikasi real-time setiap kali ada pesan

---

### Hardware

- ESP32

---

### Must Know

**HTTP Server:**
- `URL`: http://espchan.digilabui.cloud:8000
- `POST /login`: 
  - Request Body: {"user": "`INPUT USER`"}
  - Successful Response: {"token": "`SOMETHING THAT THE SERVER WILL GIVE`"}
- `GET /posts`:  
  - Headers: "Authorization: Bearer `TOKEN HASIL LOGIN`"
  - Successful Response: [{"user": "bryan", "message": "Trus kita pitching ke pertamina"}, ...]
- `POST /posts`:
  - Headers: "Authorization: Bearer `TOKEN HASIL LOGIN`"
  - Request Body: {"message": "`INPUT USER`"}
  - Successful Response: {"status":"Message posted"}

**MQTT Broker:**
- `URL`: mqtt.digilabui.cloud
- `Topic`: 'ESPChan/board'

---

### Guide <span style=color:red;>(50 Poin)</span>

**[10 point]**
- Building Block 1: Buatlah function `void performLogin(const char* npm)` yang akan melakukan:
  - Membuat HTTP client dengan Endpoint untuk login
  - Buatlah objek json untuk dikirim ke server sesuai ketentuan diatas
  - Lakukan POST request
  - Cek apakah request berhasil
    - Jika berhasil, simpan token hasil dari post request pada sebuah variabel global
    - Jika gagal, print error yang terjadi pada terminal

**[10 point]**
- Building block 2: Buatlah function `void getPosts()` yang akan melakukan:
  - Melakukan check apabila ESP32 sudah memiliki token
    - Jika ada, lanjut ke step berikutnya
    - Jika tidak ada, suruh user lakukan login
  - Membuat HTTP client dengan Endpoint untuk mendapatkan posts
  - Lakukan GET request
  - Cek apakah request berhasil
    - Jika berhasil, tampilkan semua pesan pada terminal
    - Jika gagal, print error yang terjadi pada terminal

**[10 point]**
- Building block 3: Buatlah function `void sendPost(String message)` yang akan melakukan:
  - Melakukan check apabila ESP32 sudah memiliki token
    - Jika ada, lanjut ke step berikutnya
    - Jika tidak ada, suruh user lakukan login
  -  Membuat HTTP client dengan Endpoint untuk mengirim posts
  -  Membuat objek JSOn untuk dikirim ke server sesuai ketentuan di atas
  -  Lakukan POST request
  -  Cek apakh request berhasil
     -  Jika berhasil, print hasil respons dari server pada terminal
     -  Jika gagal, print error pada terminal

**[10 point]**
- Building block 4: Buatlah sebuah task `void vMQTTClientTask(void* pvParameters)` yang akan melakukan:
  - Membangun koneksi dengan broker
  - Mensubscribe topic `ESPChan/board`
  - Cek koneksi MQTT
    - Jika terputus, reconnect
    - Jika terhubung, jalankan mqttClient.loop()
  - Lakukan delay
  - Ulangi ke langkah 3

**[10 point]**
- Build block 5: Implementasikan sebuah mqtt callback yang akan melakukan:
  - Memprint pesan yang masuk

---

### Assemble <span style=color:red;>(30 Poin)</span>

**[15 point]**
- Buatlah Sebuah Task `void vHandleUserTask(void* pvParameters)` yang akan:
  - Membaca input dari serial monitor
  - Memparsing input - input untuk melakukan fungsi yang telah kita buat diatas:
    - login `SOMETHING`: memanggil fungsi `performLogin()` dengan parameter berupa string yang diberikan oleh user
    - get : memanggil fungsi `getPosts()`
    - post `SOMETHING`: memanggil fungsi `sendPost()` dengan parameter berupa string yang diberikan oleh user
    - Selain ketiga bentuk input tersebut, berikan feedback bahwa command tidak dikenal
  - Lakukan delay
  - Ulangi ke langkah 1

**[15 point]**
- Lengkapi `void setup()` agar program dapat berjalan dengan baik 

---

### Kode 
```cpp
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <PubSubClient.h>

static const char* WIFI_SSID = "SSID_WIFI_KAMU";
static const char* WIFI_PASS = "PASSWORD_WIFI_KAMU";
static const char* API_BASE  = "http://espchan.digilabui.cloud:8000";
static const char* MQTT_HOST = "mqtt.digilabui.cloud";
static const uint16_t MQTT_PORT = 1883;
static const char* MQTT_TOPIC = "ESPChan/board";
static const uint32_t HTTP_TIMEOUT_MS = 10000;

String authToken;
String authUser;
SemaphoreHandle_t serialLock = nullptr;

WiFiClient netClient;
PubSubClient mqttClient(netClient);

void printLine(const String& text) {
  if (serialLock != nullptr) xSemaphoreTake(serialLock, portMAX_DELAY);
  Serial.println(text);
  if (serialLock != nullptr) xSemaphoreGive(serialLock);
}

void performLogin(const char* npm) {
  if (WiFi.status() != WL_CONNECTED) {
    printLine("[LOGIN] WiFi belum terhubung, login dibatalkan");
    return;
  }

  HTTPClient http;
  String url = String(API_BASE) + "/login";
  if (!http.begin(url)) {
    printLine("[LOGIN] gagal membuka koneksi ke " + url);
    return;
  }
  http.addHeader("Content-Type", "application/json");
  http.setTimeout(HTTP_TIMEOUT_MS);

  JsonDocument req;
  req["user"] = npm;
  String body;
  serializeJson(req, body);

  int code = http.POST(body);
  if (code == 200) {
    String response = http.getString();
    JsonDocument res;
    DeserializationError err = deserializeJson(res, response);
    if (err) {
      printLine("[LOGIN] respons bukan JSON valid: " + String(err.c_str()));
    } else {
      const char* token = res["token"] | "";
      if (strlen(token) == 0) {
        printLine("[LOGIN] respons tidak berisi token: " + response);
      } else {
        authToken = String(token);
        authUser = String(npm);
        printLine("[LOGIN] berhasil, token " + String(authToken.length()) +
                  " karakter disimpan di RAM");
      }
    }
  } else {
    printLine("[LOGIN] gagal, HTTP " + String(code) + " : " + http.getString());
  }
  http.end();
}

void getPosts() {
  if (authToken.length() == 0) {
    printLine("[GET] belum login, jalankan dulu: login \"NPM\"");
    return;
  }

  HTTPClient http;
  String url = String(API_BASE) + "/posts";
  if (!http.begin(url)) {
    printLine("[GET] gagal membuka koneksi ke " + url);
    return;
  }
  http.addHeader("Authorization", "Bearer " + authToken);
  http.setTimeout(HTTP_TIMEOUT_MS);

  int code = http.GET();
  if (code == 200) {
    String response = http.getString();
    JsonDocument doc;
    DeserializationError err = deserializeJson(doc, response);
    if (err) {
      printLine("[GET] respons bukan JSON valid: " + String(err.c_str()));
    } else if (!doc.is<JsonArray>()) {
      printLine("[GET] format respons tak terduga: " + response);
    } else {
      JsonArray posts = doc.as<JsonArray>();
      printLine("[GET] " + String(posts.size()) + " pesan di papan:");
      int nomor = 1;
      for (JsonObject post : posts) {
        String user = post["user"] | "?";
        String message = post["message"] | "";
        printLine("  " + String(nomor) + ". " + user + ": " + message);
        nomor++;
      }
    }
  } else if (code == 401 || code == 403) {
    authToken = "";
    authUser = "";
    printLine("[GET] token ditolak server (HTTP " + String(code) +
              "), sesi habis, silakan login ulang");
  } else {
    printLine("[GET] gagal, HTTP " + String(code) + " : " + http.getString());
  }
  http.end();
}

void sendPost(String message) {
  if (authToken.length() == 0) {
    printLine("[POST] belum login, jalankan dulu: login \"NPM\"");
    return;
  }
  if (message.length() == 0) {
    printLine("[POST] pesan kosong, pakai: post <pesan>");
    return;
  }

  HTTPClient http;
  String url = String(API_BASE) + "/posts";
  if (!http.begin(url)) {
    printLine("[POST] gagal membuka koneksi ke " + url);
    return;
  }
  http.addHeader("Content-Type", "application/json");
  http.addHeader("Authorization", "Bearer " + authToken);
  http.setTimeout(HTTP_TIMEOUT_MS);

  JsonDocument req;
  req["message"] = message;
  String body;
  serializeJson(req, body);

  int code = http.POST(body);
  if (code == 200 || code == 201) {
    printLine("[POST] " + http.getString());
  } else if (code == 401 || code == 403) {
    authToken = "";
    authUser = "";
    printLine("[POST] token ditolak server (HTTP " + String(code) +
              "), sesi habis, silakan login ulang");
  } else {
    printLine("[POST] gagal, HTTP " + String(code) + " : " + http.getString());
  }
  http.end();
}

void mqttCallback(char* topic, byte* payload, unsigned int length) {
  String message;
  message.reserve(length + 1);
  for (unsigned int i = 0; i < length; i++) {
    message += (char)payload[i];
  }
  printLine("[MQTT] " + String(topic) + " -> " + message);
}

void vMQTTClientTask(void* pvParameters) {
  (void)pvParameters;
  mqttClient.setServer(MQTT_HOST, MQTT_PORT);
  mqttClient.setCallback(mqttCallback);
  mqttClient.setKeepAlive(15);
  mqttClient.setBufferSize(1024);

  for (;;) {
    if (WiFi.status() != WL_CONNECTED) {
      printLine("[MQTT] WiFi belum tersambung, menunggu");
      vTaskDelay(pdMS_TO_TICKS(2000));
      continue;
    }

    if (!mqttClient.connected()) {
      String clientId = "espchan-" + String((uint32_t)ESP.getEfuseMac(), HEX);
      printLine("[MQTT] menghubungi " + String(MQTT_HOST) + "...");
      if (!mqttClient.connect(clientId.c_str())) {
        printLine("[MQTT] gagal konek, state " + String(mqttClient.state()) +
                  ", coba lagi 3 detik");
        vTaskDelay(pdMS_TO_TICKS(3000));
        continue;
      }
      printLine("[MQTT] terhubung, subscribe " + String(MQTT_TOPIC));
      mqttClient.subscribe(MQTT_TOPIC, 1);
    }

    mqttClient.loop();
    vTaskDelay(pdMS_TO_TICKS(100));
  }
}

void vHandleUserTask(void* pvParameters) {
  (void)pvParameters;
  String line;
  line.reserve(256);
  printLine("[CMD] siap, perintah: login \"NPM\" | get | post <pesan>");

  for (;;) {
    while (Serial.available() > 0) {
      char c = (char)Serial.read();
      if (c == '\r') {
        continue;
      }
      if (c == '\n') {
        line.trim();
        if (line.length() > 0) {
          if (line == "get") {
            getPosts();
          } else if (line.startsWith("login ")) {
            performLogin(line.substring(6).c_str());
          } else if (line.startsWith("post ")) {
            sendPost(line.substring(5));
          } else {
            printLine("[CMD] perintah tidak dikenal: " + line);
          }
        }
        line = "";
      } else if (line.length() < 200) {
        line += c;
      }
    }
    vTaskDelay(pdMS_TO_TICKS(20));
  }
}

void setup() {
  Serial.begin(115200);
  delay(300);
  serialLock = xSemaphoreCreateMutex();

  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  printLine("[WIFI] menyambung ke " + String(WIFI_SSID));

  uint32_t mulai = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - mulai < 20000) {
    delay(300);
    Serial.print(".");
  }
  Serial.println();

  if (WiFi.status() == WL_CONNECTED) {
    printLine("[WIFI] terhubung, IP " + WiFi.localIP().toString());
  } else {
    printLine("[WIFI] gagal dalam 20 detik, task tetap jalan dan mencoba lagi");
  }

  xTaskCreatePinnedToCore(vMQTTClientTask, "mqtt", 6144, nullptr, 1, nullptr, 0);
  xTaskCreatePinnedToCore(vHandleUserTask, "user", 8192, nullptr, 2, nullptr, 1);
}

void loop() {
  vTaskDelay(pdMS_TO_TICKS(1000));
}
```

---

## Analisis

### 1. Jelaskan mengapa arsitektur hybrid (HTTP dan MQTT) lebih efisien untuk perangkat IoT dibandingkan jika kita hanya menggunakan HTTP dan melakukan polling untuk melakukan notifikasi! <span style=color:red;>(4 Poin)</span>

Dengan HTTP, notifikasi real-time dieksekusi dengan polling, ESP32 melakukan GET /posts berulang-ulang untuk mengecek apakah ada pesan baru atau tidak.

MQTT menggunakan satu koneksi TCP yang dibuka sekali lalu dipakai terus. Setiap pesan baru dikirim dalam satu paket kecil 2 byte fixed header, 2 byte panjang topik, 13 byte topik dan isi pesannya, jadi puluhan byte saja dan hanya saat ada pesan. Traffic lebih kecil, latensi turun sepanjang periode polling, dan koneksinya tetap aktif dengan keepalive. HTTP dipakai untuk login, mengambil history, dan mengirimkan pesan karena ketiganya memang request-response dan butuh token.

---

### 2. Saat ini, token setelah login disimpan di dalam RAM. Apa konsekuensi jika perangkat ESP32 tiba-tiba kehilangan daya dan restart? Jelaskan bagaimana perilaku sistem akan berubah dan berikan solusi agar token ini disimpan secara permanen! <span style=color:red;>(8 Poin)</span>

Datanya akan hilang ketika dayanya terputus atau board di-reset. Sistem berubah jadi seperti perangkat yang baru dinyalakan. `getPosts()` dan `sendPost()` langsung berhenti di pengecekan token dan meminta user login. Koneksi MQTT tetap berjalan karena broker tidak memakai token sama sekali. Saat ini board masih bisa menerima notifikasi pesan baru, tetapi tidak bisa membaca history ataupun mengirim pesan sampai ada orang yang mengetik `login` melalui serial monitor.

Solusinya simpan token di NVS flash memakai library Preferences seperti`prefs.begin("espchan", false)`, `prefs.putString("token", authToken)` dan `prefs.putString("user", authUser)` setiap kali login berhasil. Di `setup()`, baca kembali nilai itu sebelum task dijalankan, dan hanya meminta login jika datanya kosong. Simpan juga waktu login atau langsung waktu kedaluwarsanya, lalu buang token ketika sudah melewatinya.

---

### 3. Apa yang akan terjadi jika token kadaluwarsa? Bagaimana seharusnya logika di fungsi `getPosts()` atau `sendPost()` diperbaiki untuk menangani kasus ini secara otomatis agar sistem menjadi lebih baik? <span style=color:red;>(8 Poin)</span>

Setelah kadaluwarsa, permintaan yang membawa token tersebut akan ditolak. Perbaikannya, perlakukan 401 dan 403 sebagai tanda bahwa sesi telah habis, bukan error. Di `getPosts()` dan `sendPost()`, kalau kode me-return 401 atau 403, kosongkan `authToken`, panggil `performLogin()` otomatis memakai NPM yang tersimpan, lalu ulangi request itu satu kali saja. Jika percobaan kedua ditolak, berhenti dan minta login manual, agar tidak terjadi retry forever. Agar tidak duplikat, pengecekan ini bisa dikumpulkan di satu fungsi `ensureAuth()` yang dipanggil kedua fungsi tersebut.