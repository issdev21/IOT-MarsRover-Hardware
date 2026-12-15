---
title: TP_Modul_6_Bluetooth_&_BLE

---

---
title: TP_Modul_6_Bluetooth_&_BLE

---

# Tugas Pendahuluan Modul 6 - Bluetooth & BLE

```
Nama  : Qais Ismail
NPM   : 2406487090
```

> Note: Soal Programming tidak perlu dicantumkan referensi, hanya soal Teori saja yang perlu referensi minimal 2.

## Teori (70 Poin)

### 1. Jelaskan perbedaan arsitektur inti antara Bluetooth Classic (BR/EDR) dan Bluetooth Low Energy (BLE). Bandingkan keduanya berdasarkan: <span style="color:red;">(15 Poin)</span>
- Kasus Penggunaan Utama (Primary Use Case)
- Topologi Jaringan (Topology)
- Konsumsi Daya (Power Consumption)

---

Bluetooth Classic dirancang untuk transmisi data berukuran besar yang membutuhkan koneksi terus-menerus tanpa jeda, misalnya streaming audio pada speaker atau transfer file antar perangkat. Berbeda dengan itu, Bluetooth Low Energy atau BLE sengaja dioptimalkan untuk mengirim paket data kecil secara periodik, seperti pembacaan sensor IoT atau smartwatch. Dari segi topologi jaringan, Bluetooth Classic menggunakan piconet yaitu topologi star terbatas dengan satu master dan maksimal tujuh slave aktif, sedangkan BLE jauh lebih fleksibel karena mendukung star, broadcast dari satu ke banyak perangkat, hingga mesh network untuk komunikasi banyak ke banyak. Perbedaan paling mencolok ada pada konsumsi dayanya, di mana Bluetooth Classic membutuhkan arus listrik cukup besar sehingga baterai hanya tahan beberapa jam atau hari karena modul radio harus terus aktif. Sementara itu, BLE memiliki duty cycle yang sangat rendah artinya perangkat lebih banyak berada dalam mode sleep dan hanya bangun sesaat untuk mentransmisikan data, sehingga bisa bertahan berbulan-bulan bahkan tahunan hanya menggunakan baterai koin.

---

### 2. Dalam pengembangan aplikasi BLE, GAP dan GATT adalah dua profil paling fundamental pada Protocol Stack. Jelaskan: <span style="color:red;">(20 Poin)</span>
- Peran dari Generic Access Profile (GAP) dan tiga tanggung jawab utamanya.
- Peran dari Generic Attribute Profile (GATT) dan jelaskan hierarki data yang ditetapkannya (Service, Characteristic, Descriptor).

---

Generic Access Profile atau GAP bertugas mengontrol bagaimana perangkat BLE saling menemukan dan terhubung sebelum komunikasi data dimulai. Tiga tanggung jawab utama GAP meliputi pendefinisian role perangkat, pengelolaan proses advertising dan scanning agar perangkat bisa saling mendeteksi di udara, serta pengaturan pembentukan koneksi awal beserta parameter keamanannya. Setelah perangkat berhasil terhubung, Generic Attribute Profile atau GATT mengambil alih peran untuk mendefinisikan struktur dan mekanisme pertukaran data menggunakan hierarki client-server. Hierarki data pada GATT diawali dari Service, yaitu wadah atau kumpulan logis yang mengelompokkan fungsionalitas tertentu seperti pemantauan baterai atau kontrol sensor. Di dalam Service terdapat Characteristic yang menyimpan data nilai aktual beserta properti aksesnya seperti read, write, atau notify, dan di tingkat terbawah ada Descriptor yang berfungsi sebagai metadata tambahan untuk memberikan label penjelasan atau konfigurasi notifikasi bagi Characteristic tersebut.

---

### 3. Keamanan dan privasi merupakan aspek penting dalam komunikasi Bluetooth Low Energy (BLE) modern. Jelaskan mekanisme berikut dan perannya dalam melindungi komunikasi BLE: <span style="color:red;">(20 Poin)</span>

- **Encryption (Confidentiality)** - bagaimana enkripsi melindungi isi data yang dikirim.
- **Privacy (Anti-Tracking)** - bagaimana **Resolvable Private Addresses (RPA)** membantu mengurangi pelacakan perangkat berdasarkan alamat Bluetooth.
- **Authentication** - bagaimana proses autentikasi membantu melindungi koneksi dari serangan **Man-in-the-Middle (MITM)**.

Jelaskan fungsi masing-masing mekanisme dan mengapa mekanisme tersebut penting dalam sistem BLE.

---

Enkripsi pada BLE berfungsi mengacak isi muatan data menggunakan algoritma kriptografi seperti AES-128 agar pihak luar yang melakukan packet sniffing atau penyadapan lalu lintas radio tidak bisa membaca informasi mentah yang sedang ditransmisikan. Untuk aspek privasi, mekanisme anti-tracking mengandalkan Resolvable Private Addresses atau RPA yang secara periodik mengacak alamat MAC perangkat sehingga pergerakan fisik pengguna tidak bisa dilacak oleh scanner asing, namun perangkat yang sudah di-bonding tetap bisa mengenalinya lewat Identity Resolving Key. Sementara itu, autentikasi berperan memverifikasi identitas kedua perangkat saat fase pairing melalui pertukaran kunci atau verifikasi kode agar perangkat yakin sedang berkomunikasi dengan pihak yang benar. Verifikasi autentikasi ini sangat penting untuk menggagalkan serangan Man-in-the-Middle atau MITM, yaitu skenario saat penyerang menyusup di tengah jalur komunikasi lalu menyamar menjadi salah satu pihak untuk mencuri atau memanipulasi paket data. Gabungan ketiga mekanisme ini sangat krusial dalam sistem BLE modern agar data sensor tetap rahasia, privasi pengguna terlindungi dari pelacakan, dan sistem kebal terhadap pembajakan koneksi.

---

### 4. Dalam komunikasi BLE, sebuah perangkat dapat mengambil beberapa peran fundamental. Jelaskan peran dari: <span style="color:red;">(15 Poin)</span>
- Advertiser / Broadcaster
- Scanner / Observer
- Central / Master
- Peripheral / Slave

---

Dalam komunikasi BLE, peran Broadcaster atau Advertiser bertugas memancarkan paket data advertising ke udara secara satu arah secara terus-menerus tanpa menerima koneksi masuk dari perangkat lain, contohnya pada perangkat beacon pemancar lokasi. Kebalikannya, Observer atau Scanner berfungsi mendengarkan dan menangkap paket data yang disiarkan di sekitarnya untuk membaca informasi yang dipancarkan tanpa perlu membentuk koneksi langsung. Saat komunikasi dua arah yang lebih intensif diperlukan, Central atau Master mengambil peran sebagai inisiator yang memindai lingkungan, meminta koneksi ke perangkat target, serta memegang kendali atas parameter jaringan dan sinkronisasi waktu komunikasi. Sementara itu, Peripheral atau Slave adalah perangkat yang mengumumkan kehadirannya lewat paket iklan lalu menerima koneksi dari Central untuk menyajikan data sensor ataupun menerima instruksi kontrol. Pembagian peran ini membuat efisiensi daya pada BLE sangat tinggi karena perangkat periferal yang bertenaga baterai kecil tidak perlu repot mengelola inisiasi koneksi yang memakan daya besar.

---

## Programming (30 Poin)

### 5. Membuat BLE Command Terminal Sederhana

Tugas kalian adalah membuat ESP32 berfungsi sebagai **BLE Command Terminal**.

Perangkat ESP32 harus dapat:

- Melakukan advertising dengan nama unik kalian.
- Mencetak pesan ke Serial Monitor saat sebuah perangkat, misalnya smartphone, berhasil terhubung.
- Mencetak pesan ke Serial Monitor saat perangkat tersebut terputus.
- Menerima pesan teks dari smartphone melalui BLE.
- Menampilkan pesan yang diterima pada Serial Monitor.
- Kembali melakukan advertising setelah client terputus agar perangkat dapat ditemukan dan dihubungkan kembali.

### Output yang Diharapkan

Perangkat ESP32 kalian harus muncul di aplikasi pemindai BLE, seperti nRF Connect atau aplikasi serupa, dengan format nama:

```text
ESP32_BLE_[NPM]
```

Lakukan pengujian dengan mengirim beberapa pesan dari smartphone, misalnya:

```text
STATUS
HELLO
LED_ON
LED_OFF
```

> Pada tugas ini, ESP32 **tidak perlu menjalankan fungsi khusus berdasarkan isi command**. Pesan cukup diterima melalui BLE dan ditampilkan pada Serial Monitor.

Contoh output Serial Monitor:

```text
Starting BLE work!
Device is now advertising! Ready to connect.

Device Connected
Data Received: STATUS
Data Received: HELLO
Data Received: LED_ON
Data Received: PWOK!!

Device Disconnected
Advertising restarted
```

### Petunjuk

1. Gunakan Arduino IDE / PlatformIO untuk menulis kode.
2. Gunakan library BLE yang sesuai, seperti `BLEDevice.h`.
3. Inisialisasikan perangkat BLE menggunakan nama unik.
4. Buat sebuah BLE Server.
5. Buat satu BLE Service.
6. Buat satu BLE Characteristic dengan property `WRITE`.
7. Gunakan callback untuk menangani:
   - client connect,
   - client disconnect,
   - data yang ditulis ke characteristic.
8. Mulai advertising agar perangkat dapat ditemukan.
9. Setelah client disconnect, mulai kembali advertising.

### Kode Template

```ino
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>

// TODO 1: Definisikan nama unik untuk perangkat BLE kalian.
// Format: "ESP32_BLE_[NPM]"
#define DEVICE_NAME "ESP32_BLE_12345"

// UUID untuk Service dan Characteristic
#define SERVICE_UUID        "4fafc201-1fb5-459e-8fcc-c5c9c331914b"
#define CHARACTERISTIC_UUID "beb5483e-36e1-4688-b7f5-ea07361b26a8"

// --- Callback untuk Event dari Server (Connect/Disconnect) ---
class MyServerCallbacks: public BLEServerCallbacks {
    void onConnect(BLEServer* pServer) {

        // TODO 2:
        // Cetak "Device Connected" ke Serial Monitor
        // saat sebuah client terhubung.
    }

    void onDisconnect(BLEServer* pServer) {

        // TODO 3:
        // Cetak "Device Disconnected" ke Serial Monitor
        // saat client terputus.

        // TODO 4:
        // Mulai kembali advertising agar perangkat
        // dapat ditemukan dan dihubungkan kembali.
    }
};


// --- Callback untuk Event dari Characteristic (Data Diterima) ---
class MyCharacteristicCallbacks: public BLECharacteristicCallbacks {
    void onWrite(BLECharacteristic* pCharacteristic) {

        // TODO 5:
        // Ambil data yang dikirim oleh client.

        // TODO 6:
        // Cetak data ke Serial Monitor dengan format:
        //
        // Data Received: [data_kalian]
    }
};


void setup() {

    Serial.begin(115200);
    Serial.println("Starting BLE work!");

    // Inisialisasi BLE Device
    BLEDevice::init(DEVICE_NAME);

    // TODO 7:
    // Buat BLE Server.
    BLEServer* pServer = /* ... */;

    // TODO 8:
    // Set callback server menggunakan MyServerCallbacks.


    // TODO 9:
    // Buat BLE Service.
    BLEService* pService = /* ... */;


    // TODO 10:
    // Buat BLE Characteristic di dalam service.
    // Characteristic harus memiliki property WRITE.
    BLECharacteristic* pCharacteristic = /* ... */;


    // TODO 11:
    // Set callback characteristic menggunakan
    // MyCharacteristicCallbacks.


    // TODO 12:
    // Start service.


    // TODO 13:
    // Mulai advertising agar perangkat
    // dapat ditemukan oleh client.


    Serial.println(
        "Device is now advertising! Ready to connect."
    );
}


void loop() {

    // Tidak ada proses utama di loop().
    // Komunikasi BLE ditangani menggunakan callback.
}
```

### Kode Praktikan

```ino
#include <Arduino.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>

// Definisi nama unik perangkat BLE sesuai format NPM
#define DEVICE_NAME "ESP32_BLE_2406487090"

// UUID untuk Service dan Characteristic
#define SERVICE_UUID        "4fafc201-1fb5-459e-8fcc-c5c9c331914b"
#define CHARACTERISTIC_UUID "beb5483e-36e1-4688-b7f5-ea07361b26a8"

// Callback untuk Event dari Server (Connect/Disconnect)
class MyServerCallbacks: public BLEServerCallbacks {
    void onConnect(BLEServer* pServer) {
        Serial.println("Device Connected");
    }

    void onDisconnect(BLEServer* pServer) {
        Serial.println("Device Disconnected");
        pServer->getAdvertising()->start();
        Serial.println("Advertising restarted");
    }
};

// Callback untuk Event dari Characteristic (Data Diterima)
class MyCharacteristicCallbacks: public BLECharacteristicCallbacks {
    void onWrite(BLECharacteristic* pCharacteristic) {
        String rxValue = pCharacteristic->getValue().c_str();

        if (rxValue.length() > 0) {
            Serial.print("Data Received: ");
            Serial.println(rxValue);
        }
    }
};

void setup() {
    Serial.begin(115200);
    Serial.println("Starting BLE work!");

    // Inisialisasi BLE Device
    BLEDevice::init(DEVICE_NAME);

    // Buat BLE Server
    BLEServer* pServer = BLEDevice::createServer();

    // Set callback server menggunakan MyServerCallbacks
    pServer->setCallbacks(new MyServerCallbacks());

    // Buat BLE Service
    BLEService* pService = pServer->createService(SERVICE_UUID);

    // Buat BLE Characteristic dengan property WRITE
    BLECharacteristic* pCharacteristic = pService->createCharacteristic(
        CHARACTERISTIC_UUID,
        BLECharacteristic::PROPERTY_WRITE
    );

    // Set callback characteristic menggunakan MyCharacteristicCallbacks
    pCharacteristic->setCallbacks(new MyCharacteristicCallbacks());

    // Start service
    pService->start();

    // Mulai advertising agar perangkat dapat ditemukan client
    BLEAdvertising* pAdvertising = BLEDevice::getAdvertising();
    pAdvertising->addServiceUUID(SERVICE_UUID);
    pAdvertising->setScanResponse(true);
    pAdvertising->setMinPreferred(0x06);
    pAdvertising->setMinPreferred(0x12);
    BLEDevice::startAdvertising();

    Serial.println("Device is now advertising! Ready to connect.");
    vTaskDelete(NULL);
}

void loop() {
    // Tidak ada proses utama di loop, komunikasi ditangani oleh callback
}
```

### Screenshot

Minimal sertakan bukti berikut:

1. ESP32 terdeteksi dengan nama `ESP32_BLE_[NPM]`.
![image](https://hackmd.io/_uploads/ry5sDEHsMx.png)
2. Smartphone berhasil terhubung ke ESP32.
![image](https://hackmd.io/_uploads/B1-hlVBoGx.png)
4. Smartphone mengirim data melalui BLE characteristic.
![image](https://hackmd.io/_uploads/rJCqPNHofl.png)
5. Serial Monitor menampilkan `Data Received: ...`.
![image](https://hackmd.io/_uploads/HJ_FwVHoGx.png)
6. Serial Monitor menampilkan kondisi connect dan disconnect.
![image](https://hackmd.io/_uploads/BJJ_PEHiGx.png)
7. ESP32 dapat ditemukan kembali setelah disconnect.
![image](https://hackmd.io/_uploads/HkcW_4HsMx.png)


### Analisis Kode

Program ini mengonfigurasi ESP32 agar bertindak sebagai BLE peripheral server dengan nama unik sesuai NPM untuk menerima perintah teks dari smartphone sebagai client. Melalui 
library BLEDevice, ESP32 membuat service dan characteristic dengan UUID khusus yang diberi izin write agar client dapat mengirimkan payload data. Mekanisme komunikasi ditangani sepenuhnya secara asynchronous menggunakan sistem callback, di mana MyServerCallbacks memantau event saat koneksi terhubung atau terputus untuk mencetak log dan otomatis menyalakan ulang proses advertising. Saat client mengirim data perintah, MyCharacteristicCallbacks akan memicu event onWrite untuk mengekstrak string pesan dan langsung mencetaknya ke Serial Monitor. Pendekatan berbasis callback event-driven ini sangat efisien karena fungsi loop dibiarkan kosong tanpa blocking delay sehingga menghemat konsumsi daya prosesor ESP32.