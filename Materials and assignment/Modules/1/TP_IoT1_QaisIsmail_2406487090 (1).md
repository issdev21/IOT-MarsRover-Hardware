---
title: TP_IoT1_QaisIsmail_2406487090

---

# Modul 1: Introduction - TP
> Pembuat : MF

```
Nama  : Qais Ismail
NPM   : 2406487090
```

## Teori (60 poin)
#### 1. **Jelaskan** perbedaan-perbedaan utama ESP32 dibandingkan Arduino Uno dan mengapa ESP32 cocok untuk aplikasi IoT! (5 poin)
- Secara fisik ukuran Arduino Uno lebih besar dibandingkan dengan ESP32.
- Kemudian dari segi memori Arduino Uno memiliki ukuran RAM sebesar 2KB sedangkan ESP32 memiliki ukuran sebesar 520KB.
- Untuk fitur Arduino tidak memiliki wireless connection seperti yang ada pada ESP32, yang mana memiliki bluetooth dan wifi.
- ESP32 menjalankan Operating Sytem ketika beroperasi sedangkan Arduino Uno tidak ada operating system.
- ESP32 memiliki arsitektur 32-bit dual-core pada CPU-nya sehingga dapat menjalankan parallel processing ataupun multithreading sedangkan Arduino Uno hanya menggunakan arsitektur 8-bit single-core.

Project-project IoT yang ada sebagian besar adalah project yang terhubung dengan internet atau transmisi data dilakukan melalui internet dan memerlukan real-time system yang mana hanya bisa dilakukan dengan kemampuan parallel processing. Selain itu project-project IoT memerlukan resource memori yang cukup besar untuk menyimpan sementara data-data yang di-generate dalam jumlah banyak oleh sebuah IoT. Semua itu dapat dijalankan dengan ESP32 dengan fitur-fiturnya.

### Referensi
- [1]T. Agarwal, ‘ESP32 Vs Arduino : Definition & the Main Differences’, ElProCus - Electronic Projects for Engineering Students. Accessed: Sep. 02, 2026. [Online]. Available: https://www.elprocus.com/difference-between-esp32-vs-arduino/
- [2]raye_45zfdbn8, ‘Arduino VS ESP32: Feature Comparison + Arduino IDE First Steps’, RAYDIY, Feb. 02, 2021. Accessed: Sep. 02, 2026. [Online]. Available: https://raydiy.de/en/arduino-vs-esp-feature-comparison-and-first-steps-with-the-arduino-ide/

#### 2. **Jelaskan** definisi GPOS dan RTOS, serta sebutkan perbedaan (minimal 3) dan use case dari masing-masing jenis OS tersebut (15 poin).

GPOS (General Purpose Operating System) adalah software yang di-design untuk mengatur eksekusi beberapa aplikasi sekaligus.
RTOS (Real Time Operating Sytem) adalah software yang di-design untuk mengeksekusi sebuah process dengan waktu atau deadline yang pasti.

Perbedaannya:
- GPOS tidak memiliki scheduling yang strict atau bisa disebut undeterministic yang artinya kita tidak bisa mempresdiksi kapan dan seberapa lama suatu process dijalankan oleh GPOS dan process yang sedang dieksekusi akan berubah-ubah secara concurrent. RTOS memiliki scheduling yang strict sehingga setiap process yang dijalankan dapat dikontrol kapan terjadinya atau disebut sebagi deterministic.

- GPOS menggunakan multi-feedback queue algorithm yang mengkonsiderasikan beberapa faktor untuk memprioritaskan suatu task untuk dieksekusi agar lebih adil, sedangkan RTOS menggunakan priority-based preemptive scheduling yang artinya ketika task dengan priority tertinggi siap dieksekusi, task apapun yang sedang dieksekusi saat ini akan dihentikan dan akan mengeksekusi task dengan priority tinggi tersebut.

- GPOS memiliki interrupt latency yang bervariasi, sedangkan RTOS memiliki interupt latency yang rendah.

### Referensi
- [1]P. Callen, ‘RTOS Vs General Purpose OS: Timing, Scheduling, and Design Differences’, Industrial Monitor Direct. Accessed: Sep. 02, 2026. [Online]. Available: https://industrialmonitordirect.com/blogs/knowledgebase/rtos-vs-general-purpose-os-timing-scheduling-and-design-differences?srsltid=AfmBOopBDCaAStDGpKh32V7T5aQXVMZ3VJd88XDnIj2VFvDHbl2dvQ3P#section-0
- [2]S. Hymel, ‘What Is a Real-Time Operating System (RTOS)?’, www.digikey.com. Accessed: Sep. 02, 2026. [Online]. Available: https://www.digikey.com/en/maker/projects/what-is-a-realtime-operating-system-rtos/28d8087f53844decafa5000d89608016

#### 3. Berikan penjelasan singkat mengenai beberapa istilah dibawah ini dalam penggunaan RTOS (20 poin, 5 poin masing-masing):

- Core: Sebuah processing unit di dalam CPU untuk mengeksekusi instruksi.
- Task: Sebuah unit perintah yang sedang dieksekusi.
- Thread: Rangkaian instruksi eksekusi terkecil dalam sebuah process.
- Process: Suatu unit yang mencakup program yang sedang dieksekusi termasuk resource-resource yang digunakan seperti memory space, state CPU dan file-file yang digunakan ketika mengeksekusi program tersebut.

### Referensi
- [1]Lenovo, ‘CPU Core: What Is a Core in a CPU | How Many CPU Cores Do I Have | Lenovo Malaysia’, Lenovo.com. Accessed: Sep. 02, 2026. [Online]. Available: https://www.lenovo.com/my/en/glossary/cpu-core/?orgRef=https%253A%252F%252Fwww.google.com%252F&srsltid=AfmBOoof8gWtJTzEGliBMvXJOkr94K9pqww1frqBeIt0DG-MePR0OYnR
- [2]GeeksforGeeks, ‘Difference Between Job, Task and Process’, GeeksforGeeks. Accessed: Sep. 02, 2026. [Online]. Available: https://www.geeksforgeeks.org/operating-systems/difference-between-job-task-and-process/
- [3]GeeksforGeeks, ‘Thread in Operating System’, GeeksforGeeks. Accessed: Sep. 02, 2026. [Online]. Available: https://www.geeksforgeeks.org/operating-systems/thread-in-operating-system/
- [4]C. Dumped, ‘The Most Successful Idea in Computer Science’, youtube.com. Accessed: Sep. 02, 2026. [Online]. Available: https://youtu.be/LDhoD4IVElk?si=hv2WmBbDcgAkRbRT

#### 4. Cermati video oleh Artful Bytes berikut: [Link](https://youtu.be/i_eU16X67qU?si=u0NJu95OWgyjXSRW)
#### Jelaskan pendekatan kode serta masalah-masalah yang ditunjukkan Artful Bytes secara kronologis hingga RTOS pada akhirnya dibutuhkan! (25 poin)

Superloop.
Kebanyakan project IoT sederhana selalu menjalankan yang namanya superloop. Di mana program akan melakukan polling untuk mengaktifkan actuators yang ada sesuai dengan frekuensi aktifnya.

Cooperative Scheduler.
Ketika actuators atau output semakin banyak, akan sangat sulit jika ditulikan programnya satu-satu, programnya menjadi repetitif. Cooperative scheduler akan membuatkan satu blok kode untuk menjalankan logic for loop scheduling dan output atau actuators-nya bisa ditambahkan secara modular tanpa harus mengulang program yang sama.

Blocking task breaks the schedule.
Masalah dari cooperative scheduler adalah semua actuators atau output-nya harus kooperatif jika tidak maka akan menyebabkan jitter atau lag. Misal ketika ada 1 atau lebih output yang memerlukan timing yang panjang dan menabrak dengan frekuensi aktif dari actuators lainnya, actuators tersebut harus menunggu actuators yang memerlukan waktu yang panjang sampai selesai kemudian baru bisa dieksekusi.

Preemptive scheduler.
Dengan FreeRTOS setiap task tidak harus menunggu untuk task lainnya untuk selesai. Dengan otomatis RTOS akan mengeksekusi task secara concurrent atau alternating tanpa harus menyelesaikan suatu task secara langsung secara utuh sehingga task dengan timing yang panjang tidak akan mem-block eksekusi task yang memiliki timing eksekusi yang lebih pendek. Task dengan timing yang panjang processnya akan terbagi menjadi beberapa bagian tanpa mengganggu kelanccaran suatu task karena kecepatan alternating dari cpu itu sendiri sudah sangat cepat. Dengan metode ini sebuah sistem IoT dapat memiliki beberapa task yang "terisolasi" dengan task lainnya menjadikannya seolah-olah tereksekusi secara parallel. Perpindahan dari satu task ke task lainnya dilakukan dengan interupt dan hal yang harus dilakukan setiap process atau task sebelum berpindah ke task lainnya adalah menyimpan state saat itu yang istilahnya bernama context switching sehingga tidak akan terjadi conflict data pada resource atau CPU.

Queue + dedicated log task, tasks send string pointers, log task does all printing.
Jika sebuah task atau process berbagi resource yang sama (shared resource) hasilnya akan konflik atau terjadi race condition. Solusinya adalah mutex yang bisa dianalogikan sebagai kunci. Jika ingin print angle servo pada UART, kunci harus dipegang oleh task servo dan process lainnya tidak punya izin untuk menggunakan UART. Dan juga sebaliknya. Permasalahannya pergantian penggunaan mutex akan menunda eksekusi. Maka solusinya adalah penggunaan queue untuk menyimpan text yang dikirimkan dari actuators manapun yang kemudian akan ditampilkan satu-satu pada UART, sehingga actuators bisa tinggal mengirimkan text message saja tanpa harus mengonsumsi timing.


## Praktik (40 poin, tidak butuh referensi)

### Langkah-langkah
#### 1. Install dan jalankan PlatformIO dalam VSCode pada perangkat anda! Ikuti tutorial-tutorial yang ada di internet atau dengan bantuan AI. Rekomendasi tutorial: [Link](https://randomnerdtutorials.com/vs-code-platformio-ide-esp32-esp8266-arduino/)
#### 2. Jalankan kode berikut pada ESP32 **FISIK** melalui PlatformIO (boleh milik personal atau pinjam teman). Ubah "Nama Anda" dan "NPM" menjadi sesuai dengan yang anda miliki.
```c++
#include <Arduino.h>

void setup() {
    Serial.begin(115200);

    Serial.println("Qais Ismail - 2406487090");
}

void loop() {
  
}
``` 
#### 3. Pastikan program tersebut dapat berjalan dengan lancar pada ESP32 dan menghasilkan output yang sesuai pada *serial monitor* perangkat anda!

### Bukti Pengerjaan (40 poin)
#### Cantumkan sebuah foto yang menampakkan hal-hal berikut:
##### 1. Muka anda untuk keperluan verifikasi
##### 2. **ESP32 fisik** terhubung ke perangkat personal anda (laptop/desktop).
##### 3. Output serial monitor dengan nama serta NPM anda dalam monitor perangkat anda. Pastikan output terlihat jelas (serial monitor bisa boleh diperbesar).

#### Foto boleh berupa selfie. 
>Digilab tidak akan menyebarluaskan atau menggunakan foto tersebut selain untuk keperluan penilaian modul 1 praktikum IoT.

#### Foto:
*Ganti dengan foto anda*
![WhatsApp Image 2026-09-03 at 11.37.36 PM](https://hackmd.io/_uploads/rJn57XPOGg.jpg)

