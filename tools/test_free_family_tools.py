import unittest
from unittest.mock import patch

import free_family_tools as ft
import generate_site as site


FIXTURE = ft.Edition(
    slug="dopis-od-jeziska",
    title="Dopis od Ježíška k vytisknutí",
    description="Napište osobní dopis od Ježíška.",
    category="Vánoce",
    sample="/assets/free-tools/examples/letter.webp",
    sample_alt="Vánoční dopis s hvězdami",
    instructions=("Vyberte motiv.", "Stáhněte PDF."),
    cta="Uchovejte rodinné vzpomínky v Rodince.",
    feature="memories",
    templates=("stars",),
)


class PublicationTests(unittest.TestCase):
    def test_only_complete_editions_are_routed(self):
        configured_tools = (ft.Tool("letter", (11, 12), {"cs": FIXTURE}), ft.Tool("postcard", (12,), {}))
        with patch.object(ft, "TOOLS", configured_tools):
            paths = ft.tool_paths()
            self.assertEqual(paths, {
                "free_tools": {"cs": "/nastroje/"},
                "free_tool_letter": {"cs": "/nastroje/dopis-od-jeziska/"},
            })
            self.assertEqual(ft.page_keys("en", paths), ())
            self.assertEqual(ft.editor_paths(), {"/assets/free-tools/editors/letter/cs/index.html"})

            with patch.object(site, "PATHS", {**site.PATHS, **paths}), patch.object(site, "FREE_TOOL_PATHS", paths):
                self.assertIn('href="/nastroje/"', site.site_header("home", "cs"))
                self.assertIn('href="/nastroje/"', site.site_footer("cs"))
                self.assertNotIn('href="/nastroje/"', site.site_header("home", "en"))
                self.assertIn("/nastroje/dopis-od-jeziska/", site.render_sitemap())
                self.assertNotIn("free-tools/editors", site.render_sitemap())
                meta, page = ft.render_catalog("cs", paths, site.store_buttons)
                html = site.page_shell("free_tools", "cs", meta, page)
                self.assertIn('hreflang="cs" href="https://mojerodinka.cz/nastroje/"', html)
                self.assertNotIn('rel="alternate" hreflang="en"', html)
                self.assertIn('data-season="11,12"', html)
                self.assertIn(FIXTURE.sample_alt, html)

            _, page = ft.render_tool(configured_tools[0], "cs", paths,
                                     ("/rodinne-vzpominky/", "Vzpomínky"), site.store_buttons)
            self.assertIn('sandbox="allow-scripts allow-downloads"', page)
            self.assertIn('data-free-tool-app hidden', page)
            self.assertIn(FIXTURE.instructions[0], page)
            self.assertLess(page.index("</iframe>"), page.index("data-free-tool-app"))
            self.assertLess(page.index("data-free-tool-app"), page.index(FIXTURE.instructions[0]))
            self.assertIn("s ostatními členy rodiny", page)
            self.assertLess(page.index(site.STORE_URLS["ios"]), page.index(site.APP_URL))
            self.assertLess(page.index(site.STORE_URLS["android"]), page.index(site.APP_URL))

    def test_editor_shell_is_untracked_and_restricts_network(self):
        html = ft.editor_document("letter", "cs")
        for directive in ("default-src 'none'", "connect-src 'none'", "form-action 'none'", "noindex, nofollow"):
            self.assertIn(directive, html)
        for tag in ("googletagmanager", "dataLayer", 'src="/script.js"'):
            self.assertNotIn(tag, html)


if __name__ == "__main__":
    unittest.main()
