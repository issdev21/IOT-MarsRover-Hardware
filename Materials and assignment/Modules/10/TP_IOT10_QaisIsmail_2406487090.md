# Tugas Pendahuluan Modul 10 - Mesh

```
Nama  : Qais Ismail
NPM   : 2406487090
```

## Teori

### 1. Apa yang dimaksud dengan mesh network pada ESP32, dan bagaimana cara kerjanya dalam menghubungkan beberapa perangkat? <span style="color:red;">(15 Poin)</span>

---

Mesh network pada ESP adalah kumpulan esp yang saling terhubung satu sama lain melalui jaringan wireless yang membentuk suatu local network. ESP mesh akan menggunakan WiFi module yang terdapat pada ESP untuk menghubungkan dengan esp yang lainnya, kemudian ESP tersebut akan membuat tree topology yang mana root node akan terhubung dengan router, maka juga terhubung ke internet. Kemudian node layer 1 akan terhubung dengan root node. Layer 2 node akan terhubung dengan layer 1 node dan seterusnya. Message akan hopping dari satu node ke node lainnya. Setiap node akan berperan sebagai parent dan juga access point. 

### Referensi:

- [1]Random Nerd Tutorials, ‘ESP-MESH With ESP32 and ESP8266: Getting Started | Random Nerd Tutorials’, Random Nerd Tutorials. Accessed: Nov. 18, 2026. [Online]. Available: https://randomnerdtutorials.com/esp-mesh-esp32-esp8266-painlessmesh/
- [2]Wavtron Engineering Team, ‘ESP32 Mesh Networking: Connect Dozens of Devices Without a Router’, Wavtron.in. Accessed: Nov. 18, 2026. [Online]. Available: https://www.wavtron.in/blog/esp32-mesh-networking

---

### 2. Apa perbedaan utama antara topologi mesh network dan topologi star network, terutama dalam konteks IoT? Situasi seperti apa mesh network unggul? <span style="color:red;">(15 Poin)</span>

---

Mesh network topolgy merupakan bentuk jaringan yang mana device saling terhubung satu sama lain secara langsung, sedangkna topology network merupakan bentuk jaringan yang menggunakan center hub untuk menghubungkan satu device dengan device yang lainnya. Penggunaan mesh network dapat mengeliminasi single point of failure.

### Referensi:

- [1]GeeksforGeeks, ‘Difference Between Star and Mesh Topology’, GeeksforGeeks. Accessed: Nov. 18, 2026. [Online]. Available: https://www.geeksforgeeks.org/computer-networks/difference-between-star-and-mesh-topology/
- [2]GeeksforGeeks, ‘What Is Mesh Topology?’, GeeksforGeeks. Accessed: Nov. 18, 2026. [Online]. Available: https://www.geeksforgeeks.org/computer-networks/advantage-and-disadvantage-of-mesh-topology/

---

### 3. Jelaskan tipe-tipe node pada mesh network! <span style="color:red;">(15 Poin)</span>

---

Gateway node atau coordinator yang membentuk jaringan serta menghubungkan jaringan mesh lokal ke jaringan luar seperti internet. Router node (intermediate/relay node) yang bertugas meneruskan data antar node secara multi-hop untuk memperluas jangkauan jaringan. End node (leaf node atau mesh client) yang berada di ujung jaringan dan hanya mengirim atau menerima data tanpa meneruskan paket milik node lain.

### Referensi:

- [1]M. Shacklett, D. Jacobs, and W. Chai, ‘What is a wireless mesh network (mesh WiFi)?’, TechTarget. Accessed: Nov. 18, 2026. [Online]. Available: https://www.techtarget.com/searchnetworking/definition/wireless-mesh-network
- [2]DigiKey, ‘How to Implement a Mesh Network for the Smart Home’, DigiKey. Accessed: Nov. 18, 2026. [Online]. Available: https://www.digikey.com/en/articles/how-to-implement-a-mesh-network-for-the-smart-home

---

## Programming

### 4. Lengkapi dua program pada dua buah ESP32 berikut: <span style="color:red;">(50 Poin)</span>

- ESP32 pertama akan menerima input dari serial monitor yaitu “OFF” dan “ON” yang dikirimkan sebagai message broadcast ke root node.

    #### Kode Leaf (15 poin):

    ```cpp
    #include <Arduino.h>
    #include <painlessMesh.h>

    #define MESH_PREFIX "blink_mesh"
    #define MESH_PASSWORD "blink_mesh"
    #define MESH_PORT 5555

    painlessMesh mesh;

    // Ganti sesuai nomor leaf
    String leafName = "Leaf1";

    void sendMessage(String msg) {
        // Broadcast message
        mesh.sendBroadcast(msg);
    }

    void vSerialInput(void *) {
        for (;;) {
            if (Serial.available() > 0) {
                String msg = Serial.readStringUntil('\n');
                msg.trim();
                if (msg == "ON" || msg == "OFF") {
                    sendMessage(msg);
                }
            }
            vTaskDelay(pdMS_TO_TICKS(50));
        }
    }

    void setup() {
        Serial.begin(115200);
        mesh.setDebugMsgTypes(ERROR | STARTUP | CONNECTION);
        mesh.init(MESH_PREFIX, MESH_PASSWORD, MESH_PORT);

        xTaskCreate(vSerialInput, "Serial input", 4096, NULL, 1, NULL);
    }

    void loop() {
        mesh.update();
    }
    ```

- ESP32 kedua berperan sebagai root node yang menerima message dari leaf node. Jika message yang diterima adalah “ON”, maka LED built-in akan menyala. Jika message yang diterima adalah “OFF”, maka LED built-in akan mati.

    #### Kode Root (15 poin):

    ```cpp
    #include <Arduino.h>
    #include <painlessMesh.h>
    #include <WiFi.h>

    // --- Konfigurasi Jaringan ---
    #define MESH_PREFIX "blink_mesh"
    #define MESH_PASSWORD "blink_mesh"
    #define MESH_PORT 5555

    painlessMesh mesh;

    // Callback ketika Root menerima pesan dari Leaf
    void receivedCallback(uint32_t from, String &msg) {
        if (msg == "ON") {
            digitalWrite(LED_BUILTIN, HIGH);
        } else if (msg == "OFF") {
            digitalWrite(LED_BUILTIN, LOW);
        }
    }

    void setup()
    {
        Serial.begin(115200);

        pinMode(LED_BUILTIN, OUTPUT);

        // Inisialisasi Mesh
        mesh.setDebugMsgTypes(ERROR | STARTUP | CONNECTION);
        mesh.init(MESH_PREFIX, MESH_PASSWORD, MESH_PORT);

        // Set sebagai ROOT
        mesh.setRoot(true);
        mesh.setContainsRoot(true);

        // Pasang callback untuk memproses pesan di receivedCallback
        mesh.onReceive(&receivedCallback);

        Serial.println("Mesh dimulai sebagai ROOT");
        Serial.print("Root ESP32 SoftAP IP: ");
        Serial.println(WiFi.softAPIP());
    }

    void loop() {
        mesh.update();
    }
    ```


Pastikan kedua ESP32 terhubung, cantumkan link demo (10 poin):

Link: https://youtu.be/UyEpCoos5ZE?si=sGZOkkcWS8hw6_dj



**Analisa** (10 poin): 

### 5. Sebutkan lima film favorit anda (5 Poin):
- Interstellar
- Top gun maverick
- Hail Mary
- Battleship
- Klaus