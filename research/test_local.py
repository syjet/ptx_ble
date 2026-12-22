"""Replay the private recording locally, without printing or storing its key."""
import os
from pathlib import Path
import re
import unittest

root = Path(__file__).resolve().parents[1]
yaml = (root.parent / "co2-ble-v2.yaml").read_text()
os.environ["PTX_BINDKEY"] = re.search(r'const char \*k = "([0-9a-f]{32})"', yaml)[1]
suite = unittest.defaultTestLoader.discover(str(root / "tests"))
raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
