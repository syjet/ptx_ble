"""Decode authenticated X6 MiBeacon service data independently of HA."""
from collections import Counter, OrderedDict
from time import monotonic

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESCCM

UUID = "0000fe95-0000-1000-8000-00805f9b34fb"


def service_data(raw):
    """Extract FE95 from a sequence of BLE AD structures."""
    pos = 0
    while pos < len(raw):
        size = raw[pos]
        end = pos + 1 + size
        if not size or end > len(raw):
            return None
        if size >= 3 and raw[pos + 1:pos + 4] == b"\x16\x95\xfe":
            return bytes(raw[pos + 4:end])
        pos = end
    return None


class Decoder:
    """One instance per remote, shared by every scanner."""

    def __init__(self, address, key):
        self.mac = bytes.fromhex(address.replace(":", ""))[::-1]
        self.cipher = AESCCM(key, tag_length=4)
        self.seen = OrderedDict()
        self.stats = Counter()

    def feed(self, data):
        if (
            not data
            or len(data) != 21
            or data[:4] != b"\x58\x59\x09\x2c"
            or data[5:11] != self.mac
        ):
            self.stats["ignored"] += 1
            return None
        now = monotonic()
        while self.seen and now - next(iter(self.seen.values())) > 60:
            self.seen.popitem(last=False)
        if data in self.seen:
            self.stats["duplicate"] += 1
            return None
        nonce = self.mac + data[2:5] + data[-7:-4]
        try:
            plain = self.cipher.decrypt(nonce, data[11:-7] + data[-4:], b"\x11")
        except InvalidTag:
            self.stats["invalid_tag"] += 1
            return None
        self.seen[data] = now
        if len(self.seen) > 1024:
            self.seen.popitem(last=False)
        action = parse(plain)
        self.stats["event" if action else "unknown"] += 1
        if action:
            return (*action, int.from_bytes(nonce[-4:], "little"))
        return None


PRESS = {
    bytes.fromhex("0c4a00"): "button_1",
    bytes.fromhex("0d4a00"): "button_2",
    bytes.fromhex("0e4a00"): "button_3",
    bytes.fromhex("1c4a00"): "button_4",
    bytes.fromhex("0e4e00"): "dial",
}


def parse(plain):
    if plain in PRESS:
        return PRESS[plain], "press", None
    if plain == b"\x0c\x4e\x00":
        return "dial", "rotate_right", 1
    if plain == b"\x0d\x4e\x00":
        return "dial", "rotate_left", -1
    return None
