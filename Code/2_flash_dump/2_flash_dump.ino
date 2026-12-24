// Reads the whole MX25L8006E flash (1 MB) and sends it to the laptop.
// Use with dump_flash.py. This sketch only reads: it never erases or writes.
//
// Wiring: chip 1 -> GPIO 5, 2 -> GPIO 19, 5 -> GPIO 23, 6 -> GPIO 18,
//         chip 3, 7, 8 -> 3.3 V, chip 4 -> GND

#include <SPI.h>

const int CS_PIN = 5;
const uint32_t FLASH_SIZE = 1048576;  // 2^20 bytes = 1 MB
const uint32_t BLOCK_SIZE = 256;

uint8_t block[BLOCK_SIZE];

// Checksum (CRC-32), so the laptop can tell if a byte got lost on the way
uint32_t updateCrc(uint32_t crc, uint8_t value) {
  crc ^= value;
  for (int i = 0; i < 8; i++) {
    if (crc & 1) crc = (crc >> 1) ^ 0xEDB88320;
    else crc = crc >> 1;
  }
  return crc;
}

// Command 0x9F: ask the chip who it is
void sendId() {
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x9F);
  for (int i = 0; i < 3; i++) Serial.write(SPI.transfer(0x00));
  digitalWrite(CS_PIN, HIGH);
}

// Command 0x03: read, followed by a 3-byte start address
void readBlock(uint32_t address) {
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x03);
  SPI.transfer((address >> 16) & 0xFF);
  SPI.transfer((address >> 8) & 0xFF);
  SPI.transfer(address & 0xFF);
  for (uint32_t i = 0; i < BLOCK_SIZE; i++) block[i] = SPI.transfer(0x00);
  digitalWrite(CS_PIN, HIGH);
}

void sendDump() {
  uint32_t crc = 0xFFFFFFFF;
  Serial.print("DUMP");
  sendId();
  for (uint32_t address = 0; address < FLASH_SIZE; address += BLOCK_SIZE) {
    readBlock(address);
    for (uint32_t i = 0; i < BLOCK_SIZE; i++) crc = updateCrc(crc, block[i]);
    Serial.write(block, BLOCK_SIZE);
  }
  crc = ~crc;
  for (int i = 0; i < 4; i++) Serial.write((uint8_t)((crc >> (8 * i)) & 0xFF));
  Serial.flush();
}

void setup() {
  Serial.begin(460800);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));  // 1 MHz, gentle for breadboard wires
}

void loop() {
  // Wait for the laptop to send the letter D, then dump the chip
  if (Serial.available() && Serial.read() == 'D') sendDump();
}
