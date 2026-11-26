"""Offline regression tests for the new observatory factory.

These use synthetic CRC-correct addresses: no real token or DEX is claimed.
"""
import base64
import binascii
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.scaffold_observatory import ProjectError, read_config, scaffold, raw_address

ROOT = Path(__file__).resolve().parents[1]
HAS_PILLOW = importlib.util.find_spec('PIL') is not None


def friendly(seed):
    raw = bytes([0x11, 0]) + bytes([seed]) * 32
    return base64.urlsafe_b64encode(raw + binascii.crc_hqx(raw, 0).to_bytes(2, "big")).decode()


class ScaffoldTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.config_path = self.base / "project.json"
        self.out = self.base / "new-observatory"
        self.config = {
            "slug": "sampletoken", "name": "Sample Token", "symbol": "SAMPLE",
            "master": friendly(23), "decimals": 6,
            "github": {"owner": "ExampleOrg", "repo": "SampleToken"},
            "primary_pool": friendly(38),
            "pools": [
                {"address": friendly(38), "dex": "stonfi", "quote": "TON", "fee": "1%"},
                {"address": friendly(39), "dex": "dedust", "quote": "TON"}
            ],
            "links": {"website": "https://example.org/sample", "telegram": "https://t.me/example"},
            "services": {friendly(99): "Verified example service"}
        }

        (self.base / "official-logo.webp").write_bytes(base64.b64decode(
            "UklGRi4AAABXRUJQVlA4ICIAAABwAQCdASoEAAQAAoBCJYwCdAFAAAD+9w1pV6vMptIhvQAA"))
        self.config.update(logo_file="official-logo.webp", logo_origin="token_metadata",
                             logo_source="https://example.org/token-logo.webp", flag_emoji="🍉")

    def save(self):
        self.config_path.write_text(json.dumps(self.config))

    def test_address_crc_and_input_guards(self):
        self.assertEqual(raw_address(friendly(23)), "0:" + "17" * 32)
        with self.assertRaises(ProjectError):
            raw_address(friendly(23)[:-1] + ("x" if friendly(23)[-1] != "x" else "y"))
        self.config["pools"][0]["quote"] = "USDT"
        self.save()
        with self.assertRaises(ProjectError):
            read_config(self.config_path)

    @unittest.skipUnless(HAS_PILLOW, "Pillow is installed only for scaffold QA")
    def test_clean_independent_export_builds_offline(self):
        project = json.loads((ROOT / "project.json").read_text())
        self.assertEqual(project["symbol"], "XROCK")
        self.assertEqual(project["decimals"], 9)
        self.assertEqual(project["branding"]["sectionFlag"]["catalogueKey"], "011")
        for args in ([sys.executable, "build.py"], [sys.executable, "verify.py"]):
            done = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=60)
            self.assertEqual(done.returncode, 0, done.stdout[-2000:] + done.stderr[-2000:])
        page = (ROOT / "index.html").read_text()
        self.assertIn(project["master"], page)
        self.assertIn("https://t.me/xRocketNews", page)
        self.assertTrue((ROOT / "data/snapshot.json").is_file())

    def test_refuse_overwrite_and_original_repo(self):
        self.save()
        with self.assertRaises(ProjectError):
            scaffold(self.config_path, ROOT)
        self.out.mkdir()
        (self.out / "important.txt").write_text("original")
        with self.assertRaises(ProjectError):
            scaffold(self.config_path, self.out)
        self.assertEqual((self.out / "important.txt").read_text(), "original")


if __name__ == "__main__":
    unittest.main()
