#include <SoftwareSerial.h>
#include "sbus.h"

#define MIN_PWM 900
#define MAX_PWM 120

#define MIN_PPM 1100
#define MAX_PWM 1900


// LoRa Pinleri (Normal bağlantın)
SoftwareSerial loraSerial(10, 11); 

// SBUS Çıkışı için SoftwareSerial (D2 RX, D3 TX)
// Üçüncü parametre olan 'true', sinyali YAZILIMSAL OLARAK TERSLER (Inverted).
SoftwareSerial sbusSerial(2, 3, true); 

bfs::SbusTx sbus(&sbusSerial); // SBUS'ı artık D3 pinine yönlendirdik
bfs::SbusData data;

void setup() {
  loraSerial.begin(9600);
  sbusSerial.begin(100000); // SBUS hızı
  
  // Başlangıç değerleri
  for (int i = 0; i < 16; i++) data.ch[i] = 1500;
}

void loop() {
  if (loraSerial.available()) {
    String paket = loraSerial.readStringUntil('\n');
    int v1 = paket.indexOf(',');
    int v2 = paket.indexOf(',', v1 + 1);
    int v3 = paket.indexOf(',', v2 + 1);

    if (v1 != -1 && v2 != -1 && v3 != -1) {
      data.ch[0] = map(paket.substring(0, v1).toInt(), MIN_PWM, MAX_PWM, MIN_PPM, MAX_PPM);
      data.ch[1] = map(paket.substring(v1 + 1, v2).toInt(), MIN_PWM, MAX_PWM, MIN_PPM, MAX_PPM);
      data.ch[2] = map(paket.substring(v2 + 1, v3).toInt(), MIN_PWM, MAX_PWM, MIN_PPM, MAX_PPM);
      data.ch[3] = map(paket.substring(v3 + 1).toInt(), MIN_PWM, MAX_PWM, MIN_PPM, MAX_PPM);
      
      sbus.data(data);
      sbus.Write();
    }
  }
}
