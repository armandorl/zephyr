#!/usr/bin/env python3
import struct

# ------------------------------------------------------------
# DCD command builders
# ------------------------------------------------------------

def write_data(address, value, params=0x14):
    """
    Build a WriteData command (TAG = 0xCC)
    Length is always 0x000C for 1 address/value pair.
    """
    tag = 0xCC
    length = 0x000C
    return struct.pack(">BHB", tag, length, params) + \
           struct.pack(">I", address) + \
           struct.pack(">I", value)


def check_data(address, mask, params=0x14, counter=0):
    """
    Build a CheckData command (TAG = 0xCF)
    Length depends on the counter.
    """
    tag = 0xCF
    if counter != 0:
        length = 0x0010
    else:
        length = 0x000C
    pack = struct.pack(">BHB", tag, length, params) + \
           struct.pack(">I", address) + \
           struct.pack(">I", mask)

    if counter != 0:
        struct.pack(">I", counter)

    return pack



# ------------------------------------------------------------
# Build full DCD
# ------------------------------------------------------------

def build_dcd(commands):
    """
    Build full DCD binary:
    - Header (TAG=D2, length, version=0x60)
    - Commands
    - IV (12 bytes)
    - GMAC (16 bytes)
    """
    dcd_data = b"".join(commands)

    # Header length = header(4 bytes) + commands length
    header_length = 4 + len(dcd_data)

    header = struct.pack(">BHB", 0xD2, header_length, 0x60)

    # Dummy IV + GMAC (ROM will verify)
    #iv = b"\x00" * 12
    #gmac = b"\x00" * 16

    return header + dcd_data


# ------------------------------------------------------------
# SRAM initialization commands
# ------------------------------------------------------------
commands = [
    # SRAM 0
    write_data(0x4019C00C, 0x00000001),
    write_data(0x4019C000, 0x00000001),
    check_data(0x4019C00C, 0x00000001),

    # SRAM 1
    write_data(0x401A000C, 0x00000001),
    write_data(0x401A0000, 0x00000001),
    check_data(0x401A000C, 0x00000001),

    # Standby SRAM
    write_data(0x4402800C, 0x00000001),
    write_data(0x44028000, 0x00000001),
    check_data(0x4402800C, 0x00000001),
]

# ------------------------------------------------------------
# Write binary file
# ------------------------------------------------------------

dcd_bin = build_dcd(commands)

with open("dcd.bin", "wb") as f:
    f.write(dcd_bin)

print("Generated dcd.bin ({} bytes)".format(len(dcd_bin)))

