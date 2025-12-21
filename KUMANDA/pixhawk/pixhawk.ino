#include <SoftwareSerial.h>

// --- AYARLAR ---
#define PPM_PIN 3
#define CHANNEL_COUNT 8
#define STR_TIMEOUT 1000

#define MIN_PWM 900
#define MAX_PWM 120

#define MIN_PPM 1100
#define MAX_PWM 1900


SoftwareSerial loraSerial(10, 11); // RX, TX

volatile uint16_t channels[CHANNEL_COUNT];
volatile bool ppmEnabled = false;

unsigned long lastRecvTime = 0;

void setup() {
  Serial.begin(115200);
  loraSerial.begin(9600);

  for (int i = 0; i < CHANNEL_COUNT; i++) channels[i] = MIN_PPM + (MAX_PPM - MIN_PPM) / 2;
  channels[2] = MIN_PPM;

  pinMode(PPM_PIN, OUTPUT);
  digitalWrite(PPM_PIN, LOW);

  cli();
  TCCR1A = 0;
  TCCR1B = 0;
  OCR1A = 100;
  TCCR1B |= (1 << WGM12);
  TCCR1B |= (1 << CS11);
  TIMSK1 |= (1 << OCIE1A);
  sei();

  Serial.println("Alici Hazir: LoRa -> PPM (D3)");
}

bool paketGecerliMi(String &p) {
  int v1 = p.indexOf(',');
  int v2 = p.indexOf(',', v1 + 1);
  int v3 = p.indexOf(',', v2 + 1);

  if (v1 == -1 || v2 == -1 || v3 == -1) return false;

  int vals[4];
  vals[0] = p.substring(0, v1).toInt();
  vals[1] = p.substring(v1 + 1, v2).toInt();
  vals[2] = p.substring(v2 + 1, v3).toInt();
  vals[3] = p.substring(v3 + 1).toInt();

  for (int i = 0; i < 4; i++) {
    if (vals[i] < MIN_PWM || vals[i] > MAX_PWM) return false;
  }

  // paket alıcıdan zaten map'li geliyor
  channels[0] = map(vals[0], MIN_PWM, MAX_PWM, MIN_PPM, MAX_PPM);
  channels[1] = map(vals[1], MIN_PWM, MAX_PWM, MIN_PPM, MAX_PPM);
  channels[2] = map(vals[2], MIN_PWM, MAX_PWM, MIN_PPM, MAX_PPM);
  channels[3] = map(vals[3], MIN_PWM, MAX_PWM, MIN_PPM, MAX_PPM);

  return true;
}

void loop() {
  if (loraSerial.available()) {
    String gelenPaket = loraSerial.readStringUntil('\n');

    if (paketGecerliMi(gelenPaket)) {
      lastRecvTime = millis();
      ppmEnabled = true;
    } else {
      continue;
      // ppmEnabled = false; // bozuk paket → PPM kes
    }
  }

  // Haberleşme tamamen kesildiyse
  if (millis() - lastRecvTime > STR_TIMEOUT) {
    ppmEnabled = false;
  }
}

// --- PPM ÜRETİCİ ---
ISR(TIMER1_COMPA_vect) {
  static boolean state = true;
  static uint8_t cur_chan = 0;
  static unsigned int calc_rest = 0;

  if (!ppmEnabled) {
    digitalWrite(PPM_PIN, LOW);
    return;
  }

  if (state) {
    digitalWrite(PPM_PIN, HIGH);
    OCR1A = 300 * 2;
    state = false;
  } else {
    digitalWrite(PPM_PIN, LOW);
    state = true;

    if (cur_chan < CHANNEL_COUNT) {
      OCR1A = (channels[cur_chan] - 300) * 2;
      calc_rest += channels[cur_chan];
      cur_chan++;
    } else {
      OCR1A = (22500 - calc_rest) * 2;
      calc_rest = 0;
      cur_chan = 0;
    }
  }
}
