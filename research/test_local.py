"""Replay the private recording locally, without printing or storing its key."""
import os
from pathlib import Path
from local_key import bindkey
import unittest

root = Path(__file__).resolve().parents[1]
os.environ["PTX_BINDKEY"] = bindkey()
suite = unittest.defaultTestLoader.discover(str(root / "tests"))
raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
