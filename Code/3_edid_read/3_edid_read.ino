#include <Wire.h>

const int EEPROM_ADDR = 0x50;

void setup() {
  Serial.begin(115200);
  Wire.begin();

  for (int addr = 0; addr < 256; addr += 16) {
    Wire.beginTransmission(EEPROM_ADDR);
    Wire.write(addr);
    if (Wire.endTransmission() != 0) {
      Serial.println("Chip not answering");
      return;
    }
    Wire.requestFrom(EEPROM_ADDR, 16);
    for (int i = 0; i < 16; i++) {
      byte b = Wire.read();
      if (b < 0x10) Serial.print("0");
      Serial.print(b, HEX);
      Serial.print(" ");
    }
    Serial.println();
  }
}

void loop() {
}
