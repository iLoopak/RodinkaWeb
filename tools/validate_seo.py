"""Dependency-free quality gate for the generated Rodinka marketing site."""

from __future__ import annotations

import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import family_blog as blog  # noqa: E402
import founder  # noqa: E402
import free_family_tools as ft  # noqa: E402
import release_news_copy as news  # noqa: E402
import locale_de  # noqa: E402
import locale_pl  # noqa: E402

# Website languages. German and Polish slugs live next to their copy in
# locale_de.py / locale_pl.py; they are merged into FAMILIES below.
LOCALES = ("cs", "sk", "en", "de", "pl")
SITE = "https://mojerodinka.cz"
APP = "https://app.mojerodinka.cz"


def canonical_url(family: str, locale: str) -> str:
    if family in ("terms", "privacy"):
        suffix = "" if locale == "cs" else f"?lang={locale}"
        return f"{APP}/{family}{suffix}"
    return f"{SITE}{FAMILIES[family][locale]}"

FAMILIES = {
    "home": {"cs": "/", "sk": "/sk/", "en": "/en/"},
    "planner": {"cs": "/rodinny-planovac/", "sk": "/sk/rodinny-planovac/", "en": "/en/family-planner/"},
    "calendar": {"cs": "/rodinny-kalendar/", "sk": "/sk/rodinny-kalendar/", "en": "/en/family-calendar/"},
    "shopping": {"cs": "/sdileny-nakupni-seznam/", "sk": "/sk/zdielany-nakupny-zoznam/", "en": "/en/shared-shopping-list/"},
    "chores": {"cs": "/ukoly-pro-rodinu/", "sk": "/sk/ulohy-pre-rodinu/", "en": "/en/family-chores/"},
    "meals": {"cs": "/planovani-jidla/", "sk": "/sk/planovanie-jedal/", "en": "/en/meal-planning/"},
    "baby": {"cs": "/priprava-na-miminko/", "sk": "/sk/priprava-na-babatko/", "en": "/en/preparing-for-a-baby/"},
    "app": {"cs": "/aplikace-pro-rodinu/", "sk": "/sk/aplikacia-pre-rodinu/", "en": "/en/family-organizer/"},
    "memories": {"cs": "/rodinne-vzpominky/", "sk": "/sk/rodinne-spomienky/", "en": "/en/family-memories/"},
    "documents": {"cs": "/hlidani-platnosti-dokladu/", "sk": "/sk/strazenie-platnosti-dokladov/", "en": "/en/document-expiry-reminders/"},
    "trips": {"cs": "/rodinne-vylety/", "sk": "/sk/rodinne-vylety/", "en": "/en/family-trips/"},
    "circle": {"cs": "/sirsi-rodina/", "sk": "/sk/sirsia-rodina/", "en": "/en/extended-family/"},
    "compare": {"cs": "/srovnani/", "sk": "/sk/porovnanie/", "en": "/en/compare/"},
    "vs_familia": {"cs": "/srovnani/rodinka-vs-familia/", "sk": "/sk/porovnanie/rodinka-vs-familia/", "en": "/en/compare/rodinka-vs-familia/"},
    "vs_familywall": {"cs": "/srovnani/rodinka-vs-familywall/", "sk": "/sk/porovnanie/rodinka-vs-familywall/", "en": "/en/compare/rodinka-vs-familywall/"},
    "vs_cozi": {"cs": "/srovnani/rodinka-vs-cozi/", "sk": "/sk/porovnanie/rodinka-vs-cozi/", "en": "/en/compare/rodinka-vs-cozi/"},
    "best": {"cs": "/nejlepsi-rodinne-planovace/", "sk": "/sk/najlepsie-rodinne-planovace/", "en": "/en/best-family-planner-apps/"},
    "founder": founder.PATHS.copy(),
    "pricing": {"cs": "/pricing/", "sk": "/sk/pricing/", "en": "/en/pricing/"},
    "refunds": {"cs": "/refund-policy/", "sk": "/sk/refund-policy/", "en": "/en/refund-policy/"},
    "terms": {"cs": "/terms/", "sk": "/sk/terms/", "en": "/en/terms/"},
    "privacy": {"cs": "/privacy/", "sk": "/sk/privacy/", "en": "/en/privacy/"},
}

# Paddle domain review reads pricing, refunds, terms and privacy on this domain;
# every page must reach terms and privacy through normal links (the footer).
POLICY_FAMILIES = {"pricing", "refunds"}

# Comparison section: every page names its publisher and the verification date,
# carries breadcrumbs, and articles cite their sources.
COMPARE_FAMILIES = {"compare", "vs_familia", "vs_familywall", "vs_cozi", "best"}
VS_FAMILIES = {"vs_familia", "vs_familywall", "vs_cozi"}
UNVERIFIED_LABEL = {"cs": "Nepodařilo se ověřit", "sk": "Nepodarilo sa overiť", "en": "Could not verify", "de": "Nicht überprüfbar", "pl": "Nie udało się zweryfikować"}
LEGAL_FAMILIES = ("terms", "privacy")

for _code, _module in (("de", locale_de), ("pl", locale_pl)):
    for _family, _path in _module.PATHS.items():
        FAMILIES[_family][_code] = _path

FAMILIES.update(ft.tool_paths())
FAMILIES.update(blog.PATHS)
if news.RELEASE_NEWS_PUBLISHED:
    FAMILIES["news"] = news.PATHS

EXPECTED = {
    path: (family, locale)
    for family, variants in FAMILIES.items()
    for locale, path in variants.items()
}

META_REQUIRED = {
    "description", "robots", "theme-color", "og:title", "og:description",
    "og:type", "og:url", "og:site_name", "og:locale", "og:image",
    "og:image:width", "og:image:height", "og:image:alt", "twitter:card",
    "twitter:title", "twitter:description", "twitter:image", "twitter:image:alt",
}

PRODUCT_BASE_ASSETS = {
    "/assets/product/rodinka-today-family-overview.webp",
    "/assets/product/rodinka-shared-family-calendar.webp",
    "/assets/product/rodinka-family-planning.webp",
    "/assets/product/rodinka-family-chores.webp",
    "/assets/product/rodinka-shared-shopping-list.webp",
    "/assets/product/rodinka-family-memories.webp",
    "/assets/product/rodinka-expected-child.webp",
}

PRODUCT_ASSETS = {
    base if locale == "cs" else f"{base.removesuffix('.webp')}-{locale}.webp"
    for base in PRODUCT_BASE_ASSETS
    for locale in LOCALES
}

# One variable Manrope carries every weight, exactly like the app's own UI.
SELF_HOSTED_FONTS = {
    "/assets/fonts/manrope-latin-ext-500-800.woff2",
}

# The fonts are self-hosted so the critical path is HTML -> font, with no
# third-party stylesheet in between. Guard both halves of that.
FORBIDDEN_FONT_HOSTS = ("fonts.googleapis.com", "fonts.gstatic.com")

PRIMARY_PROOF_BY_FAMILY = {
    "home": "/assets/product/rodinka-today-family-overview.webp",
    "planner": "/assets/product/rodinka-family-planning.webp",
    "calendar": "/assets/product/rodinka-shared-family-calendar.webp",
    "shopping": "/assets/product/rodinka-shared-shopping-list.webp",
    "chores": "/assets/product/rodinka-family-chores.webp",
    "app": "/assets/product/rodinka-today-family-overview.webp",
    "memories": "/assets/product/rodinka-family-memories.webp",
    "baby": "/assets/product/rodinka-expected-child.webp",
}


def localized_product_path(base: str, locale: str) -> str:
    if locale == "cs":
        return base
    return f"{base.removesuffix('.webp')}-{locale}.webp"


def base_product_path(src: str) -> str:
    return re.sub(r"-(?:sk|en|de|pl)\.webp$", ".webp", src)


def file_for_path(path: str) -> Path:
    return ROOT / "index.html" if path == "/" else ROOT / path.strip("/") / "index.html"


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.html_lang = ""
        self.title = ""
        self._in_title = False
        self.h1_count = 0
        self.direct_answer_count = 0
        self.ids: list[str] = []
        self.meta: dict[str, str] = {}
        self.canonical = ""
        self.alternates: dict[str, str] = {}
        self.hrefs: list[tuple[str, bool]] = []
        self.link_attrs: list[tuple[str, dict[str, str]]] = []
        self.images: list[dict[str, str]] = []
        self.jsonld: list[str] = []
        self._in_jsonld = False
        self._json_buffer: list[str] = []
        self._switcher_depth = 0
        self._depth = 0

    def handle_starttag(self, tag: str, attrs_list: list[tuple[str, str | None]]) -> None:
        attrs = {key: value or "" for key, value in attrs_list}
        self._depth += 1
        classes = set(attrs.get("class", "").split())
        if "language-switcher" in classes:
            self._switcher_depth = self._depth
        if tag == "html":
            self.html_lang = attrs.get("lang", "")
        if tag == "title":
            self._in_title = True
        if tag == "h1":
            self.h1_count += 1
        if tag == "section" and "direct-answer" in classes:
            self.direct_answer_count += 1
        if attrs.get("id"):
            self.ids.append(attrs["id"])
        if tag == "meta":
            key = attrs.get("name") or attrs.get("property")
            if key:
                self.meta[key] = attrs.get("content", "")
        if tag == "link":
            rel = set(attrs.get("rel", "").split())
            self.link_attrs.append((attrs.get("href", ""), attrs))
            if "canonical" in rel:
                self.canonical = attrs.get("href", "")
            if "alternate" in rel and attrs.get("hreflang"):
                self.alternates[attrs["hreflang"]] = attrs.get("href", "")
        if tag == "a" and attrs.get("href"):
            self.hrefs.append((attrs["href"], bool(self._switcher_depth)))
        if tag == "img":
            self.images.append(attrs)
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self._in_jsonld = True
            self._json_buffer = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        if tag == "script" and self._in_jsonld:
            self.jsonld.append("".join(self._json_buffer))
            self._in_jsonld = False
        if self._switcher_depth == self._depth:
            self._switcher_depth = 0
        self._depth -= 1

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        if self._in_jsonld:
            self._json_buffer.append(data)


def internal_path(href: str) -> str | None:
    if href.startswith("#") or href.startswith("mailto:") or href.startswith("tel:"):
        return None
    if href.startswith(SITE):
        return urlparse(href).path
    if href.startswith("/") and not href.startswith("//"):
        return urlparse(href).path
    return None


def check_comparison_page(path: str, family: str, locale: str, text: str, parser: PageParser) -> list[str]:
    errors: list[str] = []
    graph = []
    try:
        graph = json.loads(parser.jsonld[0]).get("@graph", []) if parser.jsonld else []
    except json.JSONDecodeError:
        pass  # Reported by the general JSON-LD check.
    by_type = {item.get("@type"): item for item in graph}
    crumbs = by_type.get("BreadcrumbList", {}).get("itemListElement", [])
    if not crumbs or crumbs[-1].get("item") != canonical_url(family, locale):
        errors.append(f"{path}: BreadcrumbList must end at the page's canonical URL")
    if not crumbs or crumbs[0].get("item") != canonical_url("home", locale):
        errors.append(f"{path}: BreadcrumbList must start at the localized homepage")
    if 'class="breadcrumbs"' not in text:
        errors.append(f"{path}: visible breadcrumbs missing")
    if 'class="compare-disclosure"' not in text or 'datetime="' not in text:
        errors.append(f"{path}: publisher disclosure with a verification date missing")
    if family in VS_FAMILIES | {"best"}:
        article = by_type.get("Article")
        if not article or not article.get("dateModified") or article.get("mainEntityOfPage", {}).get("@id") != f"{canonical_url(family, locale)}#webpage":
            errors.append(f"{path}: Article structured data missing or not tied to the page")
        if parser.meta.get("og:type") != "article":
            errors.append(f"{path}: og:type should be article")
    if family in VS_FAMILIES:
        if '<table class="compare-table">' not in text or "<caption" not in text:
            errors.append(f"{path}: comparison table with a caption missing")
        if 'class="source-list"' not in text:
            errors.append(f"{path}: sources list missing")
        cited = set(re.findall(r'href="#(zdroj-[a-z0-9_-]+)"', text))
        if not cited or not cited <= set(parser.ids):
            errors.append(f"{path}: source references point to missing sources")
        if UNVERIFIED_LABEL[locale] not in text:
            errors.append(f"{path}: expected at least one honestly unverified row")
        if text.count('class="answer"') < 4:
            errors.append(f"{path}: FAQ needs at least four questions")
    # No scores or fabricated reviews in the comparison section.
    for token in ('"aggregateRating"', '"review"', '"ratingValue"', "★"):
        if token in text:
            errors.append(f"{path}: scores or ratings are not allowed: {token}")
    return errors


def png_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()[:24]
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Not a PNG file: {path}")
    return struct.unpack(">II", data[16:24])


def main() -> int:
    errors: list[str] = []
    pages: dict[str, PageParser] = {}
    titles: list[str] = []
    descriptions: list[str] = []
    linked_pages: set[str] = set()
    product_sources_by_variant: dict[tuple[str, str], set[str]] = {}
    localized_alts: dict[tuple[str, str], set[str]] = {}
    published_product_sources: set[str] = set()

    for path, (family, locale) in EXPECTED.items():
        file_path = file_for_path(path)
        if not file_path.is_file():
            errors.append(f"Missing HTML for {path}: {file_path}")
            continue
        text = file_path.read_text(encoding="utf-8")
        parser = PageParser()
        try:
            parser.feed(text)
        except Exception as exc:
            errors.append(f"HTML parse failed for {path}: {exc}")
            continue
        pages[path] = parser

        if parser.html_lang != locale:
            errors.append(f"{path}: html lang is {parser.html_lang!r}, expected {locale!r}")
        if parser.h1_count != 1:
            errors.append(f"{path}: expected one H1, found {parser.h1_count}")
        if family != "founder" and parser.direct_answer_count != 1:
            errors.append(f"{path}: expected one visible direct-answer section, found {parser.direct_answer_count}")
        duplicate_ids = [key for key, count in Counter(parser.ids).items() if count > 1]
        if duplicate_ids:
            errors.append(f"{path}: duplicate IDs: {duplicate_ids}")
        if not parser.title.strip():
            errors.append(f"{path}: missing title")
        titles.append(parser.title.strip())
        descriptions.append(parser.meta.get("description", ""))

        for host in FORBIDDEN_FONT_HOSTS:
            if host in text:
                errors.append(f"{path}: references {host}; fonts must be served from /assets/fonts/")
        preloaded = {
            href for href, attrs in parser.link_attrs
            if attrs.get("rel") == "preload" and attrs.get("as") == "font"
        }
        if preloaded != SELF_HOSTED_FONTS:
            errors.append(
                f"{path}: font preloads {sorted(preloaded)} != {sorted(SELF_HOSTED_FONTS)}; "
                "preload exactly the one self-hosted face"
            )
        for href, attrs in parser.link_attrs:
            if attrs.get("rel") == "preload" and attrs.get("as") == "font":
                if attrs.get("type") != "font/woff2" or "crossorigin" not in attrs:
                    errors.append(f"{path}: {href} preload needs type=\"font/woff2\" and crossorigin")

        expected_canonical = canonical_url(family, locale)
        if parser.canonical != expected_canonical:
            errors.append(f"{path}: canonical {parser.canonical!r} != {expected_canonical!r}")
        missing_meta = sorted(META_REQUIRED - parser.meta.keys())
        if missing_meta:
            errors.append(f"{path}: missing metadata {missing_meta}")
        if parser.meta.get("og:url") != expected_canonical:
            errors.append(f"{path}: og:url does not match canonical")
        expected_og_locale = {"cs": "cs_CZ", "sk": "sk_SK", "en": "en_US", "de": "de_DE", "pl": "pl_PL"}[locale]
        if parser.meta.get("og:locale") != expected_og_locale:
            errors.append(f"{path}: incorrect og:locale")
        edition = ft.tool_edition(family, locale)
        default_og_image = "og-image.png" if locale == "cs" else f"og-image-{locale}.png"
        photo = blog.story_photo(family)
        expected_og_image = (f"{SITE}{edition.sample}" if edition else
                             f"{SITE}{photo.share}" if photo else f"{SITE}/{default_og_image}")
        if parser.meta.get("og:image") != expected_og_image or parser.meta.get("twitter:image") != expected_og_image:
            errors.append(f"{path}: social image is not localized for {locale}")
        image_file = ROOT / urlparse(expected_og_image).path.lstrip("/")
        if (edition or photo) and not image_file.is_file():
            errors.append(f"{path}: missing social image {expected_og_image}")
        if image_file.is_file():
            width, height = (640, 480) if edition else blog.PHOTO_SIZE if photo else png_dimensions(image_file)
            if parser.meta.get("og:image:width") != str(width) or parser.meta.get("og:image:height") != str(height):
                errors.append(f"{path}: incorrect social image dimensions")

        expected_alternates = {code: canonical_url(family, code) for code in FAMILIES[family]}
        if "cs" in FAMILIES[family]:
            expected_alternates["x-default"] = canonical_url(family, "cs")
        if parser.alternates != expected_alternates:
            errors.append(f"{path}: hreflang set is not complete and reciprocal")

        if len(parser.jsonld) != 1:
            errors.append(f"{path}: expected one JSON-LD block, found {len(parser.jsonld)}")
        else:
            try:
                payload = json.loads(parser.jsonld[0])
                graph = payload.get("@graph", [])
                types = {item.get("@type") for item in graph}
                if not {"WebSite", "WebApplication", "WebPage"}.issubset(types):
                    errors.append(f"{path}: JSON-LD graph lacks required entities")
                webapps = [item for item in graph if item.get("@type") == "WebApplication"]
                if not webapps or webapps[0].get("@id") != f"{SITE}/#webapp":
                    errors.append(f"{path}: unstable WebApplication @id")
                webpages = [item for item in graph if item.get("@type") == "WebPage"]
                if not webpages or webpages[0].get("inLanguage") != locale:
                    errors.append(f"{path}: JSON-LD WebPage language mismatch")
                if edition:
                    tool_id = expected_canonical + "#tool"
                    if (not webpages or webpages[0].get("mainEntity") != {"@id": tool_id}
                        or not any(item.get("@id") == tool_id and item.get("isAccessibleForFree") is True
                                   and item.get("inLanguage") == locale for item in webapps)):
                        errors.append(f"{path}: missing localized free tool entity")
                if family in PRIMARY_PROOF_BY_FAMILY:
                    proof_path = localized_product_path(PRIMARY_PROOF_BY_FAMILY[family], locale)
                    proof_url = f"{SITE}{proof_path}"
                    associated = webpages[0].get("associatedMedia", {}) if webpages else {}
                    image_objects = [item for item in graph if item.get("@type") == "ImageObject"]
                    if associated.get("@id") != f"{proof_url}#product-image":
                        errors.append(f"{path}: JSON-LD does not connect the visible primary product image")
                    if not any(item.get("contentUrl") == proof_url for item in image_objects):
                        errors.append(f"{path}: JSON-LD lacks the visible primary product ImageObject")
            except json.JSONDecodeError as exc:
                errors.append(f"{path}: invalid JSON-LD: {exc}")

        if family in COMPARE_FAMILIES:
            errors.extend(check_comparison_page(path, family, locale, text, parser))

        # Every page reaches the existing Terms and Privacy through the footer;
        # the policy pages must also name Paddle and the buyer portal.
        for legal_family in LEGAL_FAMILIES:
            legal_path = canonical_url(legal_family, locale)
            if family != legal_family and f'href="{legal_path}"' not in text:
                errors.append(f"{path}: missing link to {legal_path}")
        if family == "terms" and ("Merchant of Record" not in text and "merchant of record" not in text):
            errors.append(f"{path}: terms do not name Paddle as merchant of record")
        if family in POLICY_FAMILIES:
            for token in ("Merchant of Record", 'href="https://paddle.net"', 'href="https://www.paddle.com/legal/refund-policy"'):
                if token not in text:
                    errors.append(f"{path}: policy page lacks {token!r}")
        # Paddle's domain review rejected donations: no tip jar, membership
        # platform or "support development" wording may come back.
        for forbidden in ("buymeacoffee", "buy me a coffee", "podpořit vývoj", "podporiť vývoj", "support development", "podporujete", "donat", "darovat"):
            historical_channel = forbidden in ("buymeacoffee", "buy me a coffee") and family in (*LEGAL_FAMILIES, "refunds")
            if forbidden in text.lower() and not historical_channel:
                errors.append(f"{path}: donation wording or link found: {forbidden!r}")
        if re.search(r'href=["\'][^"\']*buymeacoffee', text, re.IGNORECASE):
            errors.append(f"{path}: BMC purchase/donation links are not allowed")
        if re.search(r'149\s*(?:Kč|CZK)|1[ ,]?599|CZK\s*149', text):
            errors.append(f"{path}: unpublished paid Pro prices found")
        if "lorem ipsum" in text.lower() or "example.com" in text.lower():
            errors.append(f"{path}: placeholder content found")
        if "https://app.mojerodinka.cz" not in text:
            errors.append(f"{path}: missing CTA link to the web application")
        # Czech proper names are allowed only when marked lang="cs".
        slovak_text = re.sub(r'<span lang="cs">.*?</span>', "", text)
        if locale == "sk" and re.search(r"[řěů]", slovak_text, re.IGNORECASE):
            errors.append(f"{path}: likely Czech text leaked into Slovak HTML")

        page_product_sources: set[str] = set()
        for image in parser.images:
            src = image.get("src", "")
            if not src.startswith("/assets/product/"):
                continue
            base_src = base_product_path(src)
            page_product_sources.add(base_src)
            published_product_sources.add(src)
            expected_src = localized_product_path(base_src, locale)
            if src != expected_src:
                errors.append(f"{path}: product screenshot {src} is not localized for {locale}")
            alt = image.get("alt", "").strip()
            if not alt:
                errors.append(f"{path}: product screenshot {src} lacks descriptive alt text")
            else:
                localized_alts.setdefault((family, base_src), set()).add(alt)
            if image.get("width") != "900" or image.get("height") != "1951":
                errors.append(f"{path}: product screenshot {src} must declare its 900x1951 dimensions")
            if image.get("loading") != "lazy":
                errors.append(f"{path}: below-the-fold product screenshot {src} should be lazy-loaded")
            if not (ROOT / src.lstrip("/")).is_file():
                errors.append(f"{path}: missing product screenshot file {src}")
        product_sources_by_variant[(family, locale)] = page_product_sources

        for href, in_switcher in parser.hrefs:
            target = internal_path(href)
            if target is None or target in {"/styles.css", "/script.js"}:
                continue
            if target in EXPECTED:
                linked_pages.add(target)
                target_locale = EXPECTED[target][1]
                if not in_switcher and target_locale != locale:
                    errors.append(f"{path}: content link crosses from {locale} to {target_locale}: {href}")
            elif not Path(ROOT / target.lstrip("/")).is_file():
                errors.append(f"{path}: broken internal link {href}")

    title_duplicates = [value for value, count in Counter(titles).items() if value and count > 1]
    description_duplicates = [value for value, count in Counter(descriptions).items() if value and count > 1]
    if title_duplicates:
        errors.append(f"Duplicate titles: {title_duplicates}")
    if description_duplicates:
        errors.append(f"Duplicate descriptions: {description_duplicates}")

    # Legal mirrors intentionally point readers to the app's canonical text.
    orphaned = {path for path, (family, _) in EXPECTED.items() if family not in LEGAL_FAMILIES} - linked_pages
    if orphaned:
        errors.append(f"Pages not reached by normal HTML links: {sorted(orphaned)}")

    for family in FAMILIES:
        variants = [product_sources_by_variant.get((family, locale), set()) for locale in LOCALES]
        if not all(sources == variants[0] for sources in variants[1:]):
            errors.append(f"{family}: localized pages do not publish the same product screenshots")
    for (family, src), alt_values in localized_alts.items():
        if len(alt_values) != len(LOCALES):
            errors.append(f"{family}: product screenshot {src} does not have distinct localized alt text")
    if published_product_sources != PRODUCT_ASSETS:
        errors.append(
            "Published product screenshots differ from the maintained asset set: "
            f"missing={sorted(PRODUCT_ASSETS - published_product_sources)}, "
            f"unexpected={sorted(published_product_sources - PRODUCT_ASSETS)}"
        )

    try:
        sitemap_root = ET.parse(ROOT / "sitemap.xml").getroot()
        namespace = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        sitemap_urls = {url.text or "" for url in sitemap_root.findall("s:url/s:loc", namespace)}
        expected_urls = {f"{SITE}{path}" for path, (family, _) in EXPECTED.items() if family not in LEGAL_FAMILIES}
        if sitemap_urls != expected_urls:
            errors.append("sitemap.xml does not exactly match canonical page URLs")
    except (ET.ParseError, OSError) as exc:
        errors.append(f"Invalid sitemap.xml: {exc}")

    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    if "User-agent: *" not in robots or "Allow: /" not in robots or f"Sitemap: {SITE}/sitemap.xml" not in robots:
        errors.append("robots.txt is incomplete")

    try:
        json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        errors.append(f"Invalid vercel.json: {exc}")

    for asset in ("styles.css", "script.js", "favicon.svg", "favicon-96.png", "apple-touch-icon.png", "og-image.png", *(f"og-image-{code}.png" for code in LOCALES if code != "cs"), *sorted(path.lstrip("/") for path in PRODUCT_ASSETS)):
        if not (ROOT / asset).is_file():
            errors.append(f"Missing shared asset: {asset}")

    if errors:
        print(f"SEO validation failed with {len(errors)} issue(s):")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"SEO validation passed for {len(pages)} pages in {len(LOCALES)} languages.")
    print("Titles, descriptions, H1s, canonicals, hreflang, JSON-LD, sitemap and internal links are consistent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
