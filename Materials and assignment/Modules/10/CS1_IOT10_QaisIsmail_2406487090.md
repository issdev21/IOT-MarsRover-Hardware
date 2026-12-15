---
title: CS1_IOT10_QaisIsmail_2406487090

---



# CS1 Modul 10 - Mesh

```text
Nama : Qais Ismail
NPM : 2406487090

Group A19:

1. Michael Christian - 2406348944
2. Qais Ismail - 2406487090
3. Joshua Ricardo Riangkamang - 24063463946 
```

## Tujuan Praktikum

![image](https://hackmd.io/_uploads/HkEOr3gFgx.png)


Pada modul ini, kita akan belajar dan mempraktikkan cara membuat sebuah jaringan mesh sederhana menggunakan ESP32 / ESP8266 dengan library `painlessMesh`. Data sensor (suhu dan kelembaban) dari setiap node (leaf node) akan dikirim melalui jaringan mesh ke root node. Selanjutnya, root node akan meneruskan data tersebut ke sebuah server web untuk ditampilkan pada sebuah dashboard real-time.


**Arsitektur Sistem:**

* **Leaf Node ESP32:** Mengukur suhu & kelembaban, lalu mengirimkannya ke jaringan mesh.
* **Root Node ESP32:** Menerima data dari semua leaf node dan juga membuat jaringan Wi-Fi (Soft AP).
* **Server & Dashboard (Komputer/Laptop):** Menjadi server, terhubung ke Wi-Fi Root Node, menerima data, dan menampilkannya di browser.

---

## Kebutuhan

### Hardware
1.  **(2x) ESP32** (Root & Leaf)
3.  **(1x) Sensor DHT11** (Jika error, boleh pakai fungsi `random()` bawaan tapi -5).
4.  Kabel Jumper secukupnya

### Software
1.  **Arduino IDE**/**PlatformIO**
2.  **Python 3** ter-install di laptop.
3.  **Library Arduino:**
    * `painlessMesh` (Install via Library Manager)
    * `DHT sensor library` by Adafruit (Install via Library Manager)
4.  **Library Python:**
    * `Flask`
    * `Flask-Cors`

---

## Langkah-Langkah Praktikum

### Bagian 1: Menyiapkan Server & Dashboard (Backend) <span style="color:red;">(20 Poin)</span>

Kalau kalian nggak suka atau nggak bisa pakai Python, boleh dikonversi menjadi bahasa preferensi (Javascript, Golang, C++ mungkin), yang penting prinsip kerjanya sama. Boleh pakai AI **HANYA UNTUK MENGUBAH BAGIAN INI**. Vibe-Dashboard.

![image](https://hackmd.io/_uploads/S1qza3eFee.png)


1.  **Install Library Python:** Buka Terminal atau Command Prompt di laptop Kamu dan jalankan perintah berikut:
    ```bash
    pip install Flask flask-cors
    ```
2.  **Buat File Python:** Buat file baru dengan nama `app.py` dan salin kode di bawah ini ke dalamnya. 

    ```python
    from flask import Flask, request, render_template_string, jsonify
    import datetime
    from flask_cors import CORS

    app = Flask(__name__)
    CORS(app)

    node_data = {}

    @app.route('/data', methods=['POST'])
    def receive_data():
        content = request.get_json()
        print("Received JSON:", content)
        
        if content and 'node' in content:
            parts = content['node'].split(',')
            node_id = parts[0]  
            suhu = parts[1] if len(parts) > 1 else "-"
            kelembaban = parts[2] if len(parts) > 2 else "-"
            
            node_data[node_id] = {
                'time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'suhu': suhu,
                'kelembaban': kelembaban
            }
        return {"status": "success"}, 200

    @app.route('/get_data')
    def get_data():
        return jsonify(node_data)

    @app.route('/')
    def index():
        html = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <title>Mesh Node Monitor</title>
            <style>
                body {
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    background-color: #f5f6fa;
                    margin: 0;
                    padding: 20px;
                    color: #2c3e50;
                }
                h2 {
                    text-align: center;
                    margin-bottom: 30px;
                    font-size: 2em;
                    color: #2c3e50;
                }
                .grid {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
                    gap: 20px;
                    max-width: 1200px;
                    margin: 0 auto;
                }
                .card {
                    background: #fff;
                    border-radius: 16px;
                    padding: 20px;
                    box-shadow: 0 6px 12px rgba(0,0,0,0.1);
                    transition: transform 0.3s ease, box-shadow 0.3s ease;
                }
                .card:hover {
                    transform: translateY(-6px);
                    box-shadow: 0 10px 20px rgba(0,0,0,0.15);
                }
                .card h3 {
                    text-align: center;
                    font-size: 1.5em;
                    margin-top: 0;
                    margin-bottom: 15px;
                    color: #34495e;
                }
                .sub-container {
                    display: grid;
                    grid-template-columns: 1fr 1fr;
                    gap: 12px;
                    margin-bottom: 15px;
                }
                .sub-box {
                    border-radius: 12px;
                    padding: 18px;
                    text-align: center;
                    font-weight: bold;
                    transition: transform 0.2s ease, filter 0.2s ease;
                }
                .sub-box:hover {
                    transform: scale(1.05);
                    filter: brightness(1.1);
                }
                .suhu-box {
                    background: #4da6ff;
                    color: #fff;
                }
                .kelembaban-box {
                    background: #ffd84d;
                    color: #2c3e50;
                }
                .icon {
                    font-size: 1.8em;
                    display: block;
                    margin-bottom: 8px;
                }
                .label {
                    display: block;
                    font-size: 1em;
                    margin-bottom: 6px;
                }
                .value {
                    font-size: 1.2em;
                }
                .time {
                    font-size: 0.8em;
                    color: #7f8c8d;
                    text-align: center;
                    margin-top: 10px;
                }
            </style>
        </head>
        <body>
            <h2>https://www.instagram.com/jdavid_gn</h2>
            <div id="nodes-container" class="grid"></div>

            <script>
                async function fetchData() {
                    const res = await fetch('/get_data');
                    const data = await res.json();
                    const container = document.getElementById('nodes-container');
                    container.innerHTML = '';

                    Object.keys(data).forEach(nodeId => {
                        const node = data[nodeId];
                        const card = document.createElement('div');
                        card.className = "card";
                        card.innerHTML = `
                            <h3>${nodeId}</h3>
                            <div class="sub-container">
                                <div class="sub-box suhu-box">
                                    <span class="icon">🌡</span>
                                    <span class="label">Suhu</span>
                                    <span class="value">${node.suhu} °C</span>
                                </div>
                                <div class="sub-box kelembaban-box">
                                    <span class="icon">💧</span>
                                    <span class="label">Kelembaban</span>
                                    <span class="value">${node.kelembaban} %</span>
                                </div>
                            </div>
                            <p class="time">⏱ ${node.time}</p>
                        `;
                        container.appendChild(card);
                    });
                }

                fetchData();
                setInterval(fetchData, 2000);
            </script>
        </body>
        </html>
        """
        return render_template_string(html)

    if __name__ == '__main__':
        app.run(host='0.0.0.0', port=5000, debug=True)
    ```

3.  Sebelum menjalankan script ini, matikan firewall terlebih dahulu (Run as Administrator) Windows
```
netsh advfirewall set allprofiles state off
```
kalo udah selesai praktikum nanti nyalain lagi ya
```
netsh advfirewall set allprofiles state on
```

---

### Bagian 2: Memprogram Root Node (ESP32) <span style="color:red;">(30 Poin)</span>

#### Lengkapi kode berikut:

```cpp
#include <Arduino.h>
#include <painlessMesh.h>
#include <WiFi.h>
#include <HTTPClient.h>

// --- Konfigurasi ---
#define MESH_PREFIX "dul"        // Ubah
#define MESH_PASSWORD "bedul123" // Ubah
#define MESH_PORT 5555

// TUGAS 1: Isi dengan alamat IP laptop Kamu yg dijadikan server flask setelah terhubung ke WiFi yang namanya sesuai dengan MESH_PREFIX
String serverUrl = "http://10.168.141.3:5000/data";

painlessMesh mesh;

// Fungsi ini akan dijalankan setiap kali ada pesan masuk dari mesh
void receivedCallback(uint32_t from, String &msg)
{
  Serial.printf("Pesan diterima dari node %u: %s\n", from, msg.c_str());

  WiFiClient client;
  HTTPClient http;

  // TUGAS 2: Mulai koneksi HTTP ke 'serverUrl'.
  http.begin(client, serverUrl);

  http.addHeader("Content-Type", "application/json");

  // TUGAS 3: Buat payload (isi data) dalam format JSON.
  // Format yang diinginkan: {"node":"ISI_PESAN_DARI_MESH"}
  String jsonData = "{"node":"" + msg + ""}";

  // TUGAS 4: Kirim payload JSON menggunakan metode POST dan simpan response code-nya.
  int httpResponseCode = http.POST(jsonData);

  if (httpResponseCode > 0)
  {
    Serial.println("Data terkirim, response code: " + String(httpResponseCode));
    Serial.println("Server response: " + http.getString());
  }
  else
  {
    Serial.println("Gagal mengirim data, error: " + String(httpResponseCode));
  }

  // TUGAS 6: Akhiri koneksi HTTP
  http.end();
}

void setup()
{
  Serial.begin(115200);
  mesh.setDebugMsgTypes(ERROR | STARTUP | CONNECTION);
  mesh.init(MESH_PREFIX, MESH_PASSWORD, MESH_PORT);

  // TUGAS 7: Atur node ini sebagai ROOT, buat callback agar fungsi tersebut dijalankan setiap kali ada pesan masuk.
  mesh.setRoot(true);
  mesh.setContainsRoot(true);
  mesh.onReceive(&receivedCallback);

  Serial.println("Mesh started as ROOT");
  Serial.print("Root ESP32 SoftAP IP: ");
  Serial.println(WiFi.softAPIP());
}

void loop()
{
  mesh.update();
}
```

---

### Bagian 3: Memprogram Leaf Node (Sensor Node) <span style="color:red;">(30 Poin)</span>


#### Lengkapi kode berikut:

```cpp
#include <Arduino.h>
#include <painlessMesh.h>
#include <DHT.h>

// --- Konfigurasi ---
#define DHTPIN 16     // Sesuaikan dengan pin DHT11 
#define DHTTYPE DHT11
#define MESH_PREFIX   "dul"           // Ubah
#define MESH_PASSWORD "bedul123"      // Ubah
#define MESH_PORT     5555 

// TUGAS 1: Ganti angka pada node ini jadi kelompok kalian.
#define NODE_ID "Leaf19" 

DHT dht(DHTPIN, DHTTYPE);
painlessMesh mesh;

void sendMessage() {
    // TUGAS 2: Baca suhu dan kelembaban dari sensor. Kalau gagal, boleh pakai random() tapi -5
    float t = dht.readTemperature();
    float h = dht.readHumidity();

    // float t = random(240, 330) / 10;
    // float h = random(500, 800) / 10;


    // TUGAS 3: Lakukan validasi. Jika pembacaan sensor gagal, beri log dan fungsi return
    if (isnan(h) || isnan(t)) {
        Serial.println("Gagal membaca data dari sensor DHT");
    }

    // TUGAS 4: Buat pesan (String) dengan format "NAMA_NODE,SUHU,KELEMBABAN".
    String msg = String(NODE_ID) + "," + String(t) + "," + String(h);

    // TUGAS 5: Kirim pesan yang sudah dibuat ke seluruh jaringan mesh.
    mesh.sendBroadcast(msg);

    Serial.printf("Mengirim pesan: %s\n", msg.c_str());
}

void setup() {
    Serial.begin(115200);
    dht.begin();
    randomSeed(analogRead(5));
    mesh.setDebugMsgTypes(ERROR | STARTUP | CONNECTION);

    // TUGAS 6: Inisialisasi jaringan mesh menggunakan konfigurasi di atas.
    mesh.init(MESH_PREFIX, MESH_PASSWORD, MESH_PORT);
}

void loop() {
    mesh.update(); 

    static unsigned long lastSend = 0;
    if (millis() - lastSend > 5000) {
        lastSend = millis();
        sendMessage();
    }
}
```

---

### Bagian 4: Pengujian <span style="color:red;">(20 Poin)</span>

1.  Nyalakan root node.
2.  **Hubungkan Komputer ke Root Node:**
    * Buka pengaturan Wi-Fi di laptop Kamu.
    * Cari jaringan Wi-Fi dengan nama (SSID) yg sudah kalian buat.
    * Hubungkan
3.  **Cari IP Address Laptop Kamu yg dijadikan sebagai server Flask:**
    * Setelah terhubung, Kamu perlu mengetahui IP address yang didapatkan laptop Kamu dari Root Node.
    * **Windows:** Buka Command Prompt, ketik `ipconfig`, cari bagian "Wireless LAN adapter Wi-Fi", dan catat alamat **IPv4 Address**-nya (contoh: `10.175.1.3`).
    * **Mac/Linux:** Buka Terminal, ketik `ifconfig` atau `ip a`, cari koneksi Wi-Fi Kamu, dan catat alamat **inet**-nya.
4.  **Update Kode Root Node:**
    * Pada kode root node, ubah alamat IP di baris `String serverUrl` dengan **IP Address laptop Kamu**
        ```cpp
        // Contoh perubahan
        String serverUrl = "http://10.175.1.3:5000/data"; // <-- GANTI DENGAN IP ANDA
        ```
    * **Upload ulang**
5.  **Jalankan Server Flask**
6.  **Lihat Hasilnya:**
    * Buka browser web di laptop Kamu.
    * Ketik alamat `http://localhost:5000` atau `http://{alamat ip laptop}:5000` di web browser kemudian tekan Enter.
    * Tunggu beberapa detik. Kamu akan melihat dashboard yang menampilkan data suhu dan kelembaban dari `Leaf1` dan leaf lain secara real-time
    * Sambungkan HP anda ke Wifi Root Node, kemudian buka alamat ip laptop tersebut di HP anda. Apakah bisa terbuka?

## Screenshoot Hasil Pengiriman Data (10 poin): 

- Root Node :
![image](https://hackmd.io/_uploads/H1mshBpAfg.png)



- Leaf Node : 
![image](https://hackmd.io/_uploads/BykyjrpCfl.png)


- Buka web dari Desktop : 
![Dashboard Desktop](https://media.licdn.com/dms/image/v2/D5603AQF4DCV06t0Mvw/profile-displayphoto-shrink_800_800/B56Za7FrlLH0Ac-/0/1746895551520?e=1796860800&v=beta&t=ZjiyawU00BNbosE4MXUZz8huOCiTmNtbTfViUyE43Cs)


- Buka web dari HP : 
![image](https://hackmd.io/_uploads/rJJ5hrTRGg.png)


## Buat Video Demo (10 poin):
Link: [yutup dot com](https://youtube.com/shorts/v7CgRU8FFIw?si=Cal8od9hFqaeyJyA)