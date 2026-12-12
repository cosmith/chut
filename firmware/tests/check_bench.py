"""Inspect the actual RP2350 UF2 payload and USB descriptors before flashing."""
from pathlib import Path
import struct
import subprocess
import sys

elf = Path(sys.argv[1])
symbols = subprocess.check_output(["arm-none-eabi-nm", "-S", elf], text=True)
assert not any(name in symbols for name in ("tud_hid_", "hidd_", "ptt_"))
image = elf.with_suffix(".bin").read_bytes()
uf2 = elf.with_suffix(".uf2").read_bytes()
assert len(uf2) % 512 == 0
flash = bytearray()
for offset in range(0, len(uf2), 512):
    block = uf2[offset:offset+512]
    magic, magic2, flags, address, size, number, count, family = struct.unpack_from("<8I", block)
    assert (magic, magic2) == (0x0A324655, 0x9E5D5157)
    assert block[-4:] == b"0o\xb1\x0a"
    if offset == 0 and family == 0xe48bff57 and address == 0x10ffff00:
        continue  # picotool RP2350 workaround block
    assert family == 0xe48bff59  # RP2350 ARM Secure
    assert size == 256 and number == len(flash) // 256
    assert address == 0x10000000 + len(flash)
    flash.extend(block[32:32+size])
assert flash[:len(image)] == image
assert b"Chut Test\x00" in image

def descriptor(symbol):
    line, = [line for line in symbols.splitlines() if line.endswith(" " + symbol)]
    address, length, _, _ = line.split()
    start = int(address, 16) - 0x10000000
    return image[start:start+int(length, 16)]

device = descriptor("desc_device")
assert device[8:12] == bytes.fromhex("fe ca 32 4d") and device[17] == 1
cfg = descriptor("desc_configuration")
assert int.from_bytes(cfg[2:4], "little") == len(cfg) and cfg[4] == 4
interfaces = []
while cfg:
    size, kind = cfg[:2]
    assert 2 <= size <= len(cfg)
    if kind == 4:
        interfaces.append((cfg[2], cfg[3], cfg[5]))
    cfg = cfg[size:]
assert interfaces == [(0, 0, 1), (1, 0, 1), (1, 1, 1), (2, 0, 2), (3, 0, 10)]
print("Chut Test UF2 matches binary, UAC2 + CDC only, no HID or PTT symbols")
