"""Every test gets its own empty data folder and a reset sample switch."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))
from hookdna import store  # noqa: E402


class Fresh(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        os.environ["HOOKDNA_HOME"] = tmp.name
        store.demo = False
