#include <SPI.h>
const int CS_PIN=5;

void setup() {
 Serial.begin(115200);
 pinMode(CS_PIN, OUTPUT);
 digitalWrite(CS_PIN, HIGH);
 SPI.begin();
 digitalWrite(CS_PIN, LOW);
 SPI.transfer(0x9F);
 byte manufacturer = SPI.transfer(0x00);
 byte memory_type = SPI.transfer(0x00);
 byte capacity = SPI.transfer(0x00);

digitalWrite(CS_PIN, HIGH);

Serial.print("Manufacturer: 0x");
Serial.println(manufacturer, HEX);
Serial.print("Memory type: 0x");
Serial.println(memory_type, HEX);
Serial.print("Capacity: 0x");
Serial.println(capacity, HEX);
}

void loop() {
  // put your main code here, to run repeatedly:

}
