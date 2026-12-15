# TP Modul 8

Pembuat : CH

Nama : Qais Ismail
NPM : 2406487090

**JAWABAN TANPA REFERENSI YANG SESUAI DIANGGAP MENDAPATKAN 0 POIN (UNLESS SPECIFIED OTHERWISE)**

1. **Jelaskan** mengenai Konsumsi daya pada ESP32, mengapa hal tersebut penting untuk diperhatikan serta faktor apa saja yang dapat mempengaruhi tingkat konsumsi daya! (10 poin).

Konsumsi daya pada ESP32 perlu diperhatikan karena pada pengaplikasiannya di dunia nyata terutama pada project IoT ESP32 tidak akan mendapatkan power source langsung dari sumber yang memberikan power secara terus-menerus. ESP32 kemungkinan besar akan menggunakan baterai ketika digunakan pada project IoT agar lebih modular dan mudah disimpan, sehingga harus sangat diperhatikan penggunaan dayanya untuk beroperasi secara independent. Faktor yang mempengaruhi tingkat konsumsi dayanya adalah aktivitas module-module pada ESP development board-nya itu sendiri.

### Referensi:
- [1]Last Minute Engineers, ‘Insight Into ESP32 Sleep Modes & Their Power Consumption’, Lastminuteengineers.com. Accessed: Nov. 05, 2026. [Online]. Available: https://lastminuteengineers.com/esp32-sleep-modes-power-consumption/
- [2]JLCPCB, ‘ESP32 Power Consumption: Modes, Deep Sleep & Battery Life’, Jlcpcb.com. Accessed: Nov. 05, 2026. [Online]. Available: https://jlcpcb.com/blog/esp32-power-consumption-explained

2. **Jelaskan** secara singkat cara pengaruh CPU frequency pada penggunaan daya serta cara menggantinya pada ESP32! (10 poin)

Semakin tinggi frequency CPU semakin tinggi penggunaan dayanya secara proporsional. Frequency dapat diganti dengan function berikut `setCpuFrequencyMhz(uint32_t cpu_freq_mhz);`.

- [1]Last Minute Engineers, ‘Insight Into ESP32 Sleep Modes & Their Power Consumption’, Lastminuteengineers.com. Accessed: Nov. 05, 2026. [Online]. Available: https://lastminuteengineers.com/esp32-sleep-modes-power-consumption/
- [2]Khaled Magdy, ‘ESP32 Change CPU Speed (Clock Frequency) – DeepBlue’, DeepBlue. Accessed: Nov. 05, 2026. [Online]. Available: https://deepbluembedded.com/esp32-change-cpu-speed-clock-frequency/

3. **Jelaskan** mengenai Operating Mode yang didukung oleh ESP32, baik dari fitur / komponen yang bisa atau tidak bisa digunakan serta pengaruhnya pada konsumsi daya! (20 poin)

-  Active mode adalah ketika chip beroperasi pada kapasitas tertingginya. Seluruh komponen aktif pada mode ini seperti module WiFi, Bluetooth, ESP32 core, ULP processor, RTC controller, RTC memory, RTC peripherals dan digital peripherals. Power consumption-nya berada di range 95 - 240mA.
- Modem sleep mode adalah mode yang dapat tetap mengaktifkan koneksi wifi tetapi juga menghemat konsumsi dayanya dengan DTIM. Mode ini mengaktifkan semua komponen kecuali module WiFi dan module bluetooth pada sebagian besar waktu. Power consumption-nya berada di range 20 - 68mA.
- Light sleep mode adalah mode di mana clock akan memberhentikan sinyal ke peripheral yang tidak sedang digunakan dengan teknik clock gating. Pada mode ini semua komponen aktif kecuali module WiFi dan bluetooth. Kemudian khusus untuk ESP32 core and digital peripherals, di-pause module-nya dengan mekanisme clock gated. Power consumption-nya sekitar 0.8mA.
- Deep sleep mode adalah mode yang hanya mengaktifkan RTC controller, RTC peripherals, RTC memory dan ultra low power coprocessor dan memutus distribusi power ke CPU core, RAM dan digital peripherals. Power consumption-nya berada di angkan 10 - 150uA.
- Hibernation mode adalah mode yang hanya mengaktifkan RTC timer dengan clock yang lambat untuk membangunkan ESP32 ketika mencapai waktu yang telah di-set atau diprogram. Satu-satunya komponen yang aktif pada mode ini adalah RTC controller(timer) yang hanya mengonsumsi power sebesar 5uA.

### Referensi:
- [1]Last Minute Engineers, ‘Insight Into ESP32 Sleep Modes & Their Power Consumption’, Lastminuteengineers.com. Accessed: Nov. 05, 2026. [Online]. Available: https://lastminuteengineers.com/esp32-sleep-modes-power-consumption/
- [2]Circuit digest, ‘ESP32 Active Mode and Deep Sleep Mode Power Consumption Comparison’, circuitdigest.com. Accessed: Nov. 05, 2026. [Online]. Available: https://circuitdigest.com/microcontroller-projects/esp32-active-mode-and-deep-sleep-mode-power-consumption

4. _Jelaskan_ apa itu wake up source pada sleep mode ESP32 (20 poin)

Wake up source adalah sumber-sumber yang men-trigger ESP32 untuk wake up atau beroprasi. Bisa dari timer, touch pade atau external wake up.

### Referensi:
- [1]A. Prabhu, ‘In-Depth: ESP32 Deep Sleep & Wakeup Sources | Timer, Touch & External’, Last Minute Engineers. Accessed: Nov. 05, 2026. [Online]. Available: https://lastminuteengineers.com/esp32-deep-sleep-wakeup-sources/
- [2]Espressif, ‘Sleep Modes - ESP32 - — ESP-IDF Programming Guide V5.2.1 Documentation’, docs.espressif.com. Accessed: Nov. 05, 2026. [Online]. Available: https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/system/sleep_modes.html

5. Modifikasilah kode sederhana berikut sehingga bekerja dalam mode light sleep mode! (40 poin)

```cpp
#include <Arduino.h>
#include "esp_sleep.h"

TaskHandle_t counterTaskHandle = NULL;
int counter = 0;

void counterTask(void *parameter) {

  esp_sleep_enable_timer_wakeup(1000000);

  while (true) {
    counter++;
    Serial.printf("Count: %d\n", counter);

    Serial.flush();
    esp_light_sleep_start();
  }
}

void setup() {
  Serial.begin(115200);
  delay(5000);

  xTaskCreate(
    counterTask,
    "Counter Task",
    2048,
    NULL,
    1,
    &counterTaskHandle
  );
}

void loop() {
}
```

### Referensi:
- [1]S. Santos, ‘ESP32 Light Sleep Mode and Wake-Up Sources (Arduino IDE) | Random Nerd Tutorials’, Random Nerd Tutorials. Accessed: Nov. 05, 2026. [Online]. Available: https://randomnerdtutorials.com/esp32-light-sleep-arduino/
- [2]J. Lewis, ‘When Do You Use the Arduino’s Serial.Flush()? - Bald Engineer’, Bald Engineer. Accessed: Nov. 05, 2026. [Online]. Available: https://www.baldengineer.com/when-do-you-use-the-arduinos-to-use-serial-flush.html
- [3]Espressif, ‘Sleep Modes - ESP32 - — ESP-IDF Programming Guide V5.2.1 Documentation’, docs.espressif.com. Accessed: Nov. 05, 2026. [Online]. Available: https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/system/sleep_modes.html