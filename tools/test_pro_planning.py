"""The Pro planning copy must appear in all languages and only on intended pages."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import generate_site as site  # noqa: E402
from pro_planning_copy import PHOTO_SHARE_COPY, PRO_PLANNING_COPY  # noqa: E402


def page(key: str, locale: str) -> str:
    return (ROOT / site.PATHS[key][locale].lstrip("/") / "index.html").read_text(encoding="utf-8")


class ProPlanningCopyTest(unittest.TestCase):
    def test_home_and_pricing_show_both_helpers_in_each_language(self):
        self.assertEqual(set(PRO_PLANNING_COPY), set(site.LOCALES))
        for locale, entries in PRO_PLANNING_COPY.items():
            with self.subTest(locale=locale):
                home = page("home", locale)
                pricing = page("pricing", locale)
                pro_home = home.split('id="rodinka-pro"', 1)[1].split("</section>", 1)[0]
                pro_price = pricing.split('aria-labelledby="plan-pro"', 1)[1].split("</article>", 1)[0]
                free_price = pricing.split('aria-labelledby="plan-free"', 1)[1].split("</article>", 1)[0]
                for bullet, heading, detail in entries:
                    self.assertIn(f"<li>{site.esc(bullet)}</li>", pro_home)
                    self.assertIn(f"<li>{site.esc(bullet)}</li>", pro_price)
                    self.assertNotIn(site.esc(bullet), free_price)
                    self.assertIn(f"<h3>{site.esc(heading)}</h3>", pricing)
                    self.assertIn(f"<p>{site.esc(detail)}</p>", pricing)
                    self.assertNotIn(site.esc(heading), page("refunds", locale))
                self.assertIn("Google", entries[1][2])
                self.assertIn("Microsoft 365", entries[1][2])

    def test_pending_photo_share_copy_is_not_rendered(self):
        self.assertEqual(set(PHOTO_SHARE_COPY), set(site.LOCALES))
        for locale, (title, manual, ai) in PHOTO_SHARE_COPY.items():
            for key in ("home", "pricing"):
                if key == "pricing" and site.PHOTO_SHARE_MARKETING_ENABLED:
                    self.assertIn(title, page(key, locale))
                else:
                    self.assertNotIn(title, page(key, locale))
            with patch.object(site, "PHOTO_SHARE_MARKETING_ENABLED", True):
                rendered = site.render_info("pricing", locale)
                self.assertIn(f"<h3>{site.esc(title)}</h3>", rendered)
                self.assertIn(f"<p>{site.esc(manual + ai)}</p>", rendered)
                self.assertNotIn(title, site.render_home_pro(locale))
