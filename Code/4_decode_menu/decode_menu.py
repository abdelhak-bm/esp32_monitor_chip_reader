"""Decode the on-screen menu text found in the monitor firmware.

The menu does not use ASCII: each letter is a number in the monitor's own font.
    A to W  ->  ASCII code minus 38
    X to Z  ->  ASCII code minus 37
    a to w  ->  ASCII code minus 43
    x to z  ->  ASCII code minus 42
W and w are drawn with two symbols, so the letters after them move by one.
M and m are followed by an empty symbol (0x00). 0xFF ends each text.

Usage: python decode_menu.py monitor_flash.bin
"""
import sys

START, END = 0x2030, 0x5250   # part of the firmware that holds the menu


def letter(code):
    if 0x1B <= code <= 0x31:
        return chr(code + 38)
    if 0x33 <= code <= 0x35:
        return chr(code + 37)
    if 0x36 <= code <= 0x4C:
        return chr(code + 43)
    if 0x4E <= code <= 0x50:
        return chr(code + 42)
    if code in (0x00, 0x32, 0x4D):   # second half of a wide letter
        return ""
    if code == 0x01:
        return " "
    return "?"                 # accents, digits and other alphabets


data = open(sys.argv[1], "rb").read()
position = START
for raw in data[START:END].split(b"\xff"):
    text = "".join(letter(code) for code in raw).strip()
    if len(text) >= 3 and text.count("?") * 4 <= len(text):
        print(f"0x{position:06X}  {text}")
    position += len(raw) + 1
