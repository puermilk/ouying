import os
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src", "ouying", "app"))

from store import Cache  # noqa: E402


class CacheTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="ouying-cache-")
        self.cache = Cache(os.path.join(self.dir, "cache.db"))

    def tearDown(self):
        self.cache.close()
        for name in os.listdir(self.dir):
            try:
                os.remove(os.path.join(self.dir, name))
            except OSError:
                pass
        os.rmdir(self.dir)

    def test_set_get(self):
        self.cache.set("k", {"a": 1}, 60)
        self.assertEqual(self.cache.get("k"), {"a": 1})

    def test_expiry(self):
        self.cache.set("k", "v", 1)
        time.sleep(1.1)
        self.assertIsNone(self.cache.get("k"))

    def test_clear_and_size(self):
        self.cache.set("a", "x" * 100, 60)
        self.assertGreater(self.cache.size(), 0)
        self.cache.clear()
        self.assertEqual(self.cache.size(), 0)
        self.assertIsNone(self.cache.get("a"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
