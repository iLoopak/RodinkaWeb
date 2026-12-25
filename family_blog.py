"""Editorial archive: one topic, five independently editable Markdown editions.

The backdated dates are editorial archive dates, not claims about first publication.
See docs/family-blog.md before adding an edition.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from html import escape as e
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
LANGS = ("cs", "sk", "en", "de", "pl")
ARCHIVE = "blog"
PREFIX = "blog_"
# Source preparation date, not retrospectively assigned to datePublished.
PREPARED = "2026-12-24"


@dataclass(frozen=True)
class Topic:
    key: str
    date: str
    category: str
    related: tuple[str, str]
    created: str = PREPARED
    first_published: str | None = None  # Set only after first public release is verified.


TOPICS = (
    Topic("school",   "2026-08-25", "school", ("morning", "pickup")),
    Topic("morning",  "2026-09-03", "school", ("school", "load")),
    Topic("pickup",   "2026-09-14", "care",   ("clubs", "holiday")),
    Topic("clubs",    "2026-09-25", "school", ("pickup", "meals")),
    Topic("meals",    "2026-10-06", "home",   ("shopping", "clubs")),
    Topic("shopping", "2026-10-17", "home",   ("meals", "load")),
    Topic("outing",   "2026-10-28", "time",   ("sleepover", "visits")),
    Topic("load",     "2026-11-08", "home",   ("shopping", "holiday")),
    Topic("sleepover","2026-11-18", "care",   ("pickup", "visits")),
    Topic("gifts",    "2026-11-28", "time",   ("visits", "shopping")),
    Topic("visits",   "2026-12-09", "time",   ("gifts", "holiday")),
    Topic("holiday",  "2026-12-19", "care",   ("pickup", "sleepover")),
)
BY_KEY = {t.key: t for t in TOPICS}
CATEGORIES = ("school", "care", "home", "time")
MONTHS = {
    "cs": "ledna února března dubna května června července srpna září října listopadu prosince",
    "sk": "januára februára marca apríla mája júna júla augusta septembra októbra novembra decembra",
    "en": "January February March April May June July August September October November December",
    "de": "Januar Februar März April Mai Juni Juli August September Oktober November Dezember",
    "pl": "stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia",
}


@dataclass(frozen=True)
class Labels:
    title: str
    description: str
    intro: str
    all: str
    categories: tuple[str, str, str, str]
    filter: str
    toc: str
    related: str
    archive: str
    by: str
    date_label: str
    edition_note: str
    home_link: str
    results: str
    image: str


L = {
    "cs": Labels("Praktické rady pro každodenní život s dětmi", "Rodinný blog s návody pro rodiče: ranní odchod, kroužky, vyzvedávání, nákupy, hlídání i návštěvy. Seznamy a zprávy, které si můžete upravit po svém.", "Kdo dnes vyzvedne dítě? Co sbalit na noc u babičky? Vyberte si situaci, kterou právě řešíte. Najdete konkrétní postup, příklad nebo krátký seznam. Stačí i tužka a papír.", "Vše", ("Škola a kroužky", "Hlídání a předávání", "Chod domácnosti", "Společný čas"), "Vybrat téma", "V tomto článku", "Co řešit dál", "Všechny články", "Rodinka", "Datum v archivu", "Články jsou řazené podle redakčních dat témat.", "Procházet rodinný blog", "Počet článků", "Rodinka, rodinný plánovač"),
    "sk": Labels("Praktické rady pre každodenný život s deťmi", "Rodinný blog s návodmi pre rodičov: ranný odchod, krúžky, vyzdvihovanie, nákupy, stráženie aj návštevy. Zoznamy a správy, ktoré si môžete prispôsobiť.", "Kto dnes vyzdvihne dieťa? Čo zbaliť na noc u starkých? Vyberte si situáciu, ktorú práve riešite. Nájdete konkrétny postup, príklad alebo krátky zoznam. Stačí aj ceruzka a papier.", "Všetko", ("Škola a krúžky", "Stráženie a odovzdávanie", "Chod domácnosti", "Spoločný čas"), "Vybrať tému", "V tomto článku", "Ďalšie čítanie", "Všetky články", "Rodinka", "Dátum v archíve", "Články sú zoradené podľa redakčných dátumov tém.", "Prejsť na rodinný blog", "Počet článkov", "Rodinka, rodinný plánovač"),
    "en": Labels("Practical guides for everyday family life", "Family how-to guides for school mornings, pickups, after-school activities, meals, childcare and visits. Useful lists, worked examples and messages you can adapt.", "Who's doing the school pickup? What goes in the overnight bag? Pick the situation you need help with. Each guide has a practical way forward, a worked example or a short checklist. Pen and paper will do.", "All", ("School and activities", "Childcare and handovers", "Running a home", "Time together"), "Choose a topic", "In this guide", "What to read next", "All guides", "Rodinka", "Archive date", "Guides are arranged by editorial archive date.", "Browse the family blog", "Number of guides", "Rodinka family organizer"),
    "de": Labels("Praktische Tipps für den Alltag mit Kindern", "Familienblog mit Antworten auf Alltagsfragen: morgens loskommen, Abholungen, Hobbys, Einkäufe und Ferienbetreuung. Mit kurzen Listen und Textbeispielen.", "Wer übernimmt heute die Abholung? Was kommt mit zu Oma und Opa? Such dir die Situation aus, die bei euch gerade ansteht. Jeder Beitrag bietet einen konkreten Weg, ein Beispiel oder eine kurze Liste. Papier und Stift reichen.", "Alle", ("Schule und Hobbys", "Betreuung und Abholung", "Haushalt", "Gemeinsame Zeit"), "Thema auswählen", "In diesem Beitrag", "Passend zum Thema", "Alle Beiträge", "Rodinka", "Archivdatum", "Die Beiträge sind nach redaktionellem Archivdatum geordnet.", "Zum Familienblog", "Anzahl der Beiträge", "Rodinka Familienplaner"),
    "pl": Labels("Praktyczne porady na co dzień z dziećmi", "Blog rodzinny o szkolnych porankach, odbiorach, zajęciach dodatkowych, zakupach i opiece w dni wolne. Konkretne listy, przykłady i wiadomości do wykorzystania.", "Kto dziś odbiera dziecko? Co spakować na noc u dziadków? Wybierz sytuację, z którą właśnie się mierzysz. Znajdziesz prosty sposób działania, przykład lub krótką listę. Wystarczą kartka i długopis.", "Wszystkie", ("Szkoła i zajęcia", "Opieka i odbiory", "Dom na co dzień", "Wspólny czas"), "Wybierz temat", "W tym artykule", "Przeczytaj także", "Wszystkie artykuły", "Rodinka", "Data w archiwum", "Poradniki uporządkowano według dat redakcyjnych przypisanych do tematów.", "Przejdź do bloga rodzinnego", "Liczba artykułów", "Rodinka, planer rodzinny"),
}

# Curated story photos only. Source records, original checksums and CC0 status:
# docs/blog-photography.md. Keep all byte transfers first-party and reuse across editions.
PHOTO_WIDTHS = (240, 480, 800, 1200)
PHOTO_SIZE = (1200, 630)


@dataclass(frozen=True)
class Photo:
    name: str
    alt: dict[str, str]

    def webp(self, width):
        return f"/assets/blog/photos/{self.name}-{width}.webp"

    @property
    def share(self):
        return f"/assets/blog/photos/{self.name}-share.jpg"


PHOTOS = {
    "school": Photo("school-pencils", {
        "cs": "Dvě ořezané tužky na žlutém papíře.",
        "sk": "Dve zastrúhané ceruzky na žltom papieri.",
        "en": "Two sharpened pencils on yellow paper.",
        "de": "Zwei gespitzte Bleistifte auf gelbem Papier.",
        "pl": "Dwa zatemperowane ołówki na żółtym papierze.",
    }),
    "meals": Photo("herbs-and-pepper", {
        "cs": "Čerstvé bylinky a rozpůlená červená paprika na prkénku.",
        "sk": "Čerstvé bylinky a rozpolená červená paprika na lopáriku.",
        "en": "Fresh herbs and half a red pepper on a chopping board.",
        "de": "Frische Kräuter und eine halbe rote Paprika auf einem Schneidebrett.",
        "pl": "Świeże zioła i połówka czerwonej papryki na desce do krojenia.",
    }),
    "gifts": Photo("wrapped-gifts", {
        "cs": "Dárky v hnědém papíře převázané červenobílým provázkem a ozdobené větvičkami.",
        "sk": "Darčeky v hnedom papieri previazané červeno-bielym špagátom a ozdobené vetvičkami.",
        "en": "Gifts in brown paper tied with red and white string and sprigs of greenery.",
        "de": "Geschenke in braunem Papier mit rot-weißer Schnur und grünen Zweigen.",
        "pl": "Prezenty w brązowym papierze, przewiązane biało-czerwonym sznurkiem i ozdobione gałązkami.",
    }),
}


def story_photo(key):
    return PHOTOS.get(key[len(PREFIX):]) if key.startswith(PREFIX) else None


def photo_img(photo, lang):
    w, h = PHOTO_SIZE
    candidates = ", ".join(f"{photo.webp(width)} {width}w" for width in PHOTO_WIDTHS[1:])
    return (f'<img class="blog-story-photo" src="{photo.webp(800)}" srcset="{candidates}" '
            f'sizes="(min-width: 1200px) 372px, (min-width: 900px) 32vw, (min-width: 570px) 520px, 100vw" '
            f'width="{w}" height="{h}" alt="{e(photo.alt[lang])}" decoding="async" />')


# Optional "put the advice into practice" links, not a sales block on every post.
FEATURES = {
    "pickup": ("calendar", {"cs": "Chcete mít potvrzený čas na jednom místě? Podívejte se, jak funguje rodinný kalendář.", "sk": "Chcete mať potvrdený čas na jednom mieste? Pozrite si rodinný kalendár.", "en": "Prefer to keep confirmed times together? See how a shared family calendar works.", "de": "Ihr möchtet feste Zeiten an einem Ort sammeln? So funktioniert ein gemeinsamer Familienkalender.", "pl": "Chcesz mieć potwierdzone godziny w jednym miejscu? Zobacz, jak działa kalendarz rodzinny."}),
    "shopping": ("shopping", {"cs": "Pro nákup ve dvou se hodí i sdílený nákupní seznam.", "sk": "Pri nákupe vo dvojici môže pomôcť aj zdieľaný nákupný zoznam.", "en": "Shopping in two aisles at once? A shared shopping list is another option.", "de": "Beim Einkauf in zwei Gängen hilft auch eine gemeinsame Einkaufsliste.", "pl": "Przy zakupach w dwóch alejkach może pomóc wspólna lista zakupów."}),
    "meals": ("meals", {"cs": "Pokud nechcete jídelníček psát na papír, můžete si projít plánování jídel v Rodince.", "sk": "Ak nechcete písať jedálniček na papier, pozrite si plánovanie jedál v Rodinke.", "en": "If paper isn't your thing, see how meal planning works in Rodinka.", "de": "Liegt euch Papier nicht, schaut euch die Essensplanung in Rodinka an.", "pl": "Jeśli wolisz planować posiłki bez kartki, zobacz plan posiłków w Rodince."}),
}
REFERENCES = {
    ("school", "cs"): ("Krátký leták MŠMT pro rodiče prvňáků: domluva na vyzvednutí a příprava do školy (PDF)", "https://msmt.gov.cz/media/wp-content/uploads/2025/11/plynuly_prechod_letak.pdf"),
}


@dataclass(frozen=True)
class Edition:
    slug: str
    title: str
    seo_title: str
    description: str
    intro: str
    body: str


def load_edition(key: str, lang: str) -> Edition:
    raw = (ROOT / "data" / "blog" / lang / f"{key}.md").read_text(encoding="utf-8")
    front, sep, body = raw.removeprefix("---\n").partition("\n---\n")
    meta = dict(item.split(": ", 1) for item in front.splitlines())
    if not sep or set(meta) != {"slug", "title", "seo_title", "description"} or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", meta["slug"]):
        raise ValueError(f"Bad metadata: {lang}/{key}")
    intro, sep, rest = body.strip().partition("\n\n")
    if not sep or not rest.startswith("## "):
        raise ValueError(f"One direct answer followed by a heading is required: {lang}/{key}")
    return Edition(**meta, intro=intro, body=rest)


EDITIONS = {t.key: {l: load_edition(t.key, l) for l in LANGS} for t in TOPICS}
PATHS = {ARCHIVE: {l: f"{'' if l == 'cs' else '/' + l}/blog/" for l in LANGS}}
PATHS.update({PREFIX+t.key: {l: PATHS[ARCHIVE][l] + EDITIONS[t.key][l].slug + "/" for l in LANGS} for t in TOPICS})


def fmt_date(value, lang):
    dt = date.fromisoformat(value)
    month = MONTHS[lang].split()[dt.month - 1]
    if lang in ("cs", "sk", "de"):
        return f"{dt.day}. {month} {dt.year}"
    return f"{dt.day} {month} {dt.year}"


def category(topic, lang):
    return L[lang].categories[CATEGORIES.index(topic.category)]


def metadata(key, lang):
    l = L[lang]
    if key == ARCHIVE:
        heading, desc, seo = l.title, l.description, l.title
    else:
        ed = EDITIONS[key.removeprefix(PREFIX)][lang]
        heading, desc, seo = ed.title, ed.description, ed.seo_title
    return dict(title=f"{seo} | Rodinka", description=desc, og_title=heading,
                og_description=desc, og_alt=photo.alt[lang] if (photo := story_photo(key)) else l.image)


def crumbs(key, lang, paths, home, label):
    end = "Blog" if key == ARCHIVE else EDITIONS[key.removeprefix(PREFIX)][lang].title
    mid = "" if key == ARCHIVE else f'<li><a href="{paths[ARCHIVE][lang]}">Blog</a></li>'
    return f'<nav class="blog-crumb" aria-label="{e(label)}"><ol><li><a href="{paths["home"][lang]}">{e(home)}</a></li>{mid}<li aria-current="page">{e(end)}</li></ol></nav>'


def article_blocks(text):
    """Render the tiny, escaped Markdown subset used by editorial copy. No raw HTML."""
    rendered, heads = [], []
    mode, pending = None, []

    def flush():
        if pending:
            if mode == "list":
                rendered.append("<ul>" + "".join(f"<li>{e(s)}</li>" for s in pending) + "</ul>")
            else:
                paragraph = f"<p>{e(' '.join(pending))}</p>"
                rendered.append(f"<blockquote>{paragraph}</blockquote>" if mode == "quote" else paragraph)
            pending.clear()

    for line in text.splitlines():
        if not line.strip():
            flush()
            mode = None
        elif line.startswith("## "):
            flush()
            mode = None
            title, anchor = line[3:], f"section-{len(heads) + 1}"
            heads.append((anchor, title))
            rendered.append(f'<h2 id="{anchor}">{e(title)}</h2>')
        elif line.startswith("#"):
            raise ValueError(f"Unexpected Markdown heading: {line[:30]}")
        else:
            style, value = ("list",line[2:]) if line.startswith("- ") else ("quote",line[2:]) if line.startswith("> ") else ("p",line)
            if style != mode:
                flush()
                mode = style
            pending.append(value)
    flush()
    return "".join(rendered), heads


def card(topic, lang, related=False):
    key, ed = PREFIX+topic.key, EDITIONS[topic.key][lang]
    h = "h3" if related else "h2"
    stamp = f'<time datetime="{topic.date}">{fmt_date(topic.date,lang)}</time>'
    # The archive thumbnail illustrates the linked story; do not repeat it for screen readers.
    if not related and (photo := PHOTOS.get(topic.key)):
        stamp = (f'<div class="blog-card-foot">{stamp}'
                 f'<img src="{photo.webp(240)}" width="240" height="126" loading="lazy" '
                 'decoding="async" alt="" /></div>')
    return (f'<li class="blog-card" data-category="{topic.category}"><article>'
            f'<p class="blog-eyebrow">{e(category(topic,lang))}</p>'
            f'<{h}><a href="{PATHS[key][lang]}">{e(ed.title)}</a></{h}>'
            f'<p>{e(ed.description)}</p>{stamp}'
            '</article></li>')


def render(key, lang, paths, home, breadcrumb_label):
    l = L[lang]
    trail = crumbs(key, lang, paths, home, breadcrumb_label)
    if key == ARCHIVE:
        buttons = "".join(f'<button type="button" aria-pressed="{str(not value).lower()}" data-show-category="{value}">{e(label)}</button>'
                          for value, label in [("", l.all), *zip(CATEGORIES, l.categories)])
        cards = "".join(card(t, lang) for t in reversed(TOPICS))
        return f'''<div class="blog-shell blog-archive">{trail}
          <header class="blog-masthead"><p class="blog-eyebrow">Rodinka / Blog</p>
            <h1>{e(l.title)}</h1><section class="direct-answer blog-lead" aria-label="{e(l.title)}"><p>{e(l.intro)}</p></section>
          </header><div class="blog-filter" data-blog-filter hidden>
          <div class="blog-pills" role="group" aria-label="{e(l.filter)}">{buttons}</div>
          <output aria-live="polite">{e(l.results)}: <span>{len(TOPICS)}</span></output></div>
          <p class="blog-archive-note">{e(l.edition_note)}</p>
          <ol class="blog-grid">{cards}</ol></div>'''
    slug = key.removeprefix(PREFIX)
    topic, ed = BY_KEY[slug], EDITIONS[slug][lang]
    body, headers = article_blocks(ed.body)
    toc = "".join(f'<li><a href="#{anchor}">{e(title)}</a></li>' for anchor,title in headers)
    related = "".join(card(BY_KEY[t], lang, related=True) for t in topic.related)
    optional = ""
    if slug in FEATURES:
        feature, labels = FEATURES[slug]
        optional = f'<p class="blog-addendum"><a href="{paths[feature][lang]}">{e(labels[lang])}</a></p>'
    if (slug,lang) in REFERENCES:
        label, url = REFERENCES[slug,lang]
        optional += f'<p class="blog-addendum"><a href="{e(url)}">{e(label)}</a></p>'
    photo = PHOTOS.get(slug)
    lead_class = " blog-masthead-illustrated" if photo else ""
    picture = photo_img(photo, lang) if photo else ""
    return f'''<div class="blog-shell">{trail}<article class="blog-article"><header class="blog-masthead{lead_class}"><div class="blog-heading">
      <p class="blog-eyebrow">Rodinka / {e(category(topic, lang))}</p><h1>{e(ed.title)}</h1>
      <p class="blog-meta">{e(l.by)} · {e(l.date_label)}: <time datetime="{topic.date}">{fmt_date(topic.date,lang)}</time></p>
      <section class="direct-answer blog-lead" aria-label="{e(ed.title)}"><p>{e(ed.intro)}</p></section></div>{picture}</header><div class="blog-layout">
      <nav class="blog-toc" aria-label="{e(l.toc)}"><h2>{e(l.toc)}</h2><ol>{toc}</ol></nav><div class="blog-body">
      {body}{optional}</div></div>
      </article><aside class="blog-related" aria-label="{e(l.related)}"><h2>{e(l.related)}</h2>
      <ul class="blog-grid">{related}</ul><a class="text-link" href="{paths[ARCHIVE][lang]}">{e(l.archive)} →</a></aside></div>'''


def home_teaser(lang):
    l = L[lang]
    return (f'<aside class="founder-teaser section-inner" aria-labelledby="family-blog-home"><p class="section-kicker">Rodinka / Blog</p>'
            f'<h2 id="family-blog-home">{e(l.title)}</h2><p>{e(l.intro)}</p>'
            f'<a class="text-link" href="{PATHS[ARCHIVE][lang]}">{e(l.home_link)} →</a></aside>')


def schema_nodes(key, lang, webpage, paths, absolute, home_label):
    url = absolute(paths[key][lang]); hub = absolute(paths[ARCHIVE][lang]); home = absolute(paths["home"][lang])
    crumbs = [(home_label, home), ("Blog", hub)]
    org = absolute("/") + "#publisher"
    nodes = [{"@type":"Organization","@id":org,"name":"Rodinka","url":absolute("/")}]
    if key == ARCHIVE:
        entity = hub + "#blog"
        posts = [{"@id":absolute(PATHS[PREFIX+t.key][lang])+"#article"} for t in reversed(TOPICS)]
        nodes.append({"@type":"Blog","@id":entity,"url":url,"name":L[lang].title,"description":L[lang].description,
                      "inLanguage":lang,"publisher":{"@id":org},"blogPost":posts})
    else:
        topic = BY_KEY[key.removeprefix(PREFIX)]
        ed = EDITIONS[topic.key][lang]
        crumbs.append((ed.title,url)); entity = url+"#article"
        # No datePublished until the real first public release is known. Backdated archive dates
        # describe the editorial series, not publication or modification timestamps.
        nodes.append({"@type":"BlogPosting","@id":entity,"url":url,"headline":ed.title,"description":ed.description,
                      "inLanguage":lang,"mainEntityOfPage":{"@id":webpage["@id"]},"isPartOf":{"@id":hub+"#blog"},
                      "author":{"@id":org},"publisher":{"@id":org},"isAccessibleForFree":True,"dateCreated":topic.created,
                      **({"datePublished":topic.first_published} if topic.first_published else {}),
                      "articleSection":category(topic,lang),
                      **({"image":webpage["primaryImageOfPage"]} if topic.key in PHOTOS else {})})
    webpage["mainEntity"]={"@id":entity}
    webpage["breadcrumb"]={"@id":url+"#breadcrumb"}
    webpage.pop("about",None)  # These are family guides, not descriptions of the product.
    nodes.append({"@type":"BreadcrumbList","@id":url+"#breadcrumb","itemListElement":[
        {"@type":"ListItem","position":i,"name":label,"item":target}
        for i,(label,target) in enumerate(crumbs,1)]})
    return nodes
