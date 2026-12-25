"""Regression coverage for the user journeys and publication semantics of the blog."""
import json
import re
import sys
import unittest
from datetime import date
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

import family_blog as blog
import generate_site as site
from validate_seo import PageParser


class BlogTest(unittest.TestCase):
    def test_calendar_and_editorial_inventory(self):
        dates=[date.fromisoformat(t.date) for t in blog.TOPICS]
        self.assertEqual(dates, sorted(set(dates)))
        self.assertEqual(dates[0],date(2026,8,25))
        self.assertLessEqual(dates[-1],date.fromisoformat(blog.PREPARED))
        self.assertTrue(10 <= len(dates) <= 15)
        self.assertEqual(set(blog.LANGS), set(site.LOCALE_CODES))
        for lang in blog.LANGS:
            source=ROOT / "data/blog" / lang
            self.assertEqual({p.stem for p in source.glob("*.md")},set(blog.BY_KEY))
            for t in blog.TOPICS:
                ed=blog.EDITIONS[t.key][lang]
                self.assertGreater(len(ed.intro.split()),17)
                self.assertGreater(len((ed.intro+ed.body).split()),120)
                self.assertIn("## ",ed.body)
                self.assertTrue("\n- " in ed.body or "> " in ed.body or t.key in ("school","load","visits"))
                self.assertNotIn(t.key,t.related)
                self.assertEqual(len(set(t.related)),2)
                self.assertTrue(set(t.related)<=set(blog.BY_KEY))

    def test_navigation_semantics_and_dates_match_visible_content(self):
        base="https://mojerodinka.cz"
        xml=ElementTree.fromstring(site.render_sitemap())
        ns={"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls=[n.text for n in xml.findall("s:url/s:loc",ns)]
        for lang in blog.LANGS:
            hub=blog.PATHS[blog.ARCHIVE][lang]
            self.assertIn(f'href="{hub}"',site.render_home(lang))
            self.assertIn(base+hub,site.render_llms_txt())
            listing=site.output_path(hub).read_text()
            dates=re.findall(r'<time datetime="([^"]+)">',listing)
            self.assertEqual(dates,[t.date for t in reversed(blog.TOPICS)])
            for key,paths in blog.PATHS.items():
                with self.subTest(key=key,lang=lang):
                    path=paths[lang]; url=base+path
                    src=site.output_path(path).read_text()
                    self.assertEqual(urls.count(url),1)
                    parser=PageParser(); parser.feed(src)
                    self.assertEqual(parser.canonical,url)
                    self.assertEqual(parser.alternates,{**{l:base+p for l,p in paths.items()},"x-default":base+paths["cs"]})
                    nodes={n["@type"]:n for n in json.loads(parser.jsonld[0])["@graph"]}
                    crumbs=nodes["BreadcrumbList"]["itemListElement"]
                    self.assertEqual(crumbs[-1]["item"],url)
                    self.assertEqual(crumbs[0]["item"],base+site.PATHS["home"][lang])
                    if key==blog.ARCHIVE:
                        self.assertEqual(len(crumbs),2)
                        self.assertEqual(len(nodes["Blog"]["blogPost"]),len(blog.TOPICS)); continue
                    self.assertEqual(crumbs[1]["item"],base+hub)
                    self.assertEqual(len(crumbs),3)
                    post=nodes["BlogPosting"]
                    topic=blog.BY_KEY[key.removeprefix(blog.PREFIX)]
                    ed=blog.EDITIONS[topic.key][lang]
                    self.assertEqual(post["headline"],ed.title)
                    self.assertEqual(post["inLanguage"],lang)
                    self.assertEqual(post["mainEntityOfPage"]["@id"],nodes["WebPage"]["@id"])
                    self.assertEqual(post["@id"],nodes["WebPage"]["mainEntity"]["@id"])
                    self.assertEqual(post["author"],{"@id":nodes["Organization"]["@id"]})
                    self.assertEqual(post.get("datePublished"),topic.first_published)
                    self.assertEqual(post["dateCreated"],topic.created)
                    self.assertIn(f'<time datetime="{topic.date}">',src)
                    self.assertIn(f'<time datetime="{topic.created}">',src)
                    self.assertIn(f'href="{path}"',listing)
                    for related in topic.related:
                        self.assertIn(f'href="{blog.PATHS[blog.PREFIX+related][lang]}"',src)
                    for anchor in re.findall(r'<a href="(#section-\d+)">',src):
                        self.assertIn(f'id="{anchor[1:]}"',src)
                    self.assertEqual(parser.meta["og:type"],"article")
                    self.assertNotIn("FAQPage",nodes)

    def test_copy_cannot_inject_raw_html(self):
        result,heads=blog.article_blocks("## Text < & >\n\n<script>no</script>\n- <item>\n- A & B\n\n> quoted")
        self.assertNotIn("<script>",result)
        self.assertIn("&lt;script&gt;no&lt;/script&gt;",result)
        self.assertIn("<ul><li>&lt;item&gt;</li><li>A &amp; B</li></ul>",result)
        self.assertIn("<blockquote>",result)
        self.assertEqual(heads,[("section-1","Text < & >")])


if __name__=="__main__":
    unittest.main()
