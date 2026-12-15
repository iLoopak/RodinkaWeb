"""Release notes are localized, linkable and inert with either gate closed."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import generate_site as site  # noqa: E402
import release_news_copy as news  # noqa: E402


class ReleaseNewsTest(unittest.TestCase):
    def test_committed_edition_respects_both_gates(self):
        for locale, path in news.PATHS.items():
            with self.subTest(locale=locale):
                self.assertEqual((ROOT / path.strip("/") / "index.html").is_file(), news.RELEASE_NEWS_PUBLISHED)
                for page in (site.render_home(locale), site.render_info("pricing", locale), site.render_topic("calendar", locale)):
                    self.assertEqual(f'href="{path}' in page, news.RELEASE_NEWS_PUBLISHED)

    def test_gates_keep_launch_and_outbound_independent(self):
        for locale, path in news.PATHS.items():
            with self.subTest(locale=locale):
                landmark = site.esc(news.COPY[locale]["feed_benefit"])
                with patch.object(news, "RELEASE_NEWS_PUBLISHED", False), patch.object(news, "OUTBOUND_CALENDAR_PUBLISHED", True):
                    self.assertNotIn(path, site.render_sitemap())
                    self.assertNotIn(path, site.render_llms_txt())
                    self.assertNotIn(landmark, site.render_plans(locale))
                with patch.object(news, "RELEASE_NEWS_PUBLISHED", True), patch.object(news, "OUTBOUND_CALENDAR_PUBLISHED", False):
                    html = site.render_release_news(locale)
                    for identifier in ("photo-share", "smart-quick-add", "work-availability"):
                        self.assertIn(f'id="{identifier}"', html)
                    self.assertNotIn('id="calendar-feed"', html)
                    self.assertNotIn(landmark, site.render_plans(locale))
                    self.assertIn(f'<loc>{site.SITE_URL}{path}</loc>', site.render_sitemap())
                    self.assertIn(f'({site.SITE_URL}{path})', site.render_llms_txt())
                with patch.object(news, "RELEASE_NEWS_PUBLISHED", True), patch.object(news, "OUTBOUND_CALENDAR_PUBLISHED", True):
                    html = site.render_release_news(locale)
                    self.assertIn('id="calendar-feed"', html)
                    self.assertIn(site.esc(news.COPY[locale]["feed_safety"]), html)
                    plans = site.render_plans(locale)
                    free = plans.split('id="plan-free"', 1)[1].split("</article>", 1)[0]
                    self.assertNotIn(landmark, free)
                    self.assertIn(site.esc(news.COPY[locale]["free_benefit"]), free)
                    self.assertIn(landmark, plans.split('id="plan-pro"', 1)[1])

    def test_archive_has_dated_five_language_in_app_items(self):
        archive = json.loads((ROOT / "data" / "whats-new-archive.json").read_text(encoding="utf-8"))
        self.assertIn("iLoopak/Rodinka@", archive["source"])
        self.assertGreaterEqual(len(archive["items"]), 3)
        seen = set()
        last_day = "9999-12-31"
        for item in archive["items"]:
            self.assertNotIn(item["id"], seen)
            seen.add(item["id"])
            self.assertLessEqual(item["date"], last_day)
            last_day = item["date"]
            self.assertEqual(set(item["copy"]), set(site.LOCALES))
            for locale, entry in item["copy"].items():
                html = site.render_release_news(locale)
                self.assertIn(f'<time datetime="{item["date"]}">', html)
                self.assertIn(f'<h3>{site.esc(entry["title"])}</h3>', html)
                self.assertIn(site.esc(entry["shortDescription"]), html)

    def test_localized_links_use_the_same_feature_anchors(self):
        self.assertEqual(set(news.PATHS), set(site.LOCALES))
        self.assertEqual(set(news.COPY), set(site.LOCALES))
        with patch.object(news, "RELEASE_NEWS_PUBLISHED", True):
            for locale, path in news.PATHS.items():
                with self.subTest(locale=locale):
                    html = site.render_release_news(locale)
                    self.assertIn(f'<link rel="canonical" href="{site.SITE_URL}{path}"', html)
                    for language, target in news.PATHS.items():
                        self.assertIn(f'hreflang="{language}" href="{site.SITE_URL}{target}"', html)
                    calendar = site.render_topic("calendar", locale)
                    self.assertIn(f'href="{path}#work-availability"', calendar)


if __name__ == "__main__":
    unittest.main()
