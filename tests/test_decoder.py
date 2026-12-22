import json
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "custom_components/ptx_ble"))
from decoder import Decoder, parse, service_data

CASES = [
    ("0c4a00", "button_1", "press", None),
    ("0d4a00", "button_2", "press", None),
    ("0e4a00", "button_3", "press", None),
    ("1c4a00", "button_4", "press", None),
    ("0e4e00", "dial", "press", None),
    ("0c4e00", "dial", "rotate_right", 1),
    ("0d4e00", "dial", "rotate_left", -1),
]


class TestProtocol(unittest.TestCase):
    def test_observed_objects(self):
        for hex_data, *expected in CASES:
            self.assertEqual(parse(bytes.fromhex(hex_data)), tuple(expected))
        self.assertIsNone(parse(bytes.fromhex("0f4a00")))
        self.assertIsNone(parse(bytes.fromhex("0c4a01")))

    def test_truncated_ad(self):
        self.assertIsNone(service_data(bytes.fromhex("020106181695fe5859")))
        self.assertIsNone(service_data(b"\x00"))

    @unittest.skipUnless(os.getenv("PTX_BINDKEY"), "local capture requires PTX_BINDKEY")
    def test_actual_capture(self):
        rows = [json.loads(line) for line in
                (ROOT / "research/capture.jsonl").read_text().splitlines()]
        decoder = Decoder(rows[0]["mac"], bytes.fromhex(os.environ["PTX_BINDKEY"]))
        actual = []
        frames = []
        for row in rows[:136]:
            raw = bytes.fromhex(row["adv"])
            self.assertEqual(len(raw), row["length"])
            data = service_data(raw)
            frames.append(data)
            if result := decoder.feed(data):
                actual.append(result)
        expected = [0,0,1,2,3,3,0,4,5,6,5,5,6,0,0,0,5,5,5,4]
        self.assertEqual(actual, [
            (*CASES[case][1:], 0xe800 + i) for i, case in enumerate(expected, 8)
        ])
        self.assertEqual(decoder.stats, {"event":20, "duplicate":83, "ignored":33})
        for frame in reversed(frames):
            self.assertIsNone(decoder.feed(frame))

    def test_interleaved_proxies_and_wrap(self):
        address = "AA:BB:CC:DD:EE:FF"
        decoder = Decoder(address, bytes(16))

        def packet(sequence):
            counter = sequence.to_bytes(4, "little")
            header = bytes.fromhex("5859092c") + counter[:1] + decoder.mac
            nonce = decoder.mac + header[2:4] + counter
            payload = decoder.cipher.encrypt(nonce, bytes.fromhex("0c4a00"), b"\x11")
            return header + payload[:3] + counter[1:] + payload[3:]

        a, b, c = map(packet, (255, 256, 511))
        self.assertIsNone(decoder.feed(a[:-1] + bytes([a[-1] ^ 1])))
        self.assertEqual(decoder.stats["invalid_tag"], 1)
        self.assertEqual([x[-1] for p in (a,b,a,c,b,c) if (x := decoder.feed(p))],
                         [255, 256, 511])
        self.assertIsNone(Decoder("AA:BB:CC:DD:EE:00", bytes(16)).feed(a))
