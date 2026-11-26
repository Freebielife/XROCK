"""Project-specific regression checks for the generated XROCK site."""
import json
import tempfile
import unittest
from pathlib import Path

from scripts.scaffold_observatory import ProjectError, read_config
from tests.test_scaffold import friendly

ROOT = Path(__file__).resolve().parents[1]


class CustomizationTests(unittest.TestCase):
    def setUp(self):
        self.project = json.loads((ROOT / 'project.json').read_text())
        self.page = (ROOT / 'index.html').read_text()
        self.app = (ROOT / 'web/app.js').read_text()

    def test_project_identity_and_links_are_xrock_specific(self):
        self.assertEqual(self.project['name'], 'xRocket Token')
        self.assertEqual(self.project['links']['telegram'], 'https://t.me/xRocketNews')
        self.assertEqual(self.project['links']['website'], 'https://xrocket.tg')
        self.assertIn('https://t.me/xRocketNews', self.page)
        self.assertNotIn('the1000project', self.page)

    def test_flag_and_token_logo_are_shipped_as_local_assets(self):
        self.assertEqual(self.project['branding']['sectionFlag']['catalogueKey'], '011')
        self.assertEqual(self.project['branding']['hero']['origin'], 'token_metadata')
        for asset in ('web/project-flag.webp', 'web/project-logo.webp'):
            self.assertTrue((ROOT / asset).is_file())
        self.assertIn('data:image/webp;base64,', self.page)

    def test_generated_interface_has_no_remote_runtime_framework_or_project_storage(self):
        self.assertNotIn('https://cdn.jsdelivr.net/npm/', self.page)
        self.assertNotIn('https://unpkg.com/', self.page)
        self.assertIn('observatory-xrock-', self.app)

    def test_scaffold_config_rejects_invalid_badge_proofs(self):
        cfg = dict(self.project)
        cfg['badges'] = [{
            'id': 'og', 'label': 'Wrong', 'description_ru': 'x',
            'description_en': 'x', 'criteria': [
                {'type': 'nft_collection', 'collection': friendly(40)}]}]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'project.json'
            path.write_text(json.dumps(cfg))
            with self.assertRaises(ProjectError):
                read_config(path)


if __name__ == '__main__':
    unittest.main()
