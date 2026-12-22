"""Access the local research key without requiring a decoder on the ESP."""
import os
from pathlib import Path
import re


def bindkey():
    if key := os.getenv("PTX_BINDKEY"):
        return key
    backup = Path(__file__).resolve().parents[2] / ".esphome/ptx-rollback-20261222/co2-ble-v2.yaml"
    path = Path(os.getenv("PTX_LEGACY_YAML", backup))
    if path.is_file():
        match = re.search(r'const char \*k = "([0-9a-fA-F]{32})"', path.read_text())
        if match:
            return match[1]
    raise SystemExit("Set PTX_BINDKEY or PTX_LEGACY_YAML for private recording tests")
