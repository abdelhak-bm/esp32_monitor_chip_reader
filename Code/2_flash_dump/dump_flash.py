"""Save the monitor's flash chip to a file, then list the readable text in it.

1. Upload 2_flash_dump.ino and CLOSE the Serial Monitor
2. pip install pyserial
3. python dump_flash.py COM6

Creates monitor_flash.bin (the firmware) and monitor_strings.txt (text found).
"""
import re
import sys
import time
import zlib

import serial

PORT = sys.argv[1] if len(sys.argv) > 1 else "COM6"
BAUD = 460800
SIZE = 1048576
EXPECTED_ID = bytes([0xC2, 0x20, 0x14])


def read_exactly(ser, count, progress=False):
    data = bytearray()
    while len(data) < count:
        chunk = ser.read(min(4096, count - len(data)))
        if not chunk:
            sys.exit(f"\nThe ESP32 stopped sending after {len(data)} bytes. Press EN and try again.")
        data += chunk
        if progress:
            print(f"\r  {100 * len(data) // count}%", end="", flush=True)
    if progress:
        print()
    return bytes(data)


def dump(ser):
    ser.reset_input_buffer()
    ser.write(b"D")
    seen = b""
    while not seen.endswith(b"DUMP"):
        byte = ser.read(1)
        if not byte:
            sys.exit("No answer from the ESP32. Is 2_flash_dump.ino uploaded, and is this the right port?")
        seen = (seen + byte)[-4:]

    chip_id = read_exactly(ser, 3)
    print("  Chip ID:", chip_id.hex(" ").upper())
    if chip_id != EXPECTED_ID:
        sys.exit("Expected C2 20 14. Unplug the USB, then check the wires and the socket.")

    data = read_exactly(ser, SIZE, progress=True)
    crc = int.from_bytes(read_exactly(ser, 4), "little")
    if zlib.crc32(data) != crc:
        sys.exit("Some bytes got lost over USB. Run it again.")
    return data


try:
    ser = serial.Serial(PORT, BAUD, timeout=5)
except serial.SerialException as error:
    sys.exit(f"Can't open {PORT}: {error}\nClose the Serial Monitor and check the port name.")

with ser:
    time.sleep(2)  # opening the port can restart the ESP32
    print("First read")
    first = dump(ser)
    print("Second read, to compare")
    second = dump(ser)

if first != second:
    sys.exit("The two reads are different, so a wire is probably loose. Nothing was saved.")

if len(set(first)) == 1:
    print(f"Warning: every byte is 0x{first[0]:02X}, so the chip is blank or not being read.")

with open("monitor_flash.bin", "wb") as f:
    f.write(first)

strings = [(m.start(), m.group().decode("ascii")) for m in re.finditer(rb"[ -~]{6,}", first)]
with open("monitor_strings.txt", "w", encoding="utf-8") as f:
    for offset, text in strings:
        f.write(f"0x{offset:06X}  {text}\n")

print("\nBoth reads match. Saved monitor_flash.bin")
print(f"Empty space (0xFF): {100 * first.count(0xFF) / SIZE:.1f}%")
print(f"Pieces of text found: {len(strings)}, saved in monitor_strings.txt")
