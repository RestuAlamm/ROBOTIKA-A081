// --- PIN MOTOR KIRI (BTS7960) ---
const int pin_RPWM_Kiri = 5;   
const int pin_LPWM_Kiri = 6;   
const int pin_EN_Kiri   = 7;

// --- PIN MOTOR KANAN (BTS7960) ---
const int pin_RPWM_Kanan = 3;  
const int pin_LPWM_Kanan = 11;
const int pin_EN_Kanan   = 8;

// Kecepatan (0 - 255)
const int SPEED_MAJU  = 110;
const int SPEED_BELOK = 95;

unsigned long waktuPerintahTerakhir = 0;
const unsigned long TIMEOUT_FAILSAFE = 500; 

void setup() {
  Serial.begin(115200);

  pinMode(pin_RPWM_Kiri, OUTPUT);
  pinMode(pin_LPWM_Kiri, OUTPUT);
  pinMode(pin_EN_Kiri, OUTPUT);

  pinMode(pin_RPWM_Kanan, OUTPUT);
  pinMode(pin_LPWM_Kanan, OUTPUT);
  pinMode(pin_EN_Kanan, OUTPUT);

  stopMotor();
  Serial.println("Arduino UGV Skid-Steer (Mode Serial AI) Siap!");
}

void aturSatuSisi(int speed, int pinMaju, int pinMundur, int pinEN) {
  if (speed == 0) {
    digitalWrite(pinEN, LOW);
    analogWrite(pinMaju, 0);
    analogWrite(pinMundur, 0);
  } else if (speed > 0) {
    digitalWrite(pinEN, HIGH);
    analogWrite(pinMaju, constrain(speed, 0, 255));
    analogWrite(pinMundur, 0);
  } else {
    digitalWrite(pinEN, HIGH);
    analogWrite(pinMaju, 0);
    analogWrite(pinMundur, constrain(-speed, 0, 255));
  }
}

void stopMotor() {
  aturSatuSisi(0, pin_RPWM_Kiri, pin_LPWM_Kiri, pin_EN_Kiri);
  aturSatuSisi(0, pin_RPWM_Kanan, pin_LPWM_Kanan, pin_EN_Kanan);
}

void loop() {
  if (Serial.available() > 0) {
    char cmd = Serial.read();
    waktuPerintahTerakhir = millis();

    if (cmd == 'F') {        // MAJU
      aturSatuSisi(SPEED_MAJU, pin_RPWM_Kiri, pin_LPWM_Kiri, pin_EN_Kiri);
      aturSatuSisi(SPEED_MAJU, pin_RPWM_Kanan, pin_LPWM_Kanan, pin_EN_Kanan);
    } 
    else if (cmd == 'B') {   // MUNDUR
      aturSatuSisi(-SPEED_MAJU, pin_RPWM_Kiri, pin_LPWM_Kiri, pin_EN_Kiri);
      aturSatuSisi(-SPEED_MAJU, pin_RPWM_Kanan, pin_LPWM_Kanan, pin_EN_Kanan);
    } 
    else if (cmd == 'L') {   // BELOK KIRI (Pivot)
      aturSatuSisi(-SPEED_BELOK, pin_RPWM_Kiri, pin_LPWM_Kiri, pin_EN_Kiri);
      aturSatuSisi(SPEED_BELOK, pin_RPWM_Kanan, pin_LPWM_Kanan, pin_EN_Kanan);
    } 
    else if (cmd == 'R') {   // BELOK KANAN (Pivot)
      aturSatuSisi(SPEED_BELOK, pin_RPWM_Kiri, pin_LPWM_Kiri, pin_EN_Kiri);
      aturSatuSisi(-SPEED_BELOK, pin_RPWM_Kanan, pin_LPWM_Kanan, pin_EN_Kanan);
    } 
    else if (cmd == 'S') {   // STOP
      stopMotor();
    }
  }

  // Failsafe
  if (millis() - waktuPerintahTerakhir > TIMEOUT_FAILSAFE) {
    stopMotor();
  }
}
