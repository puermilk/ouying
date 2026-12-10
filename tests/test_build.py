import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import build_fpk  # noqa: E402


class BuildTest(unittest.TestCase):
    def test_platform(self):
        self.assertEqual(build_fpk.normalize_platform("X86"), "x86")
        self.assertEqual(build_fpk.normalize_platform("arm"), "arm")
        self.assertEqual(build_fpk.normalize_platform("all"), "all")
        with self.assertRaises(ValueError):
            build_fpk.normalize_platform("mips")

    def test_output_name(self):
        self.assertEqual(build_fpk.output_name("0.1.0", "x86"), "ouying-0.1.0-x86.fpk")
        self.assertEqual(build_fpk.output_name("0.1.0", "arm"), "ouying-0.1.0-arm.fpk")

    def test_render_manifest(self):
        src = "appname = ouying\nversion = 0.0.1\nplatform = x86\nchecksum = old\n"
        out = build_fpk.render_manifest(src, "0.1.0", "arm", "abc123")
        self.assertIn("version               = 0.1.0", out)
        self.assertIn("platform              = arm", out)
        self.assertIn("checksum              = abc123", out)
        self.assertNotIn("checksum = old", out)
        self.assertEqual(out.count("checksum"), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
