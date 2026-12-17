"""Validate generated GTM, consent, localization and CTA analytics markup."""

from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

from validate_seo import FAMILIES, ft
from generate_site import STORE_URLS


ROOT = Path(__file__).resolve().parents[1]
# One page per language per family, taken from the SEO validator so adding a
# topic family cannot silently shrink what this check covers.
EXPECTED_PAGES = sum(len(variants) for variants in FAMILIES.values())
GTM_ID = "GTM-5FM9NJHK"
GA4_ID = "G-LMZQ91Y9NP"
# The draft timeline and its opaque iframe are hand-authored and deliberately
# tracker-free. These exact paths are not generated marketing pages.
TRACKER_FREE_PREVIEWS = frozenset({
    "/nastroje/rodinna-casova-osa/index.html",
    "/assets/free-tools/editors/timeline/cs/index.html",
})
APP_ORIGIN = "https://app.mojerodinka.cz"
ALLOWED_LOCATIONS = {"header", "hero", "content", "video", "footer", "pricing"}
# The app's public legal pages are linked as documents, not as app CTAs, so
# they carry no analytics location and never send web_app_cta_click.
APP_LEGAL_PATHS = {"/terms", "/privacy", "/support"}
EXPECTED_COPY = {
    "cs": ("Povolit analytiku", "Odmítnout", "Nastavení cookies"),
    "sk": ("Povoliť analytiku", "Odmietnuť", "Nastavenie cookies"),
    "en": ("Allow analytics", "Reject", "Cookie settings"),
    "de": ("Analyse erlauben", "Ablehnen", "Cookie-Einstellungen"),
    "pl": ("Zezwól na analitykę", "Odrzuć", "Ustawienia cookies"),
}


class AnalyticsParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.language = ""
        self.app_links: list[dict[str, str]] = []
        self.legal_links: list[dict[str, str]] = []
        self.store_links: list[dict[str, str]] = []
        self.has_consent_panel = False
        self.has_cookie_settings = False

    def handle_starttag(self, tag: str, attrs_list: list[tuple[str, str | None]]) -> None:
        attrs = {key: value or "" for key, value in attrs_list}
        if tag == "html":
            self.language = attrs.get("lang", "")
        elif tag == "section" and "data-cookie-consent" in attrs:
            self.has_consent_panel = True
        elif tag == "button" and "data-cookie-settings" in attrs:
            self.has_cookie_settings = True
        elif tag == "a" and attrs.get("href"):
            destination = urlparse(attrs["href"])
            if "data-store-platform" in attrs:
                self.store_links.append(attrs)
            if f"{destination.scheme}://{destination.netloc}" == APP_ORIGIN:
                if destination.path in APP_LEGAL_PATHS:
                    self.legal_links.append(attrs)
                else:
                    self.app_links.append(attrs)


def main() -> int:
    editor_paths = set(ft.editor_paths()) | TRACKER_FREE_PREVIEWS
    html_files = sorted(
        path for path in ROOT.rglob("*.html")
        if f"/{path.relative_to(ROOT).as_posix()}" not in editor_paths
    )
    errors: list[str] = []

    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    for route in sorted(TRACKER_FREE_PREVIEWS):
        relative = route.lstrip("/")
        path = ROOT / relative
        if not path.is_file():
            errors.append(f"{relative}: missing tracker-free preview")
            continue
        source = path.read_text(encoding="utf-8")
        if not re.search(r'<meta\s+name="robots"\s+content="noindex,\s*nofollow"\s*/?>', source):
            errors.append(f"{relative}: tracker-free preview must stay out of indexing")
        if route.removesuffix("index.html") in sitemap:
            errors.append(f"{relative}: tracker-free preview unexpectedly appears in sitemap")
        for marker in (GTM_ID, GA4_ID, "googletagmanager.com", "google-analytics.com", "/script.js",
                       "window.gtag", "data-analytics-location"):
            if marker in source:
                errors.append(f"{relative}: tracker-free preview contains {marker!r}")

    if len(html_files) != EXPECTED_PAGES:
        errors.append(f"Expected {EXPECTED_PAGES} generated HTML pages, found {len(html_files)}")

    for path in html_files:
        relative = path.relative_to(ROOT)
        source = path.read_text(encoding="utf-8")
        parser = AnalyticsParser()
        parser.feed(source)

        consent_default = source.find('window.gtag("consent", "default"')
        gtm_bootstrap = source.find("googletagmanager.com/gtm.js")
        if consent_default < 0 or gtm_bootstrap < 0 or consent_default > gtm_bootstrap:
            errors.append(f"{relative}: Consent Mode default is not before GTM")
        if source.count("googletagmanager.com/gtm.js") != 1:
            errors.append(f"{relative}: expected one GTM bootstrap")
        if source.count("googletagmanager.com/ns.html") != 1:
            errors.append(f"{relative}: expected one GTM noscript fallback")
        if not re.search(r"<body>\s*<!-- Google Tag Manager \(noscript\) -->", source):
            errors.append(f"{relative}: GTM noscript is not immediately after <body>")
        if GA4_ID in source or "googletagmanager.com/gtag/js" in source:
            errors.append(f"{relative}: contains a forbidden direct GA4 integration")
        if not parser.has_consent_panel or not parser.has_cookie_settings:
            errors.append(f"{relative}: consent panel or footer settings action is missing")

        expected_copy = EXPECTED_COPY.get(parser.language)
        if expected_copy is None or any(item not in source for item in expected_copy):
            errors.append(f"{relative}: consent localization does not match {parser.language!r}")

        if not parser.app_links:
            errors.append(f"{relative}: no application CTA links found")
        for platform in ("ios", "android"):
            if not any(a.get("data-store-platform") == platform for a in parser.store_links):
                errors.append(f"{relative}: missing {platform} download CTA")
        for attrs in parser.store_links:
            if attrs.get("href") != STORE_URLS.get(attrs.get("data-store-platform")):
                errors.append(f"{relative}: store URL differs from verified configuration")
            if attrs.get("data-analytics-location") not in ALLOWED_LOCATIONS:
                errors.append(f"{relative}: invalid store placement")
        for attrs in parser.legal_links:
            if "data-analytics-location" in attrs:
                errors.append(f"{relative}: legal page link {attrs.get('href')!r} must not be tracked as an app CTA")
        for attrs in parser.app_links:
            location = attrs.get("data-analytics-location", "")
            if location not in ALLOWED_LOCATIONS:
                errors.append(f"{relative}: app CTA has invalid analytics location {location!r}")

    script = (ROOT / "script.js").read_text(encoding="utf-8")
    for token in (
        "web_app_cta_click",
        "store_cta_click",
        "platform",
        "placement",
        "locale",
        "consentConfig.analytics !== 'granted'",
        "rodinka_analytics_consent",
        "analytics_storage",
    ):
        if token not in script:
            errors.append(f"script.js: missing {token}")
    if GA4_ID in script or "googletagmanager.com/gtag/js" in script:
        errors.append("script.js: contains a forbidden direct GA4 integration")

    if errors:
        print("Analytics validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print(
        f"Analytics validation passed for {len(html_files)} pages: one GTM integration per page, "
        "consent before GTM, localized controls and marked application CTAs."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
