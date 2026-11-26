"""Regression checks for the generated, self-contained XROCK observatory."""
import json
import unittest
from pathlib import Path

from scripts.check_reference import check_reference

ROOT = Path(__file__).resolve().parents[1]


class IndependenceTests(unittest.TestCase):
    def test_factory_sources_remain_manifest_pinned(self):
        self.assertEqual(check_reference(), 13)
        self.assertNotIn('ludomanDev', (ROOT / 'reference/web/app.js').read_text())

    def test_generated_site_is_xrock_and_keeps_assets_local(self):
        project = json.loads((ROOT / 'project.json').read_text())
        page = (ROOT / 'index.html').read_text()
        self.assertEqual(project['symbol'], 'XROCK')
        self.assertEqual(project['master'], 'EQAVfEY2iKSpEkUhgFLFWAgHeSz2NH2XV-MvDuiKF5plSbsU')
        self.assertTrue((ROOT / 'data/snapshot.json').is_file())
        self.assertTrue((ROOT / 'web/project-logo.webp').is_file())
        self.assertTrue((ROOT / 'web/project-flag.webp').is_file())
        self.assertIn('xRocket Token', page)
        self.assertNotRegex(page, r'<script[^>]+src=["\']https?://')
        self.assertNotRegex(page, r'<link[^>]+href=["\']https?://[^"\']+\.css')


if __name__ == '__main__':
    unittest.main()
