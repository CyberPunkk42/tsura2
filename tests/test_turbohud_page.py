"""The TurboHUD guide renders without a database and its pictures exist."""

import os
import re
import unittest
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

    def test_page_links_and_pictures(self):
        response = self.client.get("/turbohud")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("https://github.com/CyberPunkk42/TurboHUD/releases/latest", html)
        for anchor in re.findall(r'href="#([\w-]+)"', html):
            self.assertIn(f'id="{anchor}"', html)
        pictures = set(re.findall(r'src="(/static/img/turbohud/[^"]+)"', html))
        self.assertEqual(len(pictures), 4)
        for picture in pictures:
            with self.client.get(picture) as found:
                self.assertEqual(found.status_code, 200, picture)


if __name__ == "__main__":
    unittest.main()
