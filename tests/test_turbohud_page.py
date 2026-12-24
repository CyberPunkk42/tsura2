"""The TurboHUD guide renders without a database and its pictures exist."""

import os
import re
import unittest
from pathlib import Path
from unittest.mock import patch

from tsura.app import create_app
from tsura.app.extensions import db_pool


class TurboHudPageTests(unittest.TestCase):
    def setUp(self):
        env = {
            "TSU_HOTLAPPING_POSTGRES_URL": "postgresql://unused",
            "TSURA_SECRET_KEY": "test",
            "TSURA_BASE_URL": "http://localhost:5000",
        }
        with patch.dict(os.environ, env), patch.object(db_pool, "init_app"):
            self.client = create_app().test_client()

    def test_pages_links_and_pictures(self):
        for page in ("/turbohud", "/turbohud/gallery", "/turbohud/sections", "/turbohud/pit-crew"):
            with self.subTest(page=page):
                response = self.client.get(page)
                self.assertEqual(response.status_code, 200)
                html = response.get_data(as_text=True)
                for anchor in re.findall(r'href="#([\w-]+)"', html):
                    self.assertIn(f'id="{anchor}"', html)
                files = set(re.findall(r'(?:src|href)="(/static/[^"]*turbohud[^"]+)"', html))
                self.assertGreater(len(files), 3)
                for file in files:
                    with self.client.get(file) as found:
                        self.assertEqual(found.status_code, 200, file)

    def test_changelog_has_the_newest_release_on_top(self):
        html = self.client.get("/turbohud/changelog").get_data(as_text=True)
        versions = re.findall(r"(?:<h2[^>]*>|<summary>)(\d[\d.]+)", html)
        numbers = [tuple(map(int, version.split("."))) for version in versions]
        self.assertGreater(len(numbers), 1)
        self.assertEqual(numbers, sorted(numbers, reverse=True))

    def test_guide_leads_to_the_download(self):
        html = self.client.get("/turbohud").get_data(as_text=True)
        self.assertIn("https://github.com/CyberPunkk42/TurboHUD/releases/latest", html)

    def test_every_picture_is_used(self):
        used = "".join(
            self.client.get(page).get_data(as_text=True)
            for page in ("/turbohud", "/turbohud/gallery", "/turbohud/sections")
        )
        folder = Path(__file__).resolve().parents[1] / "tsura/app/static/img/turbohud"
        for picture in folder.rglob("*.webp"):
            name = picture.relative_to(folder).as_posix()
            self.assertTrue(name in used, name)


if __name__ == "__main__":
    unittest.main()
