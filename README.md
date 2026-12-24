# Reading the memory chips of a dead monitor with an ESP32

I took the main board out of a broken Lenovo monitor, desoldered its three memory chips and read them with an ESP32. Together, they told me which monitor it was, what runs inside it and when it was made.

![Overview of the project](Photos/overview.jpg)

**Full report:** [English (PDF)](Report/Monitor_chips_report_EN.pdf) | [Français (PDF)](Report/Monitor_chips_rapport_FR.pdf)

## What was on the chips

| Chip | Type | Bus | Contents |
|---|---|---|---|
| MX25L8006E | Flash, 1 MB | SPI | Firmware of the monitor |
| 24C02 (U504) | EEPROM, 256 bytes | I²C | Identity card (EDID) for HDMI |
| 24C02 (U101) | EEPROM, 256 bytes | I²C | Identity card (EDID) for VGA |

- **Model:** Lenovo C24-25, found in all three chips
- **Main processor:** Realtek RTD2513AR, named in the firmware and visible on the board
- **Software date:** 23 June 2020
- **Made in:** week 34 of 2020
- **Screen:** 1920 × 1080, up to 75 Hz
- **On-screen menu:** stored in the monitor's own letter code instead of ASCII, then decoded. It even has a typo in Spanish: "eatá" instead of "está".

## Wiring

The chips sit in a 150 mil SOP8 socket on a breadboard. Everything runs on 3.3 V.

| Pin | Flash (SPI) | ESP32 | 24C02 (I²C) | ESP32 |
|---|---|---|---|---|
| 1 | Chip select | GPIO 5 | A0 | GND |
| 2 | Data out | GPIO 19 | A1 | GND |
| 3 | Write protect | 3.3 V | A2 | GND |
| 4 | Ground | GND | Ground | GND |
| 5 | Data in | GPIO 23 | SDA | GPIO 21 |
| 6 | Clock | GPIO 18 | SCL | GPIO 22 |
| 7 | Hold | 3.3 V | Write protect | 3.3 V |
| 8 | Power | 3.3 V | Power | 3.3 V |

## Code

| Folder | What it does |
|---|---|
| [1_flash_read_id](Code/1_flash_read_id) | Asks the flash for its ID (`C2 20 14`) |
| [2_flash_dump](Code/2_flash_dump) | Copies the whole flash to a file on the computer |
| [3_edid_read](Code/3_edid_read) | Prints the 256 bytes of a 24C02 |
| [4_decode_menu](Code/4_decode_menu) | Decodes the menu text found in the firmware |

To copy a flash chip, upload `2_flash_dump.ino`, close the Serial Monitor, then run this in the `2_flash_dump` folder (replace `COM6` with your port):

```
python -m pip install pyserial
python dump_flash.py COM6
```

The script checks the chip ID, reads the chip twice and saves the file only if both reads match. It only reads: nothing on the chip is changed. It is written for the MX25L8006E, so another chip needs a different ID and size.

## Other folders

- **Dumps:** the contents of the two EDID chips, and the readable text found in the firmware
- **Photos** and **Screenshots:** the board, the chips, the wiring and the results

The firmware file itself is not included, because it belongs to its manufacturer. The last 4 KB of the flash are left out of the text list, because they may contain data specific to this device.

## About

Made by Abdelhak Benmesbah, with some help from AI along the way. The Python scripts were written by AI.
