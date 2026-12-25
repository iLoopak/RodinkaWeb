"""Generate the static multilingual Rodinka marketing site.

The generated HTML is committed so Vercel can keep serving the repository without
a build command. Run this file after editing shared templates or localized copy.
"""

from __future__ import annotations

import html
import json
import math
from datetime import date
from pathlib import Path

import comparisons as cmp
import founder
import family_blog as blog
import free_family_tools as ft
import locale_de
import locale_pl
import release_news_copy as news
from pro_planning_copy import PHOTO_SHARE_COPY, PRO_PLANNING_COPY


ROOT = Path(__file__).resolve().parent
SITE_URL = "https://mojerodinka.cz"
APP_URL = "https://app.mojerodinka.cz"
STORE_URLS = {
    "ios": "https://apps.apple.com/cz/app/rodinka-family-planner/id6827545676",
    "android": "https://play.google.com/store/apps/details?id=cz.rodinka.app",
}
# Official localized artwork; the destination URLs stay exactly as verified.
STORE_COPY = {
    "cs": ("Stáhnout aplikaci", "Nebo pokračovat ve webové aplikaci", "Přihlásit se", "Stáhnout v App Storu", "Stáhnout na Google Play"),
    "sk": ("Stiahnuť aplikáciu", "Alebo pokračovať vo webovej aplikácii", "Prihlásiť sa", "Stiahnuť v App Store", "Stiahnuť na Google Play"),
    "en": ("Download the app", "Or continue in the web app", "Sign in", "Download on the App Store", "Get it on Google Play"),
    "de": ("App herunterladen", "Oder in der Web-App fortfahren", "Anmelden", "Im App Store laden", "Jetzt bei Google Play"),
    "pl": ("Pobierz aplikację", "Lub przejdź do aplikacji internetowej", "Zaloguj się", "Pobierz w App Store", "Pobierz z Google Play"),
}
STORE_INTRO = {
    "cs": ("Stáhněte si Rodinku pro iOS nebo Android. Řeknete, kdo do rodiny patří a s čím má pomáhat, a můžete začít. K dispozici je i plnohodnotná webová verze.", "Na počítači můžete používat webovou aplikaci bez instalace. Ve Windows je alternativou také Microsoft Store."),
    "sk": ("Stiahnite si Rodinku pre iOS alebo Android. Poviete, kto do rodiny patrí a s čím má pomáhať, a môžete začať. K dispozícii je aj plnohodnotná webová verzia.", "Na počítači môžete používať webovú aplikáciu bez inštalácie. Vo Windows je alternatívou aj Microsoft Store."),
    "en": ("Download Rodinka for iOS or Android. Tell it who is in your family and what you need help with, and get started. The full web version is also available.", "On a computer, use the web app without installing anything. On Windows, the Microsoft Store is another option."),
    "de": ("Lade Rodinka für iOS oder Android herunter. Sag uns, wer zu deiner Familie gehört und wobei Rodinka helfen soll, und leg los. Die vollwertige Webversion ist ebenfalls verfügbar.", "Am Computer kannst du die Web-App ohne Installation nutzen. Unter Windows ist auch der Microsoft Store eine Alternative."),
    "pl": ("Pobierz Rodinkę na iOS lub Androida. Wskaż, kto należy do rodziny i w czym aplikacja ma pomagać, i zacznij. Dostępna jest też pełna wersja webowa.", "Na komputerze możesz korzystać z aplikacji webowej bez instalacji. W systemie Windows alternatywą jest też Microsoft Store."),
}
SOCIAL_PROFILES = (
    ("Instagram", "https://www.instagram.com/mojerodinka.cz/", "social-instagram"),
    ("Facebook", "https://www.facebook.com/profile.php?id=61595033996266", "social-facebook"),
    ("YouTube", "https://www.youtube.com/@MojeRodinkaCz", "social-youtube"),
)
GTM_CONTAINER_ID = "GTM-5FM9NJHK"
CONSENT_STORAGE_KEY = "rodinka_analytics_consent"
CONSENT_VERSION = 1
OG_IMAGE_WIDTH = 1794
OG_IMAGE_HEIGHT = 877
OG_IMAGES = {"cs": "/og-image.png", "sk": "/og-image-sk.png", "en": "/og-image-en.png"}
ASSET_VERSION = "20261202b"

# Self-hosted webfont, built by tools/build_fonts.py. The app sets every word in
# Manrope, so the site does too: one variable file (wght 500-800) carries body,
# headings and the brand, and it is the only font preload.
MANROPE_WOFF2 = "/assets/fonts/manrope-latin-ext-500-800.woff2"

# The comparison section: a hub, one page per competitor and an editorial guide.
# Copy and verified facts live in comparisons.py; this file only renders them.
VS_KEYS = tuple(f"vs_{key}" for key in cmp.COMPETITOR_ORDER)
COMPARE_KEYS = ("compare", *VS_KEYS, "best")

# Website languages. Czech is the default at the root; every other language
# lives under /<code>/. German and Polish copy comes from locale_de.py and
# locale_pl.py and is merged in by install_locale() below.
LOCALE_CODES = ("cs", "sk", "en", "de", "pl")

TOPIC_KEYS = ("planner", "calendar", "circle", "chores", "shopping", "meals", "trips", "memories", "documents", "baby", "app")


LOCALES = {
    "cs": {
        "lang": "cs",
        "og_locale": "cs_CZ",
        "home_path": "/",
        "site_description": "Rodinka je rodinný plánovač pro sdílený kalendář, úkoly, nákupy, jídla, výlety a rodinné vzpomínky — pro rodiče, děti i ty, kdo rodině pomáhají.",
        "claim": "Ať doma všechno klape.",
        "skip": "Přeskočit na obsah",
        "menu": "Nabídka",
        "nav": {"calendar": "Kalendář", "chores": "Úkoly", "shopping": "Nákupy", "meals": "Jídla", "trips": "Výlety", "memories": "Vzpomínky"},
        "open_app": "Otevřít aplikaci",
        "start": "Začít zdarma",
        "home": "Domů",
        "features": "Funkce",
        "primary_nav": "Hlavní navigace",
        "breadcrumb": "Cesta na webu",
        "about": "Rodinka",
        "learn_more": "Zjistit více",
        "related": "Související témata",
        "related_kicker": "DALŠÍ ČTENÍ",
        "language_label": "Jazyk webu",
        "theme_light_label": "Přepnout na světlý režim",
        "theme_dark_label": "Přepnout na tmavý režim",
        "footer_text": "Rodinný plánovač pro kalendář, úkoly, nákupy, výlety i vzpomínky — pro celou rodinu i ty, kdo jí pomáhají. Česky, slovensky, anglicky, německy a polsky.",
        "cta_note": "Bez platební karty. Na počítači funguje Rodinka i v prohlížeči.",
        "social_heading": "Sledujte Rodinku",
        "new_tab": "otevře se v nové kartě",
        "copyright": "© 2026 Rodinka",
        "app_label": "O aplikaci Rodinka",
        "cookie_settings": "Nastavení cookies",
        "consent_title": "Analytika webu",
        "consent_text": "Analytiku používáme, abychom porozuměli používání webu Rodinky a mohli ho zlepšovat. Spustí se až po vašem souhlasu.",
        "consent_allow": "Povolit analytiku",
        "consent_reject": "Odmítnout",
    },
    "sk": {
        "lang": "sk",
        "og_locale": "sk_SK",
        "home_path": "/sk/",
        "site_description": "Rodinka je rodinný plánovač pre zdieľaný kalendár, úlohy, nákupy, jedlá, výlety a rodinné spomienky — pre rodičov, deti aj tých, ktorí rodine pomáhajú.",
        "claim": "Nech doma všetko klape.",
        "skip": "Preskočiť na obsah",
        "menu": "Ponuka",
        "nav": {"calendar": "Kalendár", "chores": "Úlohy", "shopping": "Nákupy", "meals": "Jedlá", "trips": "Výlety", "memories": "Spomienky"},
        "open_app": "Otvoriť aplikáciu",
        "start": "Začať zadarmo",
        "home": "Domov",
        "features": "Funkcie",
        "primary_nav": "Hlavná navigácia",
        "breadcrumb": "Cesta na webe",
        "about": "Rodinka",
        "learn_more": "Zistiť viac",
        "related": "Súvisiace témy",
        "related_kicker": "ĎALŠIE ČÍTANIE",
        "language_label": "Jazyk webu",
        "theme_light_label": "Prepnúť na svetlý režim",
        "theme_dark_label": "Prepnúť na tmavý režim",
        "footer_text": "Rodinný plánovač pre kalendár, úlohy, nákupy, výlety aj spomienky — pre celú rodinu aj tých, ktorí jej pomáhajú. Po česky, slovensky, anglicky, nemecky a poľsky.",
        "cta_note": "Bez platobnej karty. Na počítači funguje Rodinka aj v prehliadači.",
        "social_heading": "Sledujte Rodinku",
        "new_tab": "otvorí sa na novej karte",
        "copyright": "© 2026 Rodinka",
        "app_label": "O aplikácii Rodinka",
        "cookie_settings": "Nastavenie cookies",
        "consent_title": "Analytika webu",
        "consent_text": "Analytiku používame, aby sme porozumeli používaniu webu Rodinky a mohli ho zlepšovať. Spustí sa až po vašom súhlase.",
        "consent_allow": "Povoliť analytiku",
        "consent_reject": "Odmietnuť",
    },
    "en": {
        "lang": "en",
        "og_locale": "en_US",
        "home_path": "/en/",
        "site_description": "Rodinka is a family organizer for a shared calendar, chores, shopping, meals, trips and family memories — for parents, children and the people who help.",
        "claim": "Keep the household running smoothly.",
        "skip": "Skip to content",
        "menu": "Menu",
        "nav": {"calendar": "Calendar", "chores": "Chores", "shopping": "Shopping", "meals": "Meals", "trips": "Trips", "memories": "Memories"},
        "open_app": "Open the app",
        "start": "Start for free",
        "home": "Home",
        "features": "Features",
        "primary_nav": "Primary navigation",
        "breadcrumb": "Breadcrumb",
        "about": "Rodinka",
        "learn_more": "Learn more",
        "related": "Related topics",
        "related_kicker": "KEEP EXPLORING",
        "language_label": "Website language",
        "theme_light_label": "Switch to light mode",
        "theme_dark_label": "Switch to dark mode",
        "footer_text": "A family organizer for the calendar, chores, shopping, trips and memories — for the whole family and the people who help. In Czech, Slovak, English, German and Polish.",
        "cta_note": "No payment card needed. On a computer, Rodinka also works in your browser.",
        "social_heading": "Follow Rodinka",
        "new_tab": "opens in a new tab",
        "copyright": "© 2026 Rodinka",
        "app_label": "About the Rodinka app",
        "cookie_settings": "Cookie settings",
        "consent_title": "Website analytics",
        "consent_text": "We use analytics to understand how Rodinka’s website is used and improve it. Analytics will only start after your consent.",
        "consent_allow": "Allow analytics",
        "consent_reject": "Reject",
    },
}


# Small per-language labels used by several templates.
DIRECT_ANSWER_LABELS = {"cs": "STRUČNÁ ODPOVĚĎ", "sk": "STRUČNÁ ODPOVEĎ", "en": "DIRECT ANSWER"}
SUPPORT_LABELS = {"cs": "Podpora Rodinky", "sk": "Podpora Rodinky", "en": "Rodinka support"}
CANONICAL_LABELS = {"cs": "Aktuální dokument v aplikaci Rodinka", "sk": "Aktuálny dokument v aplikácii Rodinka", "en": "Current document in the Rodinka app"}
LANGUAGE_SWITCH = {"cs": ("CZ", "Čeština"), "sk": ("SK", "Slovenčina"), "en": ("EN", "English")}


PATHS = {
    "home": {"cs": "/", "sk": "/sk/", "en": "/en/"},
    "planner": {"cs": "/rodinny-planovac/", "sk": "/sk/rodinny-planovac/", "en": "/en/family-planner/"},
    "calendar": {"cs": "/rodinny-kalendar/", "sk": "/sk/rodinny-kalendar/", "en": "/en/family-calendar/"},
    "shopping": {"cs": "/sdileny-nakupni-seznam/", "sk": "/sk/zdielany-nakupny-zoznam/", "en": "/en/shared-shopping-list/"},
    "chores": {"cs": "/ukoly-pro-rodinu/", "sk": "/sk/ulohy-pre-rodinu/", "en": "/en/family-chores/"},
    "meals": {"cs": "/planovani-jidla/", "sk": "/sk/planovanie-jedal/", "en": "/en/meal-planning/"},
    "app": {"cs": "/aplikace-pro-rodinu/", "sk": "/sk/aplikacia-pre-rodinu/", "en": "/en/family-organizer/"},
    "baby": {"cs": "/priprava-na-miminko/", "sk": "/sk/priprava-na-babatko/", "en": "/en/preparing-for-a-baby/"},
    "memories": {"cs": "/rodinne-vzpominky/", "sk": "/sk/rodinne-spomienky/", "en": "/en/family-memories/"},
    "documents": {"cs": "/hlidani-platnosti-dokladu/", "sk": "/sk/strazenie-platnosti-dokladov/", "en": "/en/document-expiry-reminders/"},
    "trips": {"cs": "/rodinne-vylety/", "sk": "/sk/rodinne-vylety/", "en": "/en/family-trips/"},
    "circle": {"cs": "/sirsi-rodina/", "sk": "/sk/sirsia-rodina/", "en": "/en/extended-family/"},
    "compare": {"cs": "/srovnani/", "sk": "/sk/porovnanie/", "en": "/en/compare/"},
    "vs_familia": {"cs": "/srovnani/rodinka-vs-familia/", "sk": "/sk/porovnanie/rodinka-vs-familia/", "en": "/en/compare/rodinka-vs-familia/"},
    "vs_familywall": {"cs": "/srovnani/rodinka-vs-familywall/", "sk": "/sk/porovnanie/rodinka-vs-familywall/", "en": "/en/compare/rodinka-vs-familywall/"},
    "vs_cozi": {"cs": "/srovnani/rodinka-vs-cozi/", "sk": "/sk/porovnanie/rodinka-vs-cozi/", "en": "/en/compare/rodinka-vs-cozi/"},
    "best": {"cs": "/nejlepsi-rodinne-planovace/", "sk": "/sk/najlepsie-rodinne-planovace/", "en": "/en/best-family-planner-apps/"},
    # Paddle reviews these exact public paths; they keep one slug in every language.
    "founder": founder.PATHS,
    "pricing": {"cs": "/pricing/", "sk": "/sk/pricing/", "en": "/en/pricing/"},
    "refunds": {"cs": "/refund-policy/", "sk": "/sk/refund-policy/", "en": "/en/refund-policy/"},
    "terms": {"cs": "/terms/", "sk": "/sk/terms/", "en": "/en/terms/"},
    "privacy": {"cs": "/privacy/", "sk": "/sk/privacy/", "en": "/en/privacy/"},
}


RELATED = {
    "planner": ("calendar", "circle", "best"),
    "calendar": ("planner", "circle", "chores"),
    "circle": ("calendar", "planner", "memories"),
    "shopping": ("meals", "planner", "app"),
    "chores": ("calendar", "planner", "app"),
    "meals": ("shopping", "calendar", "planner"),
    "trips": ("memories", "calendar", "documents"),
    "memories": ("trips", "baby", "circle"),
    "documents": ("trips", "calendar", "app"),
    "baby": ("memories", "planner", "app"),
    "app": ("planner", "circle", "compare"),
}


PRODUCT_IMAGE_WIDTH = 900
PRODUCT_IMAGE_HEIGHT = 1951

DIRECT_ANSWERS = {
    "cs": {
        "home": (
            "Co je Rodinka a jak pomáhá s organizací rodiny?",
            "Rodinka je rodinný plánovač, ve kterém má domácnost společný kalendář, úkoly, nákupní seznam a plán jídel — a k tomu výlety, rodinné vzpomínky a hlídání dokladů. Dospělí pracují se stejným aktuálním přehledem a děti mohou mít vlastní přihlášení se svými úkoly. Zapojit můžete i prarodiče a další blízké, klidně z jejich vlastní Rodinky: uvidí jen termíny, na které je vyberete jako doprovod.",
        ),
        "planner": (
            "Jak funguje rodinný plánovač?",
            "Rodinný plánovač soustředí společné termíny, povinnosti a praktické seznamy do jednoho rodinného prostoru. V Rodince tak rychle zjistíte, kdo dnes vyzvedává dítě, co je potřeba doma zařídit a co koupit. Každý vidí stejnou aktuální informaci a organizování nemusí ležet jen na jednom člověku.",
        ),
        "calendar": (
            "Jak sdílet rodinný kalendář mezi rodiči?",
            "V Rodince používají dospělí jeden společný rodinný prostor a zapisují události do stejného kalendáře. U kroužku, návštěvy nebo výletu je pak na jednom místě termín, účastníci i domluvený doprovod. Změnu uvidí oba bez přepisování mezi dvěma kalendáři a narozeniny, jmeniny či státní svátky se ukazují jako tichá vrstva, která neblokuje čas.",
        ),
        "shopping": (
            "Jak mít společný nákupní seznam pro celou domácnost?",
            "V Rodince má domácnost jeden sdílený nákupní seznam, do kterého mohou členové průběžně přidávat položky. V obchodě se nakoupené věci odškrtávají ve stejném seznamu, takže všichni vidí aktuální stav. Není potřeba posílat novou verzi seznamu před každým nákupem.",
        ),
        "chores": (
            "Jak rozdělit domácí úkoly mezi členy rodiny?",
            "Nejdřív sepište konkrétní povinnosti a u každé určete, kdo ji má zařídit a do kdy. Rodinka udržuje toto rozdělení viditelné pro domácnost, takže úkoly nezůstávají jen v hlavě jednoho rodiče. Dětem lze vybírat jednoduché povinnosti odpovídající jejich věku.",
        ),
        "meals": (
            "Jak plánovat jídla na celý týden pro rodinu?",
            "Začněte rodinným programem a ke dnům přiřaďte jídla podle času, který bude na přípravu. V Rodince zůstane týdenní plán jídel vedle ostatních rodinných plánů a chybějící suroviny můžete přidat do společného nákupního seznamu. Jeden volnější den pomůže využít zbytky nebo reagovat na změnu programu.",
        ),
        "app": (
            "Jaká aplikace pomůže s organizací rodiny?",
            "Dobrá aplikace pro rodinu rychle odpoví na běžné otázky: kdo co dnes má, kdo něco zařídí a co je potřeba koupit. Rodinka spojuje rodinný kalendář, úkoly, nákupní seznam a jídelníček a přidává k nim výlety, vzpomínky, přání, doklady, zdravotní termíny i rodinný chat. Zapojit do ní můžete i prarodiče a pomocníky, kteří mají vlastní Rodinku. Stáhnete ji z App Storu nebo Google Play a na počítači ji používáte v prohlížeči.",
        ),
        "memories": (
            "Kam ukládat dětské milníky a rodinné vzpomínky?",
            "Rodinka vede rodinné vzpomínky jako jednu společnou kroniku: dětské milníky, rodinné poklady, dětské hlášky i společné zážitky s fotografií se řadí na jednu časovou osu a každou vzpomínku můžete přiřadit konkrétnímu členovi rodiny. Na obrazovce Dnes se občas připomene, co se stalo v tentýž den v minulých letech, a z milníku si můžete připravit kartičku k vytištění.",
        ),
        "documents": (
            "Jak hlídat platnost pasů a dokladů celé rodiny?",
            "Zapište ke každému dokladu, komu patří a do kdy platí. Rodinka pak ve výchozím nastavení připomene konec platnosti 180, 90, 30 a 7 dní předem, takže na končící pas nebo občanku nepřijdete až týden před dovolenou. Doklady vidí jen dospělí členové rodiny a připomínky respektují tiché hodiny, které si nastavíte.",
        ),
        "baby": (
            "Jak se připravit na miminko společně s partnerem?",
            "Rodinka spojuje orientační cestu po týdnech, praktické přípravy a společný výběr jména v jednom rodinném prostoru. Oba rodiče tak vidí, co už mají připravené, co ještě chtějí zařídit a která jména zvažují. Nejde o zdravotní těhotenský tracker, ale o společnou organizaci před narozením dítěte.",
        ),
        "circle": (
            "Jak zapojit prarodiče a další blízké do rodinného plánu?",
            "Prarodiče ani další blízcí nemusí vidět celý váš rodinný kalendář. Pozvete je jako pomocníky a vyberete jako doprovod: uvidí jen tyto termíny — v Moje pomoc, a pokud mají vlastní Rodinku, i ve svém kalendáři, kde je nikdo další z jejich rodiny nevidí. U každého termínu odpoví, jestli půjdou. Kdo účet nemá, potvrdí jednotlivý termín odkazem.",
        ),
        "trips": (
            "Jak naplánovat rodinný výlet, aby rozhodovala celá rodina?",
            "V Rodince si rodina průběžně ukládá tipy na výlety a dovolené — stačí vložit odkaz. Z vybraných tipů složíte plán cesty, každý v rodině u tipu hlasuje a dospělý vybraný tip jedním krokem převede do rodinného kalendáře. Po návratu z výletu uděláte rodinnou vzpomínku.",
        ),
    },
    "sk": {
        "home": (
            "Čo je Rodinka a ako pomáha s organizáciou rodiny?",
            "Rodinka je rodinný plánovač, v ktorom má domácnosť spoločný kalendár, úlohy, nákupný zoznam a plán jedál — a k tomu výlety, rodinné spomienky a stráženie dokladov. Dospelí pracujú s rovnakým aktuálnym prehľadom a deti môžu mať vlastné prihlásenie so svojimi úlohami. Zapojiť môžete aj starých rodičov a ďalších blízkych, pokojne z ich vlastnej Rodinky: uvidia len termíny, na ktoré ich vyberiete ako sprievod.",
        ),
        "planner": (
            "Ako funguje rodinný plánovač?",
            "Rodinný plánovač sústreďuje spoločné termíny, povinnosti a praktické zoznamy do jedného rodinného priestoru. V Rodinke tak rýchlo zistíte, kto dnes vyzdvihne dieťa, čo treba doma zariadiť a čo kúpiť. Každý vidí rovnakú aktuálnu informáciu a organizovanie nemusí zostať iba na jednom človeku.",
        ),
        "calendar": (
            "Ako zdieľať rodinný kalendár medzi rodičmi?",
            "V Rodinke dospelí používajú jeden spoločný rodinný priestor a udalosti zapisujú do rovnakého kalendára. Pri krúžku, návšteve alebo výlete je potom na jednom mieste termín, účastníci aj dohodnutý sprievod. Zmenu uvidia obaja bez prepisovania medzi dvoma kalendármi a narodeniny či výročia sa zobrazujú ako tichá vrstva, ktorá neblokuje čas.",
        ),
        "shopping": (
            "Ako mať spoločný nákupný zoznam pre celú domácnosť?",
            "V Rodinke má domácnosť jeden zdieľaný nákupný zoznam, do ktorého môžu členovia priebežne pridávať položky. V obchode sa nakúpené veci odškrtávajú v rovnakom zozname, takže všetci vidia aktuálny stav. Pred každým nákupom netreba posielať novú verziu zoznamu.",
        ),
        "chores": (
            "Ako rozdeliť domáce úlohy medzi členov rodiny?",
            "Najprv spíšte konkrétne povinnosti a pri každej určte, kto ju má zariadiť a dokedy. Rodinka udržiava toto rozdelenie viditeľné pre domácnosť, takže úlohy nezostanú iba v hlave jedného rodiča. Deťom môžete vybrať jednoduché povinnosti primerané ich veku.",
        ),
        "meals": (
            "Ako plánovať jedlá na celý týždeň pre rodinu?",
            "Začnite rodinným programom a ku dňom priraďte jedlá podľa času, ktorý bude na prípravu. V Rodinke zostane týždenný plán jedál vedľa ostatných rodinných plánov a chýbajúce suroviny môžete pridať do spoločného nákupného zoznamu. Jeden voľnejší deň pomôže využiť zvyšky alebo reagovať na zmenu programu.",
        ),
        "app": (
            "Aká aplikácia pomôže s organizáciou rodiny?",
            "Dobrá aplikácia pre rodinu rýchlo odpovie na bežné otázky: kto čo dnes má, kto niečo zariadi a čo treba kúpiť. Rodinka spája rodinný kalendár, úlohy, nákupný zoznam a jedálniček a pridáva k nim výlety, spomienky, priania, doklady, zdravotné termíny aj rodinný chat. Zapojiť do nej môžete aj starých rodičov a pomocníkov, ktorí majú vlastnú Rodinku. Stiahnete ju z App Store alebo Google Play a na počítači ju používate v prehliadači.",
        ),
        "memories": (
            "Kam ukladať detské míľniky a rodinné spomienky?",
            "Rodinka vedie rodinné spomienky ako jednu spoločnú kroniku: detské míľniky, rodinné poklady, detské hlášky aj spoločné zážitky s fotografiou sa radia na jednu časovú os a každú spomienku môžete priradiť konkrétnemu členovi rodiny. Na obrazovke Dnes sa občas pripomenie, čo sa stalo v ten istý deň v minulých rokoch, a z míľnika si môžete pripraviť kartičku na vytlačenie.",
        ),
        "documents": (
            "Ako strážiť platnosť pasov a dokladov celej rodiny?",
            "Zapíšte ku každému dokladu, komu patrí a dokedy platí. Rodinka potom v predvolenom nastavení pripomenie koniec platnosti 180, 90, 30 a 7 dní vopred, takže na končiaci pas alebo občiansky preukaz neprídete až týždeň pred dovolenkou. Doklady vidia len dospelí členovia rodiny a pripomienky rešpektujú tiché hodiny, ktoré si nastavíte.",
        ),
        "baby": (
            "Ako sa pripraviť na bábätko spoločne s partnerom?",
            "Rodinka spája orientačnú cestu po týždňoch, praktické prípravy a spoločný výber mena v jednom rodinnom priestore. Obaja rodičia tak vidia, čo už majú pripravené, čo ešte chcú zariadiť a ktoré mená zvažujú. Nejde o zdravotný tehotenský tracker, ale o spoločnú organizáciu pred narodením dieťaťa.",
        ),
        "circle": (
            "Ako zapojiť starých rodičov a ďalších blízkych do rodinného plánu?",
            "Starí rodičia ani ďalší blízki nemusia vidieť celý váš rodinný kalendár. Pozvete ich ako pomocníkov a vyberiete ako sprievod: uvidia len tieto termíny — v Moja pomoc, a ak majú vlastnú Rodinku, aj vo svojom kalendári, kde ich nikto ďalší z ich rodiny nevidí. Pri každom termíne odpovedia, či pôjdu. Kto účet nemá, potvrdí jednotlivý termín odkazom.",
        ),
        "trips": (
            "Ako naplánovať rodinný výlet, aby rozhodovala celá rodina?",
            "V Rodinke si rodina priebežne ukladá tipy na výlety a dovolenky — stačí vložiť odkaz. Z vybraných tipov zostavíte plán cesty, každý v rodine pri tipe hlasuje a dospelý vybraný tip jedným krokom prenesie do rodinného kalendára. Po návrate z výletu z neho spravíte rodinnú spomienku.",
        ),
    },
    "en": {
        "home": (
            "What is Rodinka, and how does it help organize family life?",
            "Rodinka is a family organizer with a shared calendar, chores, shopping list and meal plan — plus trips, family memories and document expiry tracking. The adults work from the same current overview, and children can have their own sign-in with their own chores. Grandparents and others who help with the children can join in too, even from their own Rodinka, seeing only the sessions you pick them for as the companion.",
        ),
        "planner": (
            "How does a family planner work?",
            "A family planner keeps shared dates, responsibilities and practical lists in one household space. In Rodinka, you can quickly see who is picking up today, what needs doing at home and what the family needs to buy. Everyone works from the same current information, so the organizing does not have to sit with one person.",
        ),
        "calendar": (
            "How can parents share a family calendar?",
            "The adults use one shared family space in Rodinka and add events to the same calendar. An activity, appointment or trip keeps the date, the participants and who is going with them together. Both parents see the change without copying it between separate calendars, and birthdays or anniversaries show up as a quiet layer that does not block time.",
        ),
        "shopping": (
            "How do you keep a shared shopping list for the whole household?",
            "Rodinka gives the household one shared shopping list that family members can update as things run out. Items are checked off in that same list while somebody shops, so everyone sees the current state. There is no need to send a new version before every grocery trip.",
        ),
        "chores": (
            "How can you divide household chores between family members?",
            "Start with specific responsibilities and give each one an owner and a realistic due date. Rodinka keeps that agreement visible to the household, so the list does not live only in one parent’s head. Children can take on simple chores that suit their age.",
        ),
        "meals": (
            "How do you plan a week of meals for a family?",
            "Start with the family schedule and match meals to the time available on each day. Rodinka keeps the weekly meal plan beside the rest of the family plan, and missing ingredients can go onto the shared shopping list. Leaving one flexible evening makes room for leftovers or an unexpected change.",
        ),
        "app": (
            "What kind of app helps organize family life?",
            "A useful family organizer answers everyday questions quickly: what is happening today, who is handling something and what needs to be bought. Rodinka combines a family calendar, chores, a shopping list and a meal plan, and adds trips, memories, wish lists, documents, health appointments and a family chat. Grandparents and helpers can be part of it too, even if they run their own Rodinka. Get it from the App Store or Google Play, and use it in a browser on a computer.",
        ),
        "memories": (
            "Where can a family keep children’s milestones and memories?",
            "Rodinka keeps family memories as one shared chronicle: children’s milestones, family treasures, things kids say and shared experiences with their photos sit on a single timeline, and every memory can belong to a particular family member. The Today screen occasionally resurfaces what happened on the same date in earlier years, and a milestone can be turned into a card you print at home.",
        ),
        "documents": (
            "How can a family track passport and ID expiry dates?",
            "Record who each document belongs to and when it expires. By default Rodinka then reminds you 180, 90, 30 and 7 days before it expires, so an expiring passport or ID card does not surface a week before the holiday. Documents are visible to adults only, and reminders respect the quiet hours your household sets.",
        ),
        "baby": (
            "How can partners prepare for a baby together?",
            "Rodinka brings a light week-by-week journey, practical preparations and choosing a name into one shared family space. Both parents can see what is ready, what they still want to arrange and which names they are considering. It is not a medical pregnancy tracker; it helps the family organize together before the baby arrives.",
        ),
        "circle": (
            "How can grandparents and others close to you join the family plan?",
            "Grandparents and others who help with the children don’t need to see your whole family calendar. Invite them as helpers and pick them as the companion: they see only those sessions — in My help and, if they have their own Rodinka, in their own calendar, where nobody else in their family can see them. For each session they answer whether they can go. Someone without an account can confirm a single session by link.",
        ),
        "trips": (
            "How can a family plan a trip that everyone gets a say in?",
            "In Rodinka the family collects trip and holiday ideas as they come up — pasting a link is enough. A few ideas become a trip plan, everyone in the family votes on each one, and an adult turns the chosen idea into a calendar event in one step. After the trip, it can become a family memory.",
        ),
    },
}


PRODUCT_PROOFS = {
    "home": {
        "src": "/assets/product/rodinka-today-family-overview.webp",
        "alt": {
            "cs": "Obrazovka Dnes v Rodince s denní linkou rodiny a dnešním programem aktivit a úkolů",
            "sk": "Obrazovka Dnes v Rodinke s dennou linkou rodiny a dnešným programom aktivít a úloh",
            "en": "The Today screen in Rodinka with the family’s day line and today’s schedule of activities and chores",
        },
        "caption": {
            "cs": "Na jedné obrazovce vidíte, kdo má kdy program, a pod denní linkou celý dnešní rozpis aktivit i úkolů.",
            "sk": "Na jednej obrazovke vidíte, kto má kedy program, a pod dennou linkou celý dnešný rozpis aktivít aj úloh.",
            "en": "One screen shows who is busy when and, below the day line, today’s full list of activities and chores.",
        },
    },
    "planner": {
        "src": "/assets/product/rodinka-family-planning.webp",
        "alt": {
            "cs": "Obrazovka Plánovat v Rodince s domácími úkoly, aktivitami, zdravím, jídlem a dokumenty",
            "sk": "Obrazovka Plánovať v Rodinke s domácimi úlohami, aktivitami, zdravím, jedlom a dokumentmi",
            "en": "Rodinka’s Plan screen with household chores, activities, health, meals and documents",
        },
        "caption": {
            "cs": "Přehled Plánovat spojuje oblasti, které rodina řeší opakovaně, a u každé ukazuje nejbližší věc i to, kdo ji má na starosti.",
            "sk": "Prehľad Plánovať spája oblasti, ktoré rodina rieši opakovane, a pri každej ukazuje najbližšiu vec aj to, kto ju má na starosti.",
            "en": "The Plan overview brings recurring parts of family life together and shows the next item in each one and who is handling it.",
        },
    },
    "calendar": {
        "src": "/assets/product/rodinka-shared-family-calendar.webp",
        "alt": {
            "cs": "Měsíční pohled sdíleného rodinného kalendáře v Rodince, kde má každý člen rodiny svou barvu",
            "sk": "Mesačný pohľad zdieľaného rodinného kalendára v Rodinke, kde má každý člen rodiny svoju farbu",
            "en": "Month view of Rodinka’s shared family calendar, where every family member has their own colour",
        },
        "caption": {
            "cs": "V měsíčním kalendáři barevné tečky ukazují, kdo má který den program, a pod mřížkou je rozpis vybraného dne.",
            "sk": "V mesačnom kalendári farebné bodky ukazujú, kto má ktorý deň program, a pod mriežkou je rozpis vybraného dňa.",
            "en": "In the month view, coloured dots show who has plans on which day, with the selected day listed below the grid.",
        },
    },
    "shopping": {
        "src": "/assets/product/rodinka-shared-shopping-list.webp",
        "alt": {
            "cs": "Sdílený nákupní seznam v Rodince s položkami v kategoriích, množstvím a tím, kdo je přidal a kdo je nakoupí",
            "sk": "Zdieľaný nákupný zoznam v Rodinke s položkami v kategóriách, množstvom a tým, kto ich pridal a kto ich nakúpi",
            "en": "Rodinka shared shopping list with items grouped by category, quantities, who added them and who will buy them",
        },
        "caption": {
            "cs": "Seznam je synchronizovaný a rozdělený do kategorií; u položky je vidět množství, kdo ji přidal a kdo ji nakoupí.",
            "sk": "Zoznam je synchronizovaný a rozdelený do kategórií; pri položke vidno množstvo, kto ju pridal a kto ju nakúpi.",
            "en": "The list stays synchronized and grouped by category; each item shows the quantity, who added it and who will buy it.",
        },
    },
    "chores": {
        "src": "/assets/product/rodinka-family-chores.webp",
        "alt": {
            "cs": "Obrazovka Úkoly v Rodince s rychlými úkoly a úkoly přiřazenými dětem, včetně opakování a odměny",
            "sk": "Obrazovka Úlohy v Rodinke s rýchlymi úlohami a úlohami priradenými deťom vrátane opakovania a odmeny",
            "en": "Rodinka’s Tasks screen with quick tasks and chores assigned to children, including repeats and rewards",
        },
        "caption": {
            "cs": "Úkol má člověka, opakování i případnou odměnu. Dítě ho odškrtne, rodič potvrdí splnění a částka se připíše.",
            "sk": "Úloha má človeka, opakovanie aj prípadnú odmenu. Dieťa ju odškrtne, rodič potvrdí splnenie a suma sa pripíše.",
            "en": "Each chore has a person, a repeat and, if you like, a reward. A child ticks it off, a parent confirms and the amount is credited.",
        },
    },
    "app": {
        "src": "/assets/product/rodinka-today-family-overview.webp",
        "alt": {
            "cs": "Obrazovka Dnes v Rodince se společným programem celé rodiny, aktivitami a úkoly na jednom místě",
            "sk": "Obrazovka Dnes v Rodinke so spoločným programom celej rodiny, aktivitami a úlohami na jednom mieste",
            "en": "Rodinka’s Today screen with the whole family’s schedule, activities and chores in one place",
        },
        "caption": {
            "cs": "Obrazovka Dnes odpoví na každodenní otázky: kdo má kdy program, co je potřeba udělat a co rodinu ještě čeká.",
            "sk": "Obrazovka Dnes odpovie na každodenné otázky: kto má kedy program, čo treba urobiť a čo rodinu ešte čaká.",
            "en": "The Today screen answers the everyday questions: who is busy when, what needs doing and what is still ahead.",
        },
    },
    "memories": {
        "src": "/assets/product/rodinka-family-memories.webp",
        "alt": {
            "cs": "Obrazovka Vzpomínky v Rodince s rodinnou časovou osou, fotkou z podzimní procházky a filtry pro milníky a poklady",
            "sk": "Obrazovka Spomienky v Rodinke s rodinnou časovou osou, fotkou z jesennej prechádzky a filtrami pre míľniky a poklady",
            "en": "The Memories screen in Rodinka with the family timeline, a photo from an autumn walk and filters for milestones and treasures",
        },
        "caption": {
            "cs": "Zážitky s fotkou, dětské milníky i rodinné poklady se řadí na jednu společnou časovou osu a dají se filtrovat.",
            "sk": "Zážitky s fotkou, detské míľniky aj rodinné poklady sa radia na jednu spoločnú časovú os a dajú sa filtrovať.",
            "en": "Experiences with a photo, children’s milestones and family treasures share one timeline you can filter.",
        },
    },
    "baby": {
        "src": "/assets/product/rodinka-expected-child.webp",
        "alt": {
            "cs": "Dva telefony s funkcí Miminko na cestě v Rodince, přehledem příprav a společným výběrem jména",
            "sk": "Dva telefóny s funkciou Bábätko na ceste v Rodinke, prehľadom príprav a spoločným výberom mena",
            "en": "Two phones showing Rodinka’s expected-child journey, preparation checklist and shared name choices",
        },
        "caption": {
            "cs": "Rodinka spojuje orientační cestu po týdnech, praktické přípravy a společný výběr jména.",
            "sk": "Rodinka spája orientačnú cestu po týždňoch, praktické prípravy a spoločný výber mena.",
            "en": "Rodinka brings a light week-by-week journey, practical preparations and choosing a name together.",
        },
    },
}


HOME_BABY_STORY = {
    "src": "/assets/product/rodinka-expected-child.webp",
    "cs": {
        "kicker": "NOVÁ KAPITOLA RODINY",
        "title": "Čekáte miminko? Připravíme se spolu.",
        "text": "Od orientační cesty po týdnech přes praktické přípravy až po jména, která se vám líbí. Rodinka pomůže oběma rodičům držet přípravy pohromadě.",
        "link": "Příprava na miminko",
        "alt": "Dva telefony s funkcí Miminko na cestě v Rodince, cestou po týdnech, přípravami a výběrem jména",
        "caption": "Miminko na cestě dává dospělým společný přehled příprav před příchodem nového člena rodiny.",
    },
    "sk": {
        "kicker": "NOVÁ KAPITOLA RODINY",
        "title": "Čakáte bábätko? Pripravíme sa spolu.",
        "text": "Od orientačnej cesty po týždňoch cez praktické prípravy až po mená, ktoré sa vám páčia. Rodinka pomôže obom rodičom udržať prípravy pokope.",
        "link": "Príprava na bábätko",
        "alt": "Dva telefóny s funkciou Bábätko na ceste v Rodinke, cestou po týždňoch, prípravami a výberom mena",
        "caption": "Bábätko na ceste dáva dospelým spoločný prehľad príprav pred príchodom nového člena rodiny.",
    },
    "en": {
        "kicker": "A NEW CHAPTER FOR YOUR FAMILY",
        "title": "Expecting a baby? Get ready together.",
        "text": "From a light week-by-week journey to practical preparations and names you both like, Rodinka helps parents keep the next chapter in one shared place.",
        "link": "Preparing for a baby",
        "alt": "Two phones showing Rodinka’s expected-child journey, practical preparations and shared name choices",
        "caption": "Expected Child gives adults one shared view of family preparations before the new arrival.",
    },
}


# The promo spot has a localized voice-over for each homepage. "stem" is the
# file prefix in /assets/video/; phones get the 9:16 cut and poster,
# everything else 16:9. The spot ends on a "try Rodinka" pill drawn into the
# picture, and script.js lays a real app link over it: "cta" is the pill's
# label, "cta_from" the second it appears and "cta_width" its width in pixels
# of the 1080 px cuts. Measure all three again whenever a spot is re-rendered.
HOME_SPOT = {
    "cs": {
        "stem": "/assets/video/rodinka-spot",
        "kicker": "RODINKA ZA 50 VTEŘIN",
        "title": "Rodina je ten nejkrásnější chaos.",
        "lead": "Jedno obyčejné ráno — od otázek na lednici po společný víkend.",
        "play": "Pusťte si Rodinku",
        "meta": "Video · 0:50 · se zvukem",
        "label": "Přehrát video o Rodince, 50 sekund se zvukem",
        "cta": "Vyzkoušet Rodinku",
        "cta_from": "43.4",
        "cta_width": "540",
    },
    "sk": {
        "stem": "/assets/video/rodinka-spot-sk",
        "kicker": "RODINKA ZA 50 SEKÚND",
        "title": "Rodina je ten najkrajší chaos.",
        "lead": "Jedno obyčajné ráno — od otázok na chladničke po spoločný víkend.",
        "play": "Pustite si Rodinku",
        "meta": "Video · 0:50 · so zvukom",
        "label": "Prehrať video o Rodinke, 50 sekúnd so zvukom",
        "cta": "Vyskúšať Rodinku",
        "cta_from": "42.9",
        "cta_width": "510",
    },
    "en": {
        "stem": "/assets/video/rodinka-spot-en",
        "kicker": "RODINKA IN 50 SECONDS",
        "title": "Family is the most beautiful chaos.",
        "lead": "One ordinary morning — from questions on the fridge to a weekend together.",
        "play": "Watch Rodinka",
        "meta": "Video · 0:50 · with sound",
        "label": "Play the Rodinka video, 50 seconds with sound",
        "cta": "Try Rodinka",
        "cta_from": "43.8",
        "cta_width": "372",
    },
}
SPOT_TALL_MEDIA = "(max-width: 560px)"


# "Každodenní Rodinka": the short 9:16 episodes from Rodinka/promo/rodinka-spot
# (src/episodes/epNN). Each one sells a single everyday moment, so it plays on
# the topic page whose problem it tells ("page", in the problem section) and all
# of them play on the homepage, where "link" leads to the feature. "Co nás dnes
# čeká?" is about the Today screen as a whole and has no topic page of its own.
# The voices and the words drawn in the picture are Czech, so only the Czech
# pages carry the series until localized renders exist. "stem" is the file name
# in /assets/video/ (.mp4 and a 720 px .webp poster), "seconds" the rounded
# running time; re-measure it whenever an episode is re-rendered.
SERIES = {
    "cs": {
        "kicker": "KAŽDODENNÍ RODINKA",
        "title": "Malé chvíle, které zná každá rodina",
        "lead": "Kdo dnes vyzvedává, co máme koupit, kam pojedeme o víkendu — a co si chceme pamatovat. Sedm krátkých videí o tom, jak s tím pomáhá Rodinka.",
        "list": "Videa ze série Každodenní Rodinka",
        "play": "Přehrát video",
        "meta": "{time} · se zvukem",
        "label": "Přehrát video „{title}“, {seconds} sekund se zvukem",
        "episodes": (
            {
                "stem": "kazdodenni-rodinka-01-kdo-dnes-vyzvedava",
                "seconds": 17,
                "page": "calendar",
                "title": "Kdo dnes vyzvedává?",
                "text": "Máma i táta počítají s tím, že Kubu ze školky vyzvedne ten druhý. V Rodince je u vyzvednutí rovnou vidět, kdo ho doprovází.",
            },
            {
                "stem": "kazdodenni-rodinka-02-co-mame-koupit",
                "seconds": 16,
                "page": "shopping",
                "title": "Co máme koupit?",
                "text": "Odpovědi z rodinného chatu chodí po jedné a máslo až u pokladny. Sdílený nákupní seznam je má pohromadě, roztříděné a k odškrtnutí.",
            },
            {
                "stem": "kazdodenni-rodinka-03-v-kolik-ma-krouzek",
                "seconds": 14,
                "page": "planner",
                "title": "V kolik má dneska kroužek?",
                "text": "Ve čtyři, nebo v pět? Denní linka na obrazovce Dnes ukáže, že Ema má judo v půl páté a kdo ji veze.",
            },
            {
                "stem": "kazdodenni-rodinka-04-kam-jsme-chteli-jet",
                "seconds": 18,
                "page": "trips",
                "title": "Kam jsme to chtěli jet?",
                "text": "Nápady na výlet leží v chatu, ve screenshotech i na babiččině pohlednici. V Rodince se sejdou v Zásobníku nápadů, kde si rodina jeden vybere a naplánuje.",
            },
            {
                "stem": "kazdodenni-rodinka-05-co-nas-dnes-ceka",
                "seconds": 16,
                "page": None,
                "link": "planner",
                "title": "Co nás dnes čeká?",
                "text": "Obyčejné ráno u snídaně. Jeden pohled na obrazovku Dnes a všichni vědí, kdo co má, kdo koho vyzvedne a kde se večer sejdou.",
            },
            {
                "stem": "kazdodenni-rodinka-06-kde-jsme-to-resili",
                "seconds": 14,
                "page": "app",
                "title": "Kde jsme to řešili?",
                "text": "Babiččina sedmdesátka probraná v chatu, v kalendáři, na lepíku i v e-mailu. V Rodince z toho zůstane jedna obrazovka: oslava, dort a co ještě koupit.",
            },
            {
                "stem": "kazdodenni-rodinka-07-tohle-si-chceme-pamatovat",
                "seconds": 25,
                "page": "memories",
                "title": "Tohle si chceme pamatovat.",
                "text": "Kuba jede poprvé sám na kole a máma si fotku uloží do Rodinky. O rok později se k ní rodina vrátí na obrazovce Dnes v sekci V tento den.",
            },
            {
                "stem": "kazdodenni-rodinka-13-plati-to-jeste",
                "seconds": 19,
                "page": "documents",
                "title": "Platí to ještě?",
                "text": "Kubův pas propadne a s ním i dovolená. Rodinka připomene konec platnosti dokladu s předstihem, tady tři měsíce dopředu, a z připomínky jde rovnou vytvořit úkol.",
            },
            {
                "stem": "kazdodenni-rodinka-25-co-bude-k-veceri",
                "seconds": 28,
                "page": "meals",
                "title": "Co bude k večeři?",
                "text": "Každý večer stejná otázka u otevřené lednice, den za dnem. Jídelníček na týden v Rodince ukáže, co se dnes vaří a kdo to připraví.",
            },
            {
                "stem": "kazdodenni-rodinka-28-velka-bitva-o-kos",
                "seconds": 27,
                "page": "chores",
                "title": "Velká bitva o koš",
                "text": "Každé úterý honička kolem stolu. Vynést koš je v Rodince opakovaný úkol s odměnou: Kuba ho odškrtne, táta schválí a kapesné se připíše.",
            },
            {
                "stem": "kazdodenni-rodinka-17-babi-muzes-ve-stredu",
                "seconds": 18,
                "page": "circle",
                "title": "Babi, můžeš ve středu?",
                "text": "Babičce chodí vzkazy od obou rodičů a každý říká něco jiného. V Rodince dostane jeden doprovod s časem a místem a odpoví „Půjdu“.",
            },
            {
                "stem": "kazdodenni-rodinka-08-odpada-to-dneska",
                "seconds": 16,
                "page": "planner",
                "extra": True,
                "title": "Odpadá to dneska?",
                "text": "Zpráva o zrušeném judu dorazí až před tělocvičnou. A prší. V Rodince se zrušený termín přeškrtne u všech a příští středa zůstane, jak byla.",
            },
            {
                "stem": "kazdodenni-rodinka-10-kdy-muzou-vsichni",
                "seconds": 21,
                "page": "calendar",
                "extra": True,
                "title": "Kdy můžou všichni?",
                "text": "Máma hledá sobotu na návštěvu babičky a škrtá jednu za druhou. V měsíčním kalendáři hned vidí, kdo má kdy program nebo je pryč, a najde den, kdy můžou všichni.",
            },
            {
                "stem": "kazdodenni-rodinka-11-kolik-mi-jeste-chybi",
                "seconds": 19,
                "page": "chores",
                "extra": True,
                "title": "Kolik mi ještě chybí?",
                "text": "Ema šetří na brusle a táta počítá knoflíky z prasátka. V Rodince si dítě z kapesného odkládá na vlastní cíl a samo vidí, kolik mu ještě chybí.",
            },
            {
                "stem": "kazdodenni-rodinka-16-vencil-uz-nekdo-badyho",
                "seconds": 17,
                "page": "chores",
                "extra": True,
                "title": "Venčil už někdo Badyho?",
                "text": "Bady jde ven potřetí za jedno ráno. Venčení je v Rodince opakovaná péče s tím, kdo jde, a když je hotovo, vidí to celá rodina.",
            },
            {
                "stem": "kazdodenni-rodinka-12-jak-to-tenkrat-rikal",
                "seconds": 21,
                "page": "memories",
                "extra": True,
                "title": "Jak to tenkrát říkal?",
                "text": "Kubovu větu od večeře si každý pamatuje jinak. Uložená dětská hláška zůstane ve Vzpomínkách přesně tak, jak zazněla, i s datem.",
            },
            {
                "stem": "kazdodenni-rodinka-30-rok-za-20-sekund",
                "seconds": 27,
                "page": "memories",
                "extra": True,
                "title": "Rok za 20 sekund",
                "text": "Celý rok v kuchyni Novákových za pár vteřin. Z uložených vzpomínek, hlášek a milníků pak vznikne Rodinná ročenka k prohlížení i tisku, která je součástí Rodinky Pro.",
            },
            {
                "stem": "kazdodenni-rodinka-15-kdo-koupi-jednorozce",
                "seconds": 18,
                "page": "app",
                "extra": True,
                "title": "Kdo koupí jednorožce?",
                "text": "Tři stejné dárky k narozeninám. V Přáních si dospělí potichu označí, co zařídí, a obdarovaná Ema to neuvidí.",
            },
            {
                "stem": "kazdodenni-rodinka-18-plati-jeste-ta-snidane",
                "seconds": 19,
                "page": "app",
                "extra": True,
                "title": "Platí ještě ta snídaně?",
                "text": "Emina poukázka na snídani do postele prošla pračkou. Rodinné poukázky zůstanou v aplikaci a máma ji uplatní, kdy se jí to hodí.",
            },
            {
                "stem": "kazdodenni-rodinka-09-jakou-ma-ted-botu",
                "seconds": 17,
                "page": "app",
                "extra": True,
                "title": "Jakou má teď botu?",
                "text": "Kolik koček měří Kubova bota? V jeho osobním přehledu má rodina zapsanou velikost obuvi i oblečení, takže v obchodě nemusí tipovat.",
            },
        ),
    },
}
SERIES_POSTER_WIDTH = 720
SERIES_POSTER_HEIGHT = 1280


# The seven areas the app asks about right after a family is created
# ("S čím vám má Rodinka nejvíc pomáhat?", Rodinka/src/features/onboarding).
# Same order, same labels; the answer only reorders suggestions in the app, and
# the copy says so rather than implying a setup that locks anything.
# Card: (tone, glyph, title, text, chips, links).
HOME_FOCUS = {
    "cs": {
        "kicker": "S ČÍM ZAČÍT",
        "title": "S čím vám má Rodinka nejvíc pomáhat?",
        "lead": "Stejnou otázku vám Rodinka položí hned po založení rodiny. Sedm oblastí, jedna sdílená domácnost — začněte tou, která vás doma pálí nejvíc.",
        "cards": (
            ("calendar", "calendar", "Rodinný čas a kalendář", "Jeden kalendář pro celou rodinu v pohledu měsíc, týden i agenda. U každé položky je vidět, koho se týká a kdo ji zajišťuje. Narozeniny a svátky se ukážou samy.", ("Opakování", "Doprovod", "Významné dny"), (("calendar", "Rodinný kalendář"),)),
            ("tasks", "chores", "Domácnost a úkoly", "Úkoly s člověkem a termínem, jednorázové i opakované. Dítě úkol odškrtne, dospělý potvrdí a odměna nebo kapesné se připíše.", ("Kapesné", "Schvalování", "Diktování"), (("chores", "Úkoly pro rodinu"),)),
            ("family", "shopping", "Nákupy", "Jeden seznam, do kterého přidá každý, i hlasem. V obchodě funguje bez signálu a suroviny z jídelníčku do něj pošlete jedním krokem.", ("Offline", "Kategorie", "Jídelníček"), (("shopping", "Nákupní seznam"), ("meals", "Plán jídel"))),
            ("activities", "school", "Škola a kroužky", "Kroužek zapíšete jednou i s místem a platbou. Když tento týden veze někdo jiný, změníte jen ten jeden termín. Na dva závazky jednoho člověka ve stejnou chvíli Rodinka upozorní.", ("Platby", "Rodinná místa", "Kolize v programu"), (("planner", "Rodinný plánovač"),)),
            ("travel", "trips", "Výlety a dovolené", "Tipy, kam se chcete podívat, ukládáte průběžně — stačí vložit odkaz. Z nich složíte plán cesty, rodina hlasuje a vybraný tip se propíše do kalendáře.", ("Hlasování", "Mapa tipů", "Plán cesty"), (("trips", "Rodinné výlety"),)),
            ("memories", "memories", "Rodinné vzpomínky", "Jedna rodinná kronika: dětské milníky, poklady a společné zážitky na časové ose. Z milníku připravíte kartičku k tisku.", ("Milníky", "Poklady", "Kartičky k tisku"), (("memories", "Rodinné vzpomínky"),)),
            ("documents", "documents", "Doklady a důležité věci", "Pasy, občanky, řidičáky i pojištění s datem platnosti. Připomínka přijde s předstihem a doklady vidí jen dospělí.", ("180 · 90 · 30 · 7 dní", "Jen pro dospělé", "Tiché hodiny"), (("documents", "Hlídání platnosti dokladů"),)),
        ),
        "cta": ("Vyberte klidně víc.", "Odpověď v aplikaci nic nezamyká ani neskrývá. Rodinka podle ní jen seřadí první návrhy na obrazovce Dnes."),
    },
    "sk": {
        "kicker": "S ČÍM ZAČAŤ",
        "title": "S čím vám má Rodinka najviac pomáhať?",
        "lead": "Rovnakú otázku vám Rodinka položí hneď po založení rodiny. Sedem oblastí, jedna zdieľaná domácnosť — začnite tou, ktorá vás doma páli najviac.",
        "cards": (
            ("calendar", "calendar", "Rodinný čas a kalendár", "Jeden kalendár pre celú rodinu v zobrazení mesiac, týždeň aj agenda. Pri každej položke vidno, koho sa týka a kto ju zabezpečí. Narodeniny a výročia sa ukážu samy.", ("Opakovanie", "Sprievod", "Významné dni"), (("calendar", "Rodinný kalendár"),)),
            ("tasks", "chores", "Domácnosť a úlohy", "Úlohy s človekom a termínom, jednorazové aj opakované. Dieťa úlohu odškrtne, dospelý potvrdí a odmena alebo vreckové sa pripíše.", ("Vreckové", "Schvaľovanie", "Diktovanie"), (("chores", "Úlohy pre rodinu"),)),
            ("family", "shopping", "Nákupy", "Jeden zoznam, do ktorého pridá každý, aj hlasom. V obchode funguje bez signálu a suroviny z jedálnička doň pošlete jedným krokom.", ("Offline", "Kategórie", "Jedálniček"), (("shopping", "Nákupný zoznam"), ("meals", "Plán jedál"))),
            ("activities", "school", "Škola a krúžky", "Krúžok zapíšete raz aj s miestom a platbou. Keď tento týždeň vezie niekto iný, zmeníte iba ten jeden termín. Na dva záväzky jedného človeka v rovnakom čase vás Rodinka upozorní.", ("Platby", "Rodinné miesta", "Kolízie v programe"), (("planner", "Rodinný plánovač"),)),
            ("travel", "trips", "Výlety a dovolenky", "Tipy, kam sa chcete pozrieť, ukladáte priebežne — stačí vložiť odkaz. Z nich zostavíte plán cesty, rodina hlasuje a vybraný tip sa prenesie do kalendára.", ("Hlasovanie", "Mapa tipov", "Plán cesty"), (("trips", "Rodinné výlety"),)),
            ("memories", "memories", "Rodinné spomienky", "Jedna rodinná kronika: detské míľniky, poklady a spoločné zážitky na časovej osi. Z míľnika pripravíte kartičku na tlač.", ("Míľniky", "Poklady", "Kartičky na tlač"), (("memories", "Rodinné spomienky"),)),
            ("documents", "documents", "Doklady a dôležité veci", "Pasy, občianske preukazy, vodičáky aj poistenie s dátumom platnosti. Pripomienka príde s predstihom a doklady vidia len dospelí.", ("180 · 90 · 30 · 7 dní", "Len pre dospelých", "Tiché hodiny"), (("documents", "Stráženie platnosti dokladov"),)),
        ),
        "cta": ("Vyberte pokojne viac.", "Odpoveď v aplikácii nič nezamyká ani neskrýva. Rodinka podľa nej iba zoradí prvé návrhy na obrazovke Dnes."),
    },
    "en": {
        "kicker": "WHERE TO START",
        "title": "What should Rodinka help you with most?",
        "lead": "Rodinka asks this right after you create your family. Seven areas, one shared household — start with the one that causes the most back-and-forth at home.",
        "cards": (
            ("calendar", "calendar", "Family time and calendar", "One calendar for the whole family in month, week and agenda views. Every entry shows who it is about and who is handling it. Birthdays and holidays appear on their own.", ("Recurring", "Companions", "Special days"), (("calendar", "Family calendar"),)),
            ("tasks", "chores", "Home and chores", "Chores with a person and a due date, one-off or repeating. A child ticks one off, an adult confirms it and the reward or pocket money is credited.", ("Pocket money", "Approval", "Dictation"), (("chores", "Family chores"),)),
            ("family", "shopping", "Shopping", "One list everyone can add to, by voice too. It works in the shop without a signal, and ingredients from the meal plan go onto it in one step.", ("Offline", "Categories", "Meal plan"), (("shopping", "Shopping list"), ("meals", "Meal planning"))),
            ("activities", "school", "School and clubs", "Add an activity once, with its place and payment. When someone else drives this week, change just that one session. Rodinka warns you when one person has two commitments at once.", ("Payments", "Family places", "Clash warnings"), (("planner", "Family planner"),)),
            ("travel", "trips", "Trips and holidays", "Save ideas for places you want to go as they come up — pasting a link is enough. Turn them into a trip plan, let the family vote, and the chosen idea lands in the calendar.", ("Voting", "Idea map", "Trip plans"), (("trips", "Family trips"),)),
            ("memories", "memories", "Family memories", "One family chronicle: children’s milestones, treasures and shared experiences on a timeline. A milestone can become a card you print at home.", ("Milestones", "Treasures", "Printable cards"), (("memories", "Family memories"),)),
            ("documents", "documents", "Documents and important things", "Passports, ID cards, driving licences and insurance with their expiry dates. Reminders arrive well ahead, and only adults can see documents.", ("180 · 90 · 30 · 7 days", "Adults only", "Quiet hours"), (("documents", "Document expiry reminders"),)),
        ),
        "cta": ("Pick as many as you like.", "Your answer in the app never locks or hides anything. Rodinka simply uses it to order the first suggestions on the Today screen."),
    },
}


# The first run as the app ships it (Rodinka/docs/modules/ONBOARDING.md §0):
# who belongs to the family, what it should help with, then the family's own
# portrait. The first entry, invitations and the rest wait for the checklist.
HOME_START = {
    "cs": {
        "kicker": "ZAČÁTEK ZABERE PÁR MINUT",
        "title": "Dvě otázky a Rodinka ví, kdo jste",
        "lead": "Úvodní průvodce se ptá jen na to, co aplikace sama vědět nemůže. První záznam, pozvánky i všechno ostatní počká na chvíli, kdy to budete potřebovat.",
        "steps": (
            ("Kdo do Rodinky patří?", "Přidejte děti, mazlíčka i miminko, které teprve čekáte. Druhého dospělého pozvete odkazem — jméno si vyplní sám."),
            ("S čím vám má Rodinka nejvíc pomáhat?", "Vyberte oblasti, které doma řešíte nejčastěji. Nic se tím nezamyká, jen se podle toho seřadí první návrhy."),
            ("Tohle je vaše Rodinka", "Z členů rodiny se složí její vlastní znak. Na obrazovce Dnes pak čeká krátký seznam nejvýš tří dalších kroků."),
        ),
        "kit": ("Připravené sady místo prázdné obrazovky", "Škola, domácnost, auto nebo doklady: sada ukáže, co by v Rodince vzniklo, a nechá vás to upravit. Nic se nezapíše, dokud to nepotvrdíte."),
        "family": "Novákovi",
        "pet": "Bady",
        "caption": "Znak rodiny se skládá z jejích členů. Každý má svou barvu, dospělí stojí o kousek výš a mazlíček je menší lístek na konci řady.",
    },
    "sk": {
        "kicker": "ZAČIATOK ZABERIE PÁR MINÚT",
        "title": "Dve otázky a Rodinka vie, kto ste",
        "lead": "Úvodný sprievodca sa pýta len na to, čo aplikácia sama vedieť nemôže. Prvý záznam, pozvánky aj všetko ostatné počká na chvíľu, keď to budete potrebovať.",
        "steps": (
            ("Kto do Rodinky patrí?", "Pridajte deti, zvieratko aj bábätko, ktoré ešte čakáte. Druhého dospelého pozvete odkazom — meno si vyplní sám."),
            ("S čím vám má Rodinka najviac pomáhať?", "Vyberte oblasti, ktoré doma riešite najčastejšie. Nič sa tým nezamyká, iba sa podľa toho zoradia prvé návrhy."),
            ("Toto je vaša Rodinka", "Z členov rodiny sa zloží jej vlastný znak. Na obrazovke Dnes potom čaká krátky zoznam najviac troch ďalších krokov."),
        ),
        "kit": ("Pripravené sady namiesto prázdnej obrazovky", "Škola, domácnosť, auto alebo doklady: sada ukáže, čo by v Rodinke vzniklo, a nechá vás to upraviť. Nič sa nezapíše, kým to nepotvrdíte."),
        "family": "Novákovci",
        "pet": "Bady",
        "caption": "Znak rodiny sa skladá z jej členov. Každý má svoju farbu, dospelí stoja o kúsok vyššie a zvieratko je menší lupeň na konci radu.",
    },
    "en": {
        "kicker": "GETTING STARTED TAKES MINUTES",
        "title": "Two questions and Rodinka knows who you are",
        "lead": "The welcome flow only asks what the app cannot work out by itself. The first entry, invitations and everything else wait until you actually need them.",
        "steps": (
            ("Who is in your Rodinka?", "Add your children, a pet, even a baby still on the way. Invite the second adult with a link — they fill in their own name."),
            ("What should Rodinka help you with most?", "Pick the areas your household deals with most. Nothing is locked by it; it only decides which suggestions come first."),
            ("This is your Rodinka", "Your family’s own mark is drawn from its members. On the Today screen a short checklist of no more than three next steps is waiting."),
        ),
        "kit": ("Ready-made kits instead of an empty screen", "School, home, car or documents: a kit shows what it would add to Rodinka and lets you change it first. Nothing is saved until you confirm."),
        "family": "Nováks",
        "pet": "Bady",
        "caption": "The family mark is made of its members. Everyone has their own colour, adults stand a little taller, and a pet is a smaller petal at the end of the row.",
    },
}


# The layer beyond the core utilities. Claims are limited to what the app does
# today: Rodinka Today has no streak, score or leaderboard by design. Moment
# of the Day belongs to the separate optional Rodinka Pro block below.
# Card: (tone, glyph, title, text, page).
HOME_FAMILY_LAYER = {
    "cs": {
        "kicker": "RODINA NENÍ JEN PROVOZ DOMÁCNOSTI",
        "title": "Kromě toho, co je potřeba zařídit",
        "lead": "Kalendář, úkoly a nákupy řeší provoz. Rodinka k nim přidává věci, kvůli kterým ji otevřete rádi — a pár těch, na které se jinak zapomíná.",
        "cards": (
            ("memories", "sparkle", "Každý den malý důvod být spolu", "Dnešní Rodinka nabídne jednu otázku pro celou rodinu, krátké hlasování, hádanku nebo vzpomínku z minulých let. Není to povinnost: žádné série, body ani žebříčky.", "memories"),
            ("tasks", "child", "Děti mají vlastní Rodinku", "Přihlášení bez e-mailu, vlastní úkoly, nákupní seznam a kalendář. Za splněné úkoly odměna nebo kapesné a pět rodinných her, které fungují i offline. Z kapesného si můžou šetřit na vlastní cíl a samy vidí, kolik jim ještě chybí. Až bude dítě chtít vlastní účet, předáte mu profil i s historií.", "chores"),
            ("family", "gift", "Přání, která se nekoupí dvakrát", "Každý v rodině si vede seznam věcí a zážitků, které by ho potěšily. Dospělí si u přání potichu označí „Tohle zařídím“ a obdarovaný se o tom nedozví.", "app"),
            ("calendar", "chat", "Domluva u toho, čeho se týká", "Rodinný chat i přímé zprávy. Do konverzace pošlete konkrétní úkol, nákup nebo událost a ze zprávy rovnou vytvoříte úkol.", "app"),
            ("health", "health", "Zdraví a mazlíčci", "Prohlídky, očkování a další dávky celé rodiny s včasnou připomínkou. Mazlíček má vlastní profil, péči i veterinární historii. Slouží k plánování, ne ke zdravotní dokumentaci.", "app"),
            ("family", "confirm", "Malé sliby, které se neztratí", "Rodinné poukázky jsou drobné dárky z laskavosti: snídaně do postele, výběr večerní pohádky nebo společná vyjížďka na kole. Dát je může i dítě. Obdarovaný poukázku uplatní, až se mu to hodí, a nic se přitom neplatí.", "app"),
            ("tasks", "sprout", "Velikost máte po ruce", "U každého dítěte si zapíšete velikost oblečení a bot, třeba 122–128 nebo EU 31, a k tomu poznámku. V obchodě se podíváte do telefonu místo tipování a starší velikosti zůstanou v historii.", "app"),
        ),
    },
    "sk": {
        "kicker": "RODINA NIE JE LEN PREVÁDZKA DOMÁCNOSTI",
        "title": "Okrem toho, čo treba zariadiť",
        "lead": "Kalendár, úlohy a nákupy riešia prevádzku. Rodinka k nim pridáva veci, kvôli ktorým ju otvoríte radi — a zopár tých, na ktoré sa inak zabúda.",
        "cards": (
            ("memories", "sparkle", "Každý deň malý dôvod byť spolu", "Dnešná Rodinka ponúkne jednu otázku pre celú rodinu, krátke hlasovanie, hádanku alebo spomienku z minulých rokov. Nie je to povinnosť: žiadne série, body ani rebríčky.", "memories"),
            ("tasks", "child", "Deti majú vlastnú Rodinku", "Prihlásenie bez e-mailu, vlastné úlohy, nákupný zoznam a kalendár. Za splnené úlohy odmena alebo vreckové a päť rodinných hier, ktoré fungujú aj offline. Z vreckového si môžu šetriť na vlastný cieľ a samy vidia, koľko im ešte chýba. Keď bude dieťa chcieť vlastný účet, odovzdáte mu profil aj s históriou.", "chores"),
            ("family", "gift", "Priania, ktoré sa nekúpia dvakrát", "Každý v rodine si vedie zoznam vecí a zážitkov, ktoré by ho potešili. Dospelí si pri priani potichu označia „Toto zariadim“ a obdarovaný sa o tom nedozvie.", "app"),
            ("calendar", "chat", "Dohoda pri tom, čoho sa týka", "Rodinný chat aj priame správy. Do konverzácie pošlete konkrétnu úlohu, nákup alebo udalosť a zo správy rovno vytvoríte úlohu.", "app"),
            ("health", "health", "Zdravie a zvieratká", "Prehliadky, očkovania a ďalšie dávky celej rodiny s včasnou pripomienkou. Zvieratko má vlastný profil, starostlivosť aj veterinárnu históriu. Slúži na plánovanie, nie na zdravotnú dokumentáciu.", "app"),
            ("family", "confirm", "Malé sľuby, ktoré sa nestratia", "Rodinné poukážky sú drobné dary z láskavosti: raňajky do postele, výber večernej rozprávky alebo spoločná jazda na bicykli. Darovať ich môže aj dieťa. Obdarovaný poukážku uplatní, keď sa mu to hodí, a nič sa pritom neplatí.", "app"),
            ("tasks", "sprout", "Veľkosť máte poruke", "Pri každom dieťati si zapíšete veľkosť oblečenia a topánok, napríklad 122–128 alebo EU 31, a k tomu poznámku. V obchode sa pozriete do telefónu namiesto tipovania a staršie veľkosti zostanú v histórii.", "app"),
        ),
    },
    "en": {
        "kicker": "A FAMILY IS MORE THAN LOGISTICS",
        "title": "Beyond the things that simply need doing",
        "lead": "A calendar, chores and shopping keep a household running. Rodinka adds the things you open it for gladly — and a few that are otherwise easy to forget.",
        "cards": (
            ("memories", "sparkle", "A small reason to be together each day", "Rodinka Today offers one question for the whole family, a short vote, a riddle or a memory from earlier years. It is not a task: no streaks, points or leaderboards.", "memories"),
            ("tasks", "child", "Children get their own Rodinka", "A sign-in without an email address, their own chores, the shopping list and the calendar. A reward or pocket money for finished chores, and five family games that work offline too. They can set part of their pocket money aside for a goal and see for themselves how much is still missing. When a child wants an account of their own, hand over their profile with its history.", "chores"),
            ("family", "gift", "Wishes that never get bought twice", "Everyone in the family keeps a list of things and experiences they would love. Adults can quietly mark a wish “I’ll get this”, and the person who made it never finds out.", "app"),
            ("calendar", "chat", "Talk next to what it is about", "A family chat and direct messages. Share a specific chore, shopping item or event into the conversation, and turn a message into a chore in one step.", "app"),
            ("health", "health", "Health and pets", "Check-ups, vaccinations and next doses for the whole family, with a timely reminder. A pet gets its own profile, care routines and vet history. It is for planning, not medical records.", "app"),
            ("family", "confirm", "Small promises that don’t get lost", "Family vouchers are small gifts of kindness: breakfast in bed, choosing tonight’s bedtime story or a bike ride together. Children can give them too. Whoever receives one redeems it when it suits them, and no money changes hands.", "app"),
            ("tasks", "sprout", "Sizes at hand", "For each child, note their clothing and shoe sizes, such as 122–128 or EU 31, plus a note. In the shop you check your phone instead of guessing, and earlier sizes stay in the history.", "app"),
        ),
    },
}


# The trip plan drawn next to the trips story and on the trips page. Wording
# follows Rodinka/src/strings/tripPlans.ts; the places are illustrative.
TRIP_MOCK = {
    "cs": {
        "kicker": "Plán cesty",
        "title": "Podzimní víkend",
        "pills": ("17.–18. 10.", "Vysočina", "Připnuto na Dnes"),
        "note": "Vezmeme i Badyho?",
        "tips": (("Hrad Pernštejn", "Nedvědice", (3, 1, 0)), ("Rozhledna Harusův kopec", "Nové Město na Moravě", (2, 1, 1)), ("Zoo Jihlava", "Jihlava", (1, 2, 1))),
        "selected": "Vybráno",
        "caption": "Plán cesty: termín, oblast, tipy a hlasování celé rodiny. Vybraný tip se propíše do rodinného kalendáře.",
    },
    "sk": {
        "kicker": "Plán cesty",
        "title": "Jesenný víkend",
        "pills": ("17.–18. 10.", "Liptov", "Pripnuté na Dnes"),
        "note": "Vezmeme aj Badyho?",
        "tips": (("Hrad Likava", "Ružomberok", (3, 1, 0)), ("Demänovská jaskyňa slobody", "Demänovská Dolina", (2, 1, 1)), ("Tatralandia", "Liptovský Mikuláš", (1, 2, 1))),
        "selected": "Vybrané",
        "caption": "Plán cesty: termín, oblasť, tipy a hlasovanie celej rodiny. Vybraný tip sa prenesie do rodinného kalendára.",
    },
    "en": {
        "kicker": "Trip plan",
        "title": "Autumn weekend",
        "pills": ("17–18 Oct", "Vysočina", "Pinned to Today"),
        "note": "Shall we bring Bady?",
        "tips": (("Pernštejn Castle", "Nedvědice", (3, 1, 0)), ("Harusův kopec lookout", "Nové Město na Moravě", (2, 1, 1)), ("Jihlava Zoo", "Jihlava", (1, 2, 1))),
        "selected": "Chosen",
        "caption": "A trip plan: dates, area, ideas and the whole family’s votes. The chosen idea becomes an event in the family calendar.",
    },
}


# The wider family (generations G1-G4a in the app): what a grandparent, a
# helper, a second family or a grown-up child can do today. Claims follow
# Rodinka/docs/modules/COMPANION_ASSIGNMENT.md §0.1, HELPERS.md,
# generations/G3_AUDIT.md and PROFILE_TAKEOVER.md. The handover keeps the
# profile a child profile; adult rights are future work and are not promised.
# Card: (tone, glyph, title, text).
HOME_CIRCLE = {
    "cs": {
        "kicker": "RODINA NAPŘÍČ GENERACEMI",
        "title": "Rodinka, která roste s vámi",
        "lead": "Od prvních dětských kroužků až po chvíle, kdy si členové rodiny založí vlastní domácnosti. Rodinka pomáhá zůstat v kontaktu a spolupracovat, aniž byste museli sdílet celý svůj rodinný život.",
        "cards": (
            ("activities", "people", "Babička pomáhá s vnoučaty", "Babička má vlastní Rodinku. Pozvete ji jako pomocnici a vyberete ji jako doprovod na úterní plavání. Termín uvidí ve svém kalendáři, odpoví „Půjdu“, nebo „Nemůžu“, a vy to hned víte. Z vaší rodiny nic dalšího neuvidí."),
            ("family", "homes", "Dospělé dítě má vlastní domácnost", "Dospělé dítě si založí vlastní domácnost a zůstává i v Rodince rodičů. Stačí jeden účet: mezi rodinami přepíná v záhlaví. Každá rodina má vlastní údaje i oprávnění."),
            ("memories", "sprout", "Děti postupně získávají samostatnost", "Nejdřív dětské přihlášení bez e-mailu, později vlastní účet. Profil s celou historií dítěti předáte, až bude chtít, a heslo, které jste znali, přestane platit. Profil zůstává dětský, rodičovská oprávnění tím nezíská."),
            ("calendar", "confirm", "A kdo účet nemá?", "Ve čtvrtek veze Emu na trénink děda. Rodiče mu pošlou odkaz s časem, místem a pokyny a děda potvrdí doprovod bez registrace."),
        ),
        "link": "Jak Rodinka propojuje generace",
    },
    "sk": {
        "kicker": "RODINA NAPRIEČ GENERÁCIAMI",
        "title": "Rodinka, ktorá rastie s vami",
        "lead": "Od prvých detských krúžkov až po chvíle, keď si členovia rodiny založia vlastné domácnosti. Rodinka pomáha zostať v kontakte a spolupracovať bez toho, aby ste museli zdieľať celý svoj rodinný život.",
        "cards": (
            ("activities", "people", "Stará mama pomáha s vnúčatami", "Stará mama má vlastnú Rodinku. Pozvete ju ako pomocníčku a vyberiete ju ako sprievod na utorňajšie plávanie. Termín uvidí vo svojom kalendári, odpovie „Pôjdem“ alebo „Nemôžem“ a vy to hneď viete. Z vašej rodiny nič ďalšie neuvidí."),
            ("family", "homes", "Dospelé dieťa má vlastnú domácnosť", "Dospelé dieťa si založí vlastnú domácnosť a zostáva aj v Rodinke rodičov. Stačí jeden účet: medzi rodinami prepína v hlavičke. Každá rodina má vlastné údaje aj oprávnenia."),
            ("memories", "sprout", "Deti postupne získavajú samostatnosť", "Najprv detské prihlásenie bez e-mailu, neskôr vlastný účet. Profil s celou históriou dieťaťu odovzdáte, keď bude chcieť, a heslo, ktoré ste poznali, prestane platiť. Profil zostáva detský, rodičovské oprávnenia tým nezíska."),
            ("calendar", "confirm", "A kto účet nemá?", "Vo štvrtok odvezie Emu na tréning dedko. Rodičia mu pošlú odkaz s časom, miestom a pokynmi a dedko potvrdí sprievod bez registrácie."),
        ),
        "link": "Ako Rodinka spája generácie",
    },
    "en": {
        "kicker": "ACROSS GENERATIONS",
        "title": "A Rodinka that grows with you",
        "lead": "From the first after-school clubs to the day family members set up homes of their own. Rodinka helps you stay in touch and work together without sharing your whole family life.",
        "cards": (
            ("activities", "people", "Grandma helps with the grandchildren", "Grandma has her own Rodinka. Invite her as a helper and pick her as the companion for Tuesday swimming. She sees the session in her own calendar, answers “I’ll go” or “I can’t”, and you know straight away. She sees nothing else of your family."),
            ("family", "homes", "A grown-up child has a home of their own", "A grown-up child can set up a home of their own and stay in their parents’ Rodinka. They switch families in the header with one account. Each family keeps its own information and permissions."),
            ("memories", "sprout", "Children gain independence step by step", "First a child sign-in without an email address, later an account of their own. Hand over the profile with its whole history when they are ready, and the password you knew stops working. The profile stays a child profile and gains no parental permissions."),
            ("calendar", "confirm", "And someone without an account?", "On Thursday, Grandpa is taking Ema to practice. Her parents send him a link with the time, place and instructions. He confirms without an account."),
        ),
        "link": "How Rodinka connects the generations",
    },
}


# Grandma's own Today screen in her own Rodinka, with an escort for another
# family (cross-family companion). Labels follow Rodinka/src/features/helpers/
# escortCopy.ts and helpersCopy.ts; names and places are illustrative.
ESCORT_MOCK = {
    "cs": {
        "screen": "Dnes",
        "family": "Rodina Dvořákových",
        "own": ("10:00", "Zubař", "Jana"),
        "section": "Doprovody pro jiné rodiny",
        "escort": ("15:00", "Plavání", "Rodina Novákových · Bazén Lužánky, Brno"),
        "state": "Čeká na vaši odpověď",
        "yes": "Půjdu",
        "no": "Nemůžu",
        "next": ("15:00", "Plavání · út 13. 10.", "Rodina Novákových", "Potvrzeno"),
        "privacy": "Doprovody z jiných rodin vidíte jen vy – ostatní členové vaší rodiny ne.",
        "caption": "Babička Jana má vlastní Rodinku. Plavání vnučky se jí ukáže na obrazovce Dnes i v kalendáři a odpoví přímo tam. Děda ani nikdo další z její rodiny ho nevidí.",
    },
    "sk": {
        "screen": "Dnes",
        "family": "Rodina Kováčových",
        "own": ("10:00", "Zubár", "Jana"),
        "section": "Sprievody pre iné rodiny",
        "escort": ("15:00", "Plávanie", "Rodina Horváthových · Plaváreň Pasienky, Bratislava"),
        "state": "Čaká na vašu odpoveď",
        "yes": "Pôjdem",
        "no": "Nemôžem",
        "next": ("15:00", "Plávanie · ut 13. 10.", "Rodina Horváthových", "Potvrdené"),
        "privacy": "Sprievody z iných rodín vidíte len vy – ostatní členovia vašej rodiny nie.",
        "caption": "Stará mama Jana má vlastnú Rodinku. Plávanie vnučky sa jej ukáže na obrazovke Dnes aj v kalendári a odpovie priamo tam. Starý otec ani nikto ďalší z jej rodiny ho nevidí.",
    },
    "en": {
        "screen": "Today",
        "family": "Dvořák family",
        "own": ("10:00", "Dentist", "Jana"),
        "section": "Helping other families",
        "escort": ("15:00", "Swimming", "Novák family · Lužánky pool, Brno"),
        "state": "Waiting for your answer",
        "yes": "I’ll go",
        "no": "I can’t",
        "next": ("15:00", "Swimming · Tue 13 Oct", "Novák family", "Confirmed"),
        "privacy": "Only you see sessions from other families – the other members of your family do not.",
        "caption": "Grandma Jana has her own Rodinka. Her granddaughter’s swimming shows up on her Today screen and in her calendar, and she answers right there. Grandad and the rest of her family do not see it.",
    },
}


# The public page a companion opens from the link (Rodinka/src/features/
# companions/public, copy from companionInvitationCopy.ts) and, below it, the
# same session as the parents see it once she has answered. Names and places
# are illustrative; the labels are the app's own.
INVITE_MOCK = {
    "cs": {
        "kicker": "Pozvánka k doprovodu",
        "greeting": "Dobrý den, Jana",
        "invited_by": "Klára vás prosí o doprovod.",
        "title": "Plavání",
        "rows": (("Kdy", "Úterý 6. října · 15:00"), ("Kde", "Bazén Lužánky, Brno"), ("Koho doprovázíte", "Ema"), ("Pokyny", "Plavky a ručník jsou v modrém batohu.")),
        "confirm": "Potvrzuji, půjdu",
        "decline": "Nemůžu",
        "privacy": "Stránku vidí jen ten, kdo má odkaz. Účet v Rodince nepotřebujete.",
        "echo_label": "U Kláry v kalendáři",
        "echo": ("15:00", "Plavání", "Ema · doprovází Jana", "potvrzeno"),
        "caption": "Babička otevře odkaz v telefonu a odpoví jedním klepnutím. Rodiče hned u termínu vidí, že je doprovod potvrzený.",
    },
    "sk": {
        "kicker": "Pozvánka na sprievod",
        "greeting": "Dobrý deň, Jana",
        "invited_by": "Klára vás prosí o sprievod.",
        "title": "Plávanie",
        "rows": (("Kedy", "Utorok 6. októbra · 15:00"), ("Kde", "Plaváreň Pasienky, Bratislava"), ("Koho sprevádzate", "Ema"), ("Pokyny", "Plavky a uterák sú v modrom batohu.")),
        "confirm": "Potvrdzujem, pôjdem",
        "decline": "Nemôžem",
        "privacy": "Stránku vidí len ten, kto má odkaz. Účet v Rodinke nepotrebujete.",
        "echo_label": "U Kláry v kalendári",
        "echo": ("15:00", "Plávanie", "Ema · sprevádza Jana", "potvrdené"),
        "caption": "Stará mama otvorí odkaz v telefóne a odpovie jedným ťuknutím. Rodičia hneď pri termíne vidia, že je sprievod potvrdený.",
    },
    "en": {
        "kicker": "Companion invitation",
        "greeting": "Hello Jana",
        "invited_by": "Klára is asking you to accompany.",
        "title": "Swimming",
        "rows": (("When", "Tuesday, 6 October · 15:00"), ("Where", "Lužánky pool, Brno"), ("Who you accompany", "Ema"), ("Instructions", "Swimsuit and towel are in the blue backpack.")),
        "confirm": "Yes, I’ll go",
        "decline": "I can’t",
        "privacy": "Only someone with the link can see this page. You don’t need a Rodinka account.",
        "echo_label": "In Klára’s calendar",
        "echo": ("15:00", "Swimming", "Ema · accompanied by Jana", "confirmed"),
        "caption": "Grandma opens the link on her phone and answers with one tap. The parents see straight away that the session is confirmed.",
    },
}


HOME_TRUST = {
    "cs": {
        "kicker": "SOUKROMÍ A SPOLEHLIVOST",
        "title": "Rodinné věci patří rodině",
        "lead": "Rodinka je postavená pro skutečný provoz: s dětmi, se slabým signálem i s údaji, které nepatří nikomu dalšímu.",
        "items": (
            ("lock", "Každá rodina má uzavřený prostor", "Data jednotlivých rodin jsou oddělená už v databázi. I když patříte do více rodin, jejich informace se nemíchají, a pomocník vidí jen své termíny. Doprovody se ve vlastní Rodince zobrazují jen tomu, koho se týkají."),
            ("shield", "Děti vidí jen to, co mají", "Dětský účet nevidí doklady ani správu rodiny — a to nejen v rozhraní, ale ani v databázi."),
            ("image", "Fotky v soukromém úložišti", "Fotografie a skeny se členům rodiny zobrazují jen přes dočasné zabezpečené odkazy."),
            ("offline", "Funguje i bez signálu", "Dnes, kalendář, úkoly a nákup jdou měnit i offline a změny se po připojení dorovnají. Jídelníček, vzpomínky a tipy na výlety si přečtete i bez připojení."),
            ("bell", "Připomínky, které respektují noc", "Každý si nastaví tiché hodiny, kategorie připomínek i denní nebo týdenní souhrn."),
            ("languages", "Pět jazyků", "Rozhraní je česky, slovensky, anglicky, německy a polsky, ve světlém i tmavém vzhledu, na mobilu, tabletu i počítači."),
        ),
    },
    "sk": {
        "kicker": "SÚKROMIE A SPOĽAHLIVOSŤ",
        "title": "Rodinné veci patria rodine",
        "lead": "Rodinka je postavená na skutočnú prevádzku: s deťmi, so slabým signálom aj s údajmi, ktoré nepatria nikomu ďalšiemu.",
        "items": (
            ("lock", "Každá rodina má uzavretý priestor", "Dáta jednotlivých rodín sú oddelené už v databáze. Aj keď patríte do viacerých rodín, ich informácie sa nemiešajú a pomocník vidí len svoje termíny. Sprievody sa vo vlastnej Rodinke zobrazujú iba tomu, koho sa týkajú."),
            ("shield", "Deti vidia len to, čo majú", "Detský účet nevidí doklady ani správu rodiny — a to nielen v rozhraní, ale ani v databáze."),
            ("image", "Fotky v súkromnom úložisku", "Fotografie a skeny sa členom rodiny zobrazujú len cez dočasné zabezpečené odkazy."),
            ("offline", "Funguje aj bez signálu", "Dnes, kalendár, úlohy a nákup sa dajú meniť aj offline a zmeny sa po pripojení dorovnajú. Jedálniček, spomienky a tipy na výlety si prečítate aj bez pripojenia."),
            ("bell", "Pripomienky, ktoré rešpektujú noc", "Každý si nastaví tiché hodiny, kategórie pripomienok aj denný alebo týždenný súhrn."),
            ("languages", "Päť jazykov", "Rozhranie je po česky, slovensky, anglicky, nemecky a poľsky, vo svetlom aj tmavom vzhľade, v mobile, tablete aj počítači."),
        ),
    },
    "en": {
        "kicker": "PRIVACY AND RELIABILITY",
        "title": "Family matters stay in the family",
        "lead": "Rodinka is built for real households: with children, patchy signal and details that belong to nobody else.",
        "items": (
            ("lock", "Every family has its own closed space", "Each family’s data is separated in the database itself. If you belong to several families, their information never mixes, and a helper sees only their own sessions. Sessions in a helper’s own Rodinka are visible to that helper alone."),
            ("shield", "Children see only what is theirs", "A child account cannot see documents or family administration — not in the interface, and not in the database either."),
            ("image", "Photos in private storage", "Photos and scans are shown to family members only through temporary secured links."),
            ("offline", "Works without a signal", "Today, the calendar, chores and shopping can be changed offline and catch up once you reconnect. The meal plan, memories and trip ideas stay readable without a connection."),
            ("bell", "Reminders that respect the night", "Everyone sets their own quiet hours, reminder categories and a daily or weekly digest."),
            ("languages", "Five languages", "The interface comes in Czech, Slovak, English, German and Polish, in light and dark themes, on phones, tablets and computers."),
        ),
    },
}


HOME_PRO = {'cs': {'title': 'Ještě o kousek víc pro vaši Rodinku',
        'text': 'Rodinka funguje skvěle i zdarma. Rodinka Pro k ní přidává pomocníky, kteří ušetří plánování: Rodinný týden, '
                'opakovatelné přípravy na cesty a akce, návrh nákupu a jídelníčku z vašich vlastních rodinných dat a Rodinnou '
                'ročenku. K tomu víc místa na fotografie, Moment dne a vlastní vzhled.',
        'benefits': ('Rodinný týden: co je potřeba dořešit, na jednom místě',
                     'Rodinné scénáře a přípravy na cesty, výlety i oslavy',
                     'Návrh nákupu a jídelníčku podle toho, co doma opravdu kupujete a vaříte',
                     'Rodinná ročenka jako PDF k tisku',
                     '5 GiB pro rodinné fotografie a Moment dne',
                     'Vlastní barvy členů a vzhled Rodinky'),
        'summary': 'Pro platí pro konkrétní rodinu. Nové nákupy připravujeme; případnou cenu uvidíte až v dostupné nabídce v '
                   'aplikaci.',
        'cta': 'Srovnání Free a Pro'},
 'sk': {'title': 'Ešte o kúsok viac pre vašu Rodinku',
        'text': 'Rodinka funguje skvele aj zadarmo. Rodinka Pro k nej pridáva pomocníkov, ktorí ušetria plánovanie: Rodinný '
                'týždeň, opakovateľné prípravy na cesty a akcie, návrh nákupu a jedálnička z vašich vlastných rodinných údajov a '
                'Rodinnú ročenku. K tomu viac miesta na fotografie, Moment dňa a vlastný vzhľad.',
        'benefits': ('Rodinný týždeň: čo treba doriešiť, na jednom mieste',
                     'Rodinné scenáre a prípravy na cesty, výlety aj oslavy',
                     'Návrh nákupu a jedálnička podľa toho, čo doma naozaj kupujete a varíte',
                     'Rodinná ročenka ako PDF na tlač',
                     '5 GiB na rodinné fotografie a Moment dňa',
                     'Vlastné farby členov a vzhľad Rodinky'),
        'summary': 'Pro platí pre konkrétnu rodinu. Nové nákupy pripravujeme; prípadnú cenu uvidíte až v dostupnej ponuke v '
                   'aplikácii.',
        'cta': 'Porovnanie Free a Pro'},
 'en': {'title': 'A little more for your family',
        'text': 'Rodinka works great for free. Rodinka Pro adds helpers that take the work out of planning: the Family week, '
                'reusable preparations for trips and events, suggested shopping and meal plans built from your own family data, '
                'and the Family yearbook. Plus more space for photos, Moment of the Day and your own look.',
        'benefits': ('Family week: everything that still needs sorting, in one place',
                     'Family scenarios and preparations for trips, outings and celebrations',
                     'Suggested items and meal plans based on what you actually buy and cook',
                     'Family yearbook as a print-ready PDF',
                     '5 GiB for family photos and Moment of the Day',
                     'Custom member colours and app accent'),
        'summary': 'Pro covers a specific family. New purchases are being prepared; any price will appear with an available '
                   'in-app offer.',
        'cta': 'Compare Free and Pro'}}



# The product tour (Rodinka/promo/rodinka-spot, `?film=tour`): a minute of the
# Nováks' week in the real app, captured from the running client, not drawn.
# Czech voice-over, so only the Czech homepage plays it, at the end of the day.
HOME_TOUR = {
    "cs": {
        "stem": "rodinka-product-tour-9x16",
        "seconds": 57,
        "kicker": "PRODUKTOVÁ PROHLÍDKA",
        "title": "Celý týden Novákových ve skutečné aplikaci",
        "text": "Necelá minuta s Novákovými: kalendář, úkoly, nákup, výlety a vzpomínky tak, jak je rodina opravdu používá. Na obrazovkách nejsou ilustrace, ale skutečná Rodinka.",
        "video_title": "Prohlídka Rodinky: týden Novákových",
    },
}

# The Nováks: the family from the Každodenní Rodinka series tells the homepage.
# Their names, the questions on their notes and the app wording in the phone and
# on the cards follow the spot (Rodinka/promo/rodinka-spot) and the app's own
# catalogues (Dnes u nás, Dnešní program, Přidal/a, V tento den, Zásobník
# nápadů, the escort's “Půjdu”). The paper figures and the notes are renders
# from the spot's engine in /assets/novakovi/; the notes carry the question in
# the page's language (listek-<key>[-<locale>].webp). Everything drawn is
# aria-hidden or has its words in the HTML next to it.
HOME_NOVAK = {
    "cs": {
        "family": "Novákovi",
        "names": {"mama": "Máma", "tata": "Táta", "ema": "Ema", "kuba": "Kuba", "babicka": "Babička"},
        "eyebrow": "Seznamte se: Novákovi",
        "situations": ("Kdo dnes vyzvedne Kubu ze školky?", "Ema plánuje, kam o víkendu."),
        "lead": "Kalendář, úkoly, nákupy, jídla i výlety mají Novákovi v Rodince pohromadě.",
        "notes_label": "Otázky, které Novákovi řeší každý den",
        "pickup": ("Babička potvrdí vyzvednutí z odkazu. Účet k tomu nepotřebuje.", "Jak potvrzení funguje"),
        "toggle": ("Dát to do Rodinky", "Ukázat zase chaos"),
        "calm": "A je jasno.",
        "phone": {
            "title": "Dnes u nás", "date": "Úterý 13. října", "summary": "Dnes vás čekají 3 věci.",
            "program": "Dnešní program", "week": "Tento týden",
            "today": (("15:30", "Vyzvednutí ze školky", "Kuba · doprovází Táta"), ("16:30", "Judo", "Ema · doprovází Táta"), ("18:30", "Večeře u babičky", "Celá rodina")),
            "later": (("St", "Vyzvednutí ze školky", "Kuba · doprovází Babička"), ("", "Nákupní seznam", "Mléko, banány, máslo…"), ("So", "Stezka korunami stromů", "Naplánováno na sobotu")),
            "nav": ("Dnes", "Kalendář", "Vzpomínky", "Plánovat", "Rodina"),
        },
        "cast": {
            "kicker": "SEZNAMTE SE",
            "title": "Jak to chodí u Novákových",
            "lead": "Dva rodiče, dvě děti, babička na telefonu a pes, který by šel ven pořád. Každý má v Rodince to svoje a všichni vidí, co se jich týká.",
            "people": (
                ("Zapíše Kubovi zubaře a v sobotu vybírá s dětmi výlet.", "Termín vidí celá rodina."),
                ("Domlouvá Emě judo a vozí ji na trénink.", "Když se čas změní, upraví ho v kalendáři."),
                ("Pořád se ptá, kam pojedeme o víkendu.", "Teď vybíráme spolu."),
                ("Psát ještě neumí. Jogurty na nákup ale přidá.", "Hlasem.*"),
            ),
            "babicka": ("A babička.", "Vyzvedává Kubu, když ji rodina poprosí. Doprovod potvrdí jedním klepnutím, i bez účtu v Rodince."),
            "bady": ("A Bady.", "Venčení má v Rodince vlastní řádek s tím, kdo jde. Nikdo ho už nevenčí třikrát za ráno."),
            "footnote": "* Hlasové zadávání funguje na podporovaných zařízeních.",
        },
        "day": {
            "kicker": "JEDEN DEN U NOVÁKOVÝCH",
            "title": "Obyčejný týden. Nic se neztratí.",
            "lead": "Projděte si s Novákovými jedno úterý a kousek týdne kolem něj. U každé chvíle je krátké video ze série Každodenní Rodinka.",
            "rail": "Chvíle týdne",
            "stops": {
                "rano": ("7:12", "Úterý ráno", "Jeden pohled ráno a víme to všichni.", "U snídaně stačí otevřít obrazovku Dnes: kdo kam jde, kdo koho vyzvedává a kde se večer sejdeme. Táta najde svoje vyzvedávání, Ema svoje judo.", "Rodinný plánovač", ("Dnes u nás", "Dnes vás čekají 3 věci.", "Vyzvednutí · Judo · Večeře u babičky", "")),
                "nakup": ("10:40", "Dopoledne", "Nákup si píšeme dohromady. I to máslo.", "Máma stojí v obchodě a odpovědi z chatu chodí po jedné. Ve sdíleném seznamu je všechno pohromadě, roztříděné podle sekcí, a co kdo přidá, ukáže se hned.", "Sdílený nákupní seznam", ("Nákupní seznam", "Máslo", "Přidal/a Táta", "")),
                "skolka": ("15:30", "Odpoledne", "U vyzvednutí je vidět, kdo jde.", "Máma i táta počítali s tím, že Kubu vyzvedne ten druhý. V kalendáři má vyzvednutí i doprovod, takže otázka „vyzvedneš ho, že jo?“ odpadá.", "Rodinný kalendář", ("15:30", "Vyzvednutí ze školky", "Kuba · doprovází Táta", "")),
                "judo": ("16:30", "Odpoledne", "Kroužky nemusí nikdo držet v hlavě.", "Ve čtyři? V pět? Denní linka na obrazovce Dnes ukáže, že Ema má judo v půl páté a kdo ji veze.", "Denní přehled v plánovači", ("16:30", "Judo", "Ema · doprovází Táta", "")),
                "vecere": ("18:30", "Večer", "Co se domluví, nezapadne v chatu.", "Babiččina sedmdesátka se řešila v chatu, v kalendáři, na lepíku i v e-mailu. V Rodince z toho zůstane jedno místo: oslava, dort a co ještě koupit.", "Aplikace pro rodinu", ("18:30", "Večeře u babičky", "Celá rodina", "")),
                "babicka": ("Středa", "O den později", "Babička ví, kdy jde. A nemusí luštit vzkazy.", "Místo zpráv od obou rodičů dostane babička jeden doprovod: kdy, kam a koho. Klepne na „Půjdu“ a rodina u události hned vidí, že je potvrzeno. Z rodiny vidí jen to, k čemu ji přizvete.", "Rodina napříč generacemi", ("Středa 15:30", "Vyzvednutí ze školky", "Kuba", "Potvrzeno")),
                "vylet": ("Sobota", "Víkend", "Nápady, které nezapadnou.", "Tátův odkaz z chatu, screenshot hradu, babiččina pohlednice: všechno se sejde v Zásobníku nápadů. Kuba přidá srdíčko a sobota je naplánovaná.", "Rodinné výlety", ("Zásobník nápadů", "Stezka korunami stromů", "Naplánováno na sobotu", "")),
                "vzpominka": ("Za rok", "O rok později", "A tohle si chceme pamatovat.", "Kuba poprvé sám na kole. Máma uloží fotku do Rodinky a o rok později se k ní celá rodina vrátí na obrazovce Dnes v sekci V tento den.", "Rodinné vzpomínky", ("V tento den", "Kuba poprvé sám na kole", "Před rokem", "")),
            },
        },
    },
    "sk": {
        "family": "Novákovci",
        "names": {"mama": "Mama", "tata": "Ocko", "ema": "Ema", "kuba": "Kuba", "babicka": "Babka"},
        "eyebrow": "Zoznámte sa: Novákovci",
        "situations": ("Kto dnes vyzdvihne Kubu zo škôlky?", "Ema plánuje, kam cez víkend."),
        "lead": "Kalendár, úlohy, nákupy, jedlá aj výlety majú Novákovci v Rodinke pokope.",
        "notes_label": "Otázky, ktoré Novákovci riešia každý deň",
        "pickup": ("Babka potvrdí vyzdvihnutie cez odkaz. Účet na to nepotrebuje.", "Ako potvrdenie funguje"),
        "toggle": ("Dať to do Rodinky", "Ukázať zase chaos"),
        "calm": "A je jasno.",
        "phone": {
            "title": "Dnes u nás", "date": "Utorok 13. októbra", "summary": "Dnes vás čakajú 3 veci.",
            "program": "Dnešný program", "week": "Tento týždeň",
            "today": (("15:30", "Vyzdvihnutie zo škôlky", "Kuba · sprevádza Ocko"), ("16:30", "Džudo", "Ema · sprevádza Ocko"), ("18:30", "Večera u babky", "Celá rodina")),
            "later": (("St", "Vyzdvihnutie zo škôlky", "Kuba · sprevádza Babka"), ("", "Nákupný zoznam", "Mlieko, banány, maslo…"), ("So", "Chodník korunami stromov", "Naplánované na sobotu")),
            "nav": ("Dnes", "Kalendár", "Spomienky", "Plánovať", "Rodina"),
        },
        "cast": {
            "kicker": "ZOZNÁMTE SA",
            "title": "Ako to chodí u Novákovcov",
            "lead": "Dvaja rodičia, dve deti, babka na telefóne a pes, ktorý by šiel von stále. Každý má v Rodinke to svoje a všetci vidia, čo sa ich týka.",
            "people": (
                ("Zapíše Kubovi zubára a v sobotu vyberá s deťmi výlet.", "Termín vidí celá rodina."),
                ("Dohaduje Eme džudo a vozí ju na tréning.", "Keď sa čas zmení, upraví ho v kalendári."),
                ("Stále sa pýta, kam pôjdeme cez víkend.", "Teraz vyberáme spolu."),
                ("Písať ešte nevie. Jogurty na nákup ale pridá.", "Hlasom.*"),
            ),
            "babicka": ("A babka.", "Vyzdvihuje Kubu, keď ju rodina poprosí. Sprievod potvrdí jedným ťuknutím, aj bez účtu v Rodinke."),
            "bady": ("A Bady.", "Venčenie má v Rodinke vlastný riadok s tým, kto ide. Nikto ho už nevenčí trikrát za ráno."),
            "footnote": "* Hlasové zadávanie funguje na podporovaných zariadeniach.",
        },
        "day": {
            "kicker": "JEDEN DEŇ U NOVÁKOVCOV",
            "title": "Obyčajný týždeň. Nič sa nestratí.",
            "lead": "Prejdite si s Novákovcami jeden utorok a kúsok týždňa okolo neho. Pri každej chvíli uvidíte, ako ju rieši Rodinka.",
            "rail": "Chvíle týždňa",
            "stops": {
                "rano": ("7:12", "Utorok ráno", "Jeden pohľad ráno a vieme to všetci.", "Pri raňajkách stačí otvoriť obrazovku Dnes: kto kam ide, kto koho vyzdvihuje a kde sa večer stretneme. Ocko nájde svoje vyzdvihnutie, Ema svoje džudo.", "Rodinný plánovač", ("Dnes u nás", "Dnes vás čakajú 3 veci.", "Vyzdvihnutie · Džudo · Večera u babky", "")),
                "nakup": ("10:40", "Dopoludnia", "Nákup si píšeme spolu. Aj to maslo.", "Mama stojí v obchode a odpovede z chatu chodia po jednej. V spoločnom zozname je všetko pokope, roztriedené podľa sekcií, a čo kto pridá, ukáže sa hneď.", "Spoločný nákupný zoznam", ("Nákupný zoznam", "Maslo", "Pridal/a Ocko", "")),
                "skolka": ("15:30", "Popoludní", "Pri vyzdvihnutí je vidieť, kto ide.", "Mama aj ocko rátali s tým, že Kubu vyzdvihne ten druhý. V kalendári má vyzdvihnutie aj sprievod, takže otázka „vyzdvihneš ho, však?“ odpadá.", "Rodinný kalendár", ("15:30", "Vyzdvihnutie zo škôlky", "Kuba · sprevádza Ocko", "")),
                "judo": ("16:30", "Popoludní", "Krúžky nemusí nikto držať v hlave.", "O štvrtej? O piatej? Denná linka na obrazovke Dnes ukáže, že Ema má džudo o pol piatej a kto ju vezie.", "Denný prehľad v plánovači", ("16:30", "Džudo", "Ema · sprevádza Ocko", "")),
                "vecere": ("18:30", "Večer", "Čo sa dohodne, nezapadne v chate.", "Babkina sedemdesiatka sa riešila v chate, v kalendári, na lístočku aj v e-maile. V Rodinke z toho zostane jedno miesto: oslava, torta a čo ešte kúpiť.", "Aplikácia pre rodinu", ("18:30", "Večera u babky", "Celá rodina", "")),
                "babicka": ("Streda", "O deň neskôr", "Babka vie, kedy ide. A nemusí lúštiť odkazy.", "Namiesto správ od oboch rodičov dostane babka jeden sprievod: kedy, kam a koho. Ťukne na „Pôjdem“ a rodina pri udalosti hneď vidí, že je potvrdené. Z rodiny vidí len to, k čomu ju prizvete.", "Rodina naprieč generáciami", ("Streda 15:30", "Vyzdvihnutie zo škôlky", "Kuba", "Potvrdené")),
                "vylet": ("Sobota", "Víkend", "Nápady, ktoré nezapadnú.", "Ockov odkaz z chatu, screenshot hradu, babkina pohľadnica: všetko sa stretne v Zásobníku nápadov. Kuba pridá srdiečko a sobota je naplánovaná.", "Rodinné výlety", ("Zásobník nápadov", "Chodník korunami stromov", "Naplánované na sobotu", "")),
                "vzpominka": ("O rok", "O rok neskôr", "A toto si chceme pamätať.", "Kuba prvýkrát sám na bicykli. Mama uloží fotku do Rodinky a o rok neskôr sa k nej celá rodina vráti na obrazovke Dnes v sekcii V tento deň.", "Rodinné spomienky", ("V tento deň", "Kuba prvýkrát sám na bicykli", "Pred rokom", "")),
            },
        },
    },
    "en": {
        "family": "Nováks",
        "names": {"mama": "Mom", "tata": "Dad", "ema": "Ema", "kuba": "Kuba", "babicka": "Grandma"},
        "eyebrow": "Meet the Nováks",
        "situations": ("Who’s picking Kuba up from preschool today?", "Ema is planning the weekend."),
        "lead": "The Nováks keep their calendar, chores, shopping, meals and trips together in Rodinka.",
        "notes_label": "Questions the Nováks ask every day",
        "pickup": ("Grandma can confirm pickup from a link. She doesn’t need an account.", "See how confirmation works"),
        "toggle": ("Put it in Rodinka", "Show the chaos again"),
        "calm": "All clear.",
        "phone": {
            "title": "Today at our place", "date": "Tuesday, 13 October", "summary": "You have 3 things today.",
            "program": "Today’s schedule", "week": "This week",
            "today": (("15:30", "Nursery pick-up", "Kuba · accompanied by Dad"), ("16:30", "Judo", "Ema · accompanied by Dad"), ("18:30", "Dinner at Grandma’s", "Whole family")),
            "later": (("Wed", "Nursery pick-up", "Kuba · accompanied by Grandma"), ("", "Shopping list", "Milk, bananas, butter…"), ("Sat", "Lipno Treetop Walk", "Planned for Saturday")),
            "nav": ("Today", "Calendar", "Memories", "Plan", "Family"),
        },
        "cast": {
            "kicker": "MEET THE FAMILY",
            "title": "Life with the Nováks",
            "lead": "Two parents, two children, Grandma on the phone and a dog who would go out all day. Everyone has their own corner of Rodinka, and everyone sees what concerns them.",
            "people": (
                ("Adds Kuba’s dentist appointment and picks a Saturday outing with the kids.", "The whole family can see the appointment."),
                ("Organises Ema’s judo and takes her to practice.", "If the time changes, he updates the calendar."),
                ("Keeps asking where we are going this weekend.", "Now we choose together."),
                ("Can’t write yet. Still adds yoghurts to the list.", "By voice.*"),
            ),
            "babicka": ("And Grandma.", "She picks Kuba up when the family asks her. She confirms with one tap, even without a Rodinka account."),
            "bady": ("And Bady.", "His walk has its own line in Rodinka, with who is taking him. Nobody walks him three times before breakfast any more."),
            "footnote": "* Voice input works on supported devices.",
        },
        "day": {
            "kicker": "ONE DAY WITH THE NOVÁKS",
            "title": "An ordinary week. Nothing gets lost.",
            "lead": "Spend a Tuesday with the Nováks, plus a little of the week around it. For each moment you will see how Rodinka handles it.",
            "rail": "Moments of the week",
            "stops": {
                "rano": ("7:12", "Tuesday morning", "One look in the morning and we all know.", "At breakfast the Today screen is enough: who is going where, who is picking up whom and where we meet in the evening. Dad finds his pick-up, Ema her judo.", "Family planner", ("Today at our place", "You have 3 things today.", "Pick-up · Judo · Dinner at Grandma’s", "")),
                "nakup": ("10:40", "Mid-morning", "We write the shopping list together. Butter included.", "Mom is in the shop and the answers from the chat arrive one by one. The shared list keeps everything in one place, sorted into sections, and whatever someone adds shows up straight away.", "Shared shopping list", ("Shopping list", "Butter", "Added by Dad", "")),
                "skolka": ("15:30", "Afternoon", "The pick-up shows who is going.", "Mom and Dad each assumed the other was getting Kuba. In the calendar the pick-up has someone accompanying it, so “you’re getting him, right?” is no longer a question.", "Family calendar", ("15:30", "Nursery pick-up", "Kuba · accompanied by Dad", "")),
                "judo": ("16:30", "Afternoon", "Nobody has to keep the clubs in their head.", "Four? Five? The day line on the Today screen shows that Ema has judo at half past four and who is driving her.", "Daily overview in the planner", ("16:30", "Judo", "Ema · accompanied by Dad", "")),
                "vecere": ("18:30", "Evening", "What gets agreed doesn’t sink in the chat.", "Grandma’s 70th was discussed in the chat, the calendar, on a sticky note and by email. In Rodinka it all ends up in one place: the party, the cake and what still needs buying.", "Family organizer app", ("18:30", "Dinner at Grandma’s", "Whole family", "")),
                "babicka": ("Wednesday", "The next day", "Grandma knows when she’s needed. No decoding messages.", "Instead of messages from both parents, Grandma gets one request: when, where and who. She taps “I’ll go” and the family sees straight away that it is confirmed. She only sees what you invite her to.", "Family across generations", ("Wednesday 15:30", "Nursery pick-up", "Kuba", "Confirmed")),
                "vylet": ("Saturday", "Weekend", "Ideas that don’t get lost.", "Dad’s link from the chat, a screenshot of a castle, Grandma’s postcard: they all meet in the idea pool. Kuba adds a heart and Saturday is planned.", "Family trips", ("Idea pool", "Lipno Treetop Walk", "Planned for Saturday", "")),
                "vzpominka": ("A year on", "A year later", "And this is something we want to remember.", "Kuba rides his bike on his own for the first time. Mom saves the photo in Rodinka, and a year later the whole family comes back to it on the Today screen under On this day.", "Family memories", ("On this day", "Kuba’s first ride on his own", "A year ago", "")),
            },
        },
    },
}

HOME = {
    "cs": {
        "title": "Rodinka – rodinný plánovač, kalendář, úkoly a nákupy",
        "description": "Rodinný plánovač pro celou rodinu: sdílený kalendář, úkoly, nákupy a jídla, výlety i vzpomínky. Zapojit můžete i prarodiče a další blízké. Na mobilu i počítači.",
        "og_title": "Rodinka: méně domlouvání, víc času spolu",
        "og_description": "Společný kalendář, úkoly, nákupy, jídla, výlety i vzpomínky — pro rodiče, děti i ty, kdo rodině pomáhají.",
        "og_alt": "Rodinka – rodinný plánovač s kalendářem, úkoly, nákupy a jídly",
        "eyebrow": "Rodinný plánovač pro celou rodinu",
        "h1": "Méně domlouvání. Víc času spolu.",
        "lead": "Rodinka drží pohromadě kalendář, úkoly, nákupy a jídla celé domácnosti — a k tomu výlety a vzpomínky, ke kterým se rádi vrátíte. Zapojit můžete i prarodiče a další blízké. Každý vidí to, co se ho týká.",
        "how_link": "Podívat se, jak začít",
        "proof": ("Bez platební karty", "Na mobilu i počítači", "Nákup i bez signálu"),
        "trust_title": "Jedna rodina, společný přehled.",
        "trust_text": "Založíte rodinu, pozvete dalšího dospělého a později i ty, kdo vám pomáhají.",
        "directory_kicker": "VŠECHNA TÉMATA",
        "directory_title": "Průvodce podle toho, co doma řešíte",
        "directory_lead": "Každá stránka popisuje jednu oblast Rodinky: jak funguje, komu pomáhá a na co se lidé nejčastěji ptají.",
        "quote": "Rodinka není o dokonale zorganizovaném životě. Je o tom, aby organizování neleželo jen na jednom člověku.",
        "quote_by": "Vytvořeno pro skutečné domácnosti",
        "cta_kicker": "MŮŽETE ZAČÍT HNED",
        "cta_title": "Dejte rodinnému chaosu společný domov.",
        "cta_text": "Stáhněte si Rodinku do telefonu, nebo ji otevřete v prohlížeči. Řeknete, kdo do rodiny patří a s čím má pomáhat, a můžete začít.",
        "login": "Už mám účet",
        "journey": (("1. Kdo do Rodinky patří", "Děti, druhý dospělý, mazlíček."), ("2. S čím má pomáhat", "Podle toho seřadíme první kroky."), ("3. Tohle je vaše Rodinka", "Znak rodiny a pár návrhů na Dnes.")),
        "install_title": "Chcete Rodinku jako aplikaci ve Windows?",
        "install_text": "Microsoft Store je alternativní způsob instalace. Na mobilu si webovou verzi přidáte na plochu jako aplikaci.",
        "store": "Otevřít Microsoft Store",
        "fine_print": "Bez platební karty. Funguje na mobilu i počítači.",
    },
    "sk": {
        "title": "Rodinka – rodinný plánovač, kalendár, úlohy a nákupy",
        "description": "Rodinný plánovač pre celú rodinu: zdieľaný kalendár, úlohy, nákupy a jedlá, výlety aj spomienky. Zapojiť môžete aj starých rodičov a ďalších blízkych. V mobile aj počítači.",
        "og_title": "Rodinka: menej dohadovania, viac času spolu",
        "og_description": "Spoločný kalendár, úlohy, nákupy, jedlá, výlety aj spomienky — pre rodičov, deti aj tých, ktorí rodine pomáhajú.",
        "og_alt": "Rodinka – rodinný plánovač s kalendárom, úlohami, nákupmi a jedlami",
        "eyebrow": "Rodinný plánovač pre celú rodinu",
        "h1": "Menej dohadovania. Viac času spolu.",
        "lead": "Rodinka drží pokope kalendár, úlohy, nákupy a jedlá celej domácnosti — a k tomu výlety a spomienky, ku ktorým sa radi vrátite. Zapojiť môžete aj starých rodičov a ďalších blízkych. Každý vidí to, čo sa ho týka.",
        "how_link": "Pozrieť sa, ako začať",
        "proof": ("Bez platobnej karty", "V mobile aj počítači", "Nákup aj bez signálu"),
        "trust_title": "Jedna rodina, spoločný prehľad.",
        "trust_text": "Založíte rodinu, pozvete ďalšieho dospelého a neskôr aj tých, ktorí vám pomáhajú.",
        "directory_kicker": "VŠETKY TÉMY",
        "directory_title": "Sprievodca podľa toho, čo doma riešite",
        "directory_lead": "Každá stránka opisuje jednu oblasť Rodinky: ako funguje, komu pomáha a na čo sa ľudia najčastejšie pýtajú.",
        "quote": "Rodinka nie je o dokonale zorganizovanom živote. Je o tom, aby organizovanie neležalo iba na jednom človeku.",
        "quote_by": "Vytvorené pre skutočné domácnosti",
        "cta_kicker": "MÔŽETE ZAČAŤ HNEĎ",
        "cta_title": "Dajte rodinnému chaosu spoločný domov.",
        "cta_text": "Stiahnite si Rodinku do telefónu alebo ju otvorte v prehliadači. Poviete, kto do rodiny patrí a s čím má pomáhať, a môžete začať.",
        "login": "Už mám účet",
        "journey": (("1. Kto do Rodinky patrí", "Deti, druhý dospelý, zvieratko."), ("2. S čím má pomáhať", "Podľa toho zoradíme prvé kroky."), ("3. Toto je vaša Rodinka", "Znak rodiny a pár návrhov na Dnes.")),
        "install_title": "Chcete Rodinku ako aplikáciu vo Windows?",
        "install_text": "Microsoft Store je alternatívny spôsob inštalácie. V mobile si webovú verziu pridáte na plochu ako aplikáciu.",
        "store": "Otvoriť Microsoft Store",
        "fine_print": "Bez platobnej karty. Funguje v mobile aj počítači.",
    },
    "en": {
        "title": "Rodinka – family planner, calendar, chores and shopping",
        "description": "A family planner for the whole family: a shared calendar, chores, shopping and meals, plus trips and memories. Grandparents and others who help with the children can join in too. On phones and computers.",
        "og_title": "Rodinka: less back-and-forth, more time together",
        "og_description": "A shared calendar, chores, shopping, meals, trips and memories — for parents, children and the people who help.",
        "og_alt": "Rodinka family organizer with a calendar, chores, shopping list and meals",
        "eyebrow": "A family planner for the whole family",
        "h1": "Less back-and-forth. More time together.",
        "lead": "Rodinka keeps the household’s calendar, chores, shopping and meals together — plus the trips and memories you will want to come back to. Grandparents and others who help with the children can join in too. Everyone sees what concerns them.",
        "how_link": "See how to start",
        "proof": ("No payment card", "Phone and computer", "Shopping without a signal"),
        "trust_title": "One family, one shared view.",
        "trust_text": "Create your family, invite another adult, and later the people who help you.",
        "directory_kicker": "EVERY TOPIC",
        "directory_title": "A guide to what your household deals with",
        "directory_lead": "Each page covers one area of Rodinka: how it works, who it helps and the questions people ask most.",
        "quote": "Rodinka is not about a perfectly organized life. It is about making sure the organizing does not sit with just one person.",
        "quote_by": "Made for real households",
        "cta_kicker": "YOU CAN START RIGHT AWAY",
        "cta_title": "Give family chaos one shared home.",
        "cta_text": "Get Rodinka on your phone or open it in a browser. Say who is in your family and what it should help with, and you are ready.",
        "login": "I already have an account",
        "journey": (("1. Who is in your Rodinka", "Children, the other adult, a pet."), ("2. What it should help with", "We use your answer to order the first steps."), ("3. This is your Rodinka", "Your family mark and a few ideas for Today.")),
        "install_title": "Would you like Rodinka as a Windows app?",
        "install_text": "Microsoft Store is another way to install Rodinka. On a phone, add the web version to your home screen like an app.",
        "store": "Open Microsoft Store",
        "fine_print": "No payment card. Works on phones and computers.",
    },
}


TOPICS = {
    "cs": {
        "planner": {
            "title": "Rodinný plánovač pro klidnější domácnost | Rodinka",
            "description": "Rodinný plánovač spojí kalendář, úkoly, nákupy a jídla do jednoho přehledu. Zjistěte, jak si doma rozdělit plánování bez dalšího chaosu.",
            "og_title": "Rodinný plánovač, který není další domácí projekt",
            "og_description": "Praktický společný přehled pro termíny, povinnosti, nákupy a jídlo — aby organizování neleželo na jednom člověku.",
            "og_alt": "Rodinka jako společný rodinný plánovač pro každodenní domácnost",
            "eyebrow": "SPOLEČNÝ RODINNÝ PŘEHLED",
            "h1": "Rodinný plánovač pro věci, které doma řešíte každý den",
            "lead": "Kroužky, vyzvedávání, nákupy, večeře i úkoly se snadno rozutečou mezi kalendář, chat a papírek na lednici. Rodinný plánovač dává celé domácnosti jedno místo, kam se podívat.",
            "problem_title": "Rodinné plánování není práce pro jednoho člověka",
            "problem": ("V mnoha domácnostech drží termíny a povinnosti v hlavě jeden rodič. Ostatní se ptají, co je dnes potřeba, a odpověď se znovu hledá ve zprávách. Nejde o nedostatek snahy — informace jen nemají společný domov.", "Dobře nastavený plánovač nemá přidávat administrativu. Má během pár vteřin ukázat, kdo dnes vyzvedává dítě, kdy začíná kroužek, co chybí doma a co bude k večeři."),
            "scenarios": (("Ráno bez pátrání", "Před odchodem každý vidí dnešní termíny, doprovod i důležité domácí úkoly."), ("Změna se neztratí", "Když se trénink posune nebo někdo přidá nákup, změna je ve společném přehledu."), ("Méně mentální zátěže", "Plán nemusí hlídat jediný člověk. Rodina si informace i odpovědnost skutečně sdílí.")),
            "help_title": "Jak Rodinka pomáhá organizovat rodinu",
            "help_intro": "Začít můžete jedinou oblastí a další přidat až ve chvíli, kdy dávají smysl. Všechny ale zůstávají propojené v jednom rodinném prostoru.",
            "steps": (("Sdílejte stejný plán", "Rodinný kalendář ukazuje společné i osobní události a pomáhá ujasnit, kdo má co na starosti."), ("Rozdělte konkrétní povinnosti", "Úkol dostane člověka a termín, takže z neurčitého „mělo by se“ vznikne srozumitelná dohoda."), ("Mějte provoz domácnosti při ruce", "Nákupní seznam a plán jídel doplní termíny o praktické věci, které se řeší každý týden.")),
            "answers_title": "Časté otázky o rodinném plánování",
            "answers": (("Co má umět dobrý rodinný plánovač?", "Především rychle ukázat společný kalendář, rozdělené úkoly a praktické seznamy. Ovládání má být natolik jednoduché, aby se zapojili všichni dospělí v domácnosti a podle věku i děti."), ("Jak začít, když rodina nechce další aplikaci?", "Vyberte jednu opakovanou bolest — třeba kroužky nebo nákup. Jakmile společný přehled ušetří pár dotazů, přidejte další oblast. Není nutné převádět všechno první den."), ("Jak snížit rodinné domlouvání přes chat?", "Do chatu patří rozhovor, ne dlouhodobý přehled. Termíny, úkoly a položky nákupu zapisujte na společné místo a ve zprávě už jen upozorněte na změnu, pokud je to potřeba."), ("Jak zapojit prarodiče a další blízké do plánu?", "Nemusí vidět celý plán. K termínu, kam jdou s dětmi, jim pošlete odkaz k potvrzení, nebo je pozvete jako pomocníky. Pak uvidí jen své doprovody a nic dalšího z rodiny. Pokud mají vlastní Rodinku, mohou je mít i ve svém kalendáři."), ("Pomůže Rodinka naplánovat celý týden dopředu?", "S Rodinkou Pro ano. Rodinný týden ukáže na jednom místě, co je v týdnu potřeba dořešit: doprovody bez přiřazeného dospělého, přípravy na akce, úkoly, termíny plateb a na přání i nenaplánované večeře. Sám nic nevytváří, jen vás odvede tam, kde se věc řeší. Na situace, které se opakují — víkend pryč, výlet nebo oslava — si uložíte Rodinný scénář a z něj pokaždé vytvoříte novou přípravu, kterou dospělí společně odškrtávají.")),
            "card": "Jeden přehled pro termíny, domácí povinnosti, nákupy i jídla.",
            "cta_title": "Začněte tím, co doma řešíte nejčastěji.",
            "cta_text": "Vytvořte Rodinku a přidejte první termín, úkol nebo položku nákupu. Zbytek může přijít postupně.",
        },
        "calendar": {
            "title": "Rodinný kalendář pro rodiče i děti | Rodinka",
            "description": "Sdílený rodinný kalendář pro kroužky, školu, lékaře i vyzvedávání. Všichni vidí, co se děje a kdo má co zařídit.",
            "og_title": "Rodinný kalendář bez dotazů „kdo vyzvedává?“",
            "og_description": "Mějte školu, kroužky, lékaře, návštěvy i doprovod v jednom kalendáři pro celou domácnost.",
            "og_alt": "Sdílený rodinný kalendář Rodinka s termíny a doprovodem",
            "eyebrow": "TERMÍNY PRO CELOU DOMÁCNOST",
            "h1": "Sdílený rodinný kalendář, ve kterém je jasno",
            "lead": "Kdy je besídka, kdo veze na plavání a jestli je sobotní návštěva potvrzená? Rodinný kalendář drží termíny i domluvený doprovod pohromadě, aby se každý mohl podívat sám.",
            "problem_title": "Samotný termín často nestačí",
            "problem": ("Rodinný program není jen seznam hodin. U dětských aktivit je stejně důležité vědět, koho se událost týká, kam se jede a kdo z dospělých zajišťuje cestu. Když část informace zůstane v chatu, kalendář nepomůže naplno.", "Společný kalendář má být rychlý při ranní kontrole i při plánování celého týdne. Opakované kroužky se zapíší jednou, jednorázová změna se ukáže všem a rodina nemusí udržovat několik rozdílných verzí plánu."),
            "scenarios": (("Kroužky dětí", "Plavání, hudebka i trénink mají čas, místo, dítě a domluvený doprovod."), ("Škola a lékaři", "Třídní schůzky, preventivní prohlídky a volné dny nezůstávají jen v e-mailu jednoho rodiče."), ("Víkendy a návštěvy", "Rodinné oslavy nebo víkend u prarodičů jsou vidět dřív, než se naplánuje něco dalšího.")),
            "help_title": "Jak funguje sdílený rodinný kalendář v Rodince",
            "help_intro": "Události zapisujete do stejného rodinného prostoru. Každý dospělý tak pracuje s aktuálním plánem a nemusí čekat, až mu druhý pošle screenshot.",
            "steps": (("Přidejte událost", "Zapište čas, místo a člena rodiny, kterého se událost týká. U pravidelného kroužku nastavte opakování."), ("Oddělte, koho se to týká, od toho, kdo to zajišťuje", "U události je zvlášť vidět účastník — třeba dítě, které jde na plavání — a zvlášť dospělý, který ho tam doveze. Jsou to dvě různé informace a Rodinka je nesbaluje do jedné."), ("Kontrolujte společný týden", "Přepnete si měsíc, týden nebo agendu podle naléhavosti. Při plánování vlastního programu všichni dospělí vidí stejné rodinné závazky."), ("Nechte důležité dny přijít samy", "Narozeniny a jmeniny členů rodiny, výročí, vlastní dny i státní svátky se v kalendáři ukazují jako tichá vrstva, která neblokuje čas. Na ty důležité vám Rodinka může připomenout s předstihem.")),
            "answers_title": "Co lidé hledají u rodinného kalendáře",
            "answers": (("Jak sdílet rodinný kalendář mezi rodiči?", "Vytvořte jeden rodinný prostor a pozvěte druhého dospělého. Události zapisujte tam, ne do dvou oddělených kalendářů, a doplňte i informaci o doprovodu, pokud je pro plán důležitá."), ("Jak zorganizovat kroužky dětí?", "U každého kroužku evidujte den, čas, místo, dítě a dopravu. Pravidelné termíny nastavte jako opakované a výjimky upravujte jednotlivě, aby zůstal týdenní plán čitelný."), ("Co když jeden týden veze dítě někdo jiný?", "Změníte doprovod jen u toho jednoho termínu. Opakovaná aktivita zůstane nedotčená, takže kvůli jedné výjimce nemusíte rozbíjet celou sérii ani ji zakládat znovu."), ("Patří do rodinného kalendáře i úkoly?", "Událost říká, kdy se něco děje. Přípravu — třeba koupit dárek nebo odevzdat přihlášku — je lepší vést jako samostatný úkol s termínem a odpovědnou osobou."), ("Upozorní kalendář na kolizi?", "Ano, když by jeden člen rodiny měl dva závazky ve stejnou dobu — třeba kroužek a lékaře. Dvě děti na dvou kroužcích najednou kolize nejsou, pokud každé veze někdo jiný. Upozornění nikdy nebrání uložení."), ("Jde potvrdit doprovod bez účtu?", "Ano. K potvrzení jednoho termínu stačí odkaz, který pošlete třeba babičce nebo dědovi. Kdo pomáhá pravidelně, může přijmout pozvánku vlastním účtem v Rodince a mít všechny své doprovody na jednom místě."), ("Jdou doprovody zobrazit ve vlastním kalendáři?", "Ano. Kdo má vlastní Rodinku a je v ní dospělým členem, může si po přijetí pozvánky v sekci Moje pomoc vybrat kalendář, nebo doprovody v kalendáři vůbec nezobrazovat. Nastavení jde kdykoli změnit. Doprovody tam vidí jen ten, koho se týkají. Kdo vlastní Rodinku nemá, najde je v sekci Moje pomoc.")),
            "card": "Kroužky, škola, návštěvy a vyzvedávání ve společném kalendáři.",
            "cta_title": "Ať se na plán nemusí nikdo znovu ptát.",
            "cta_text": "Přidejte do Rodinky první událost a domluvte rovnou i to, kdo ji zajišťuje.",
        },
        "shopping": {
            "title": "Sdílený nákupní seznam pro celou rodinu | Rodinka",
            "description": "Společný nákupní seznam, který může rodina průběžně doplňovat a v obchodě odškrtávat. Bez papírků a položek ztracených v chatu.",
            "og_title": "Společný nákupní seznam, který máte vždy po ruce",
            "og_description": "Přidávejte, co doma dochází, a nakupujte ze stejného aktuálního seznamu.",
            "og_alt": "Sdílený rodinný nákupní seznam v aplikaci Rodinka",
            "eyebrow": "NÁKUPY BEZ ZAPOMENUTÝCH ZPRÁV",
            "h1": "Sdílený nákupní seznam, do kterého může přidat každý",
            "lead": "Mléko došlo ráno, pečivo někdo napsal do chatu a seznam na lednici zůstal doma. Společný nákupní seznam zachytí položku ve chvíli, kdy si na ni někdo vzpomene — a v obchodě je pořád aktuální.",
            "problem_title": "Největší problém nákupu bývá sběr informací",
            "problem": ("Samotné nakupování je jednoduché. Složitější je zjistit, co opravdu chybí, jestli už to někdo přidal a kdo se dnes do obchodu dostane. Papírek funguje jen doma a zpráva v chatu rychle zapadne.", "Když má domácnost jeden seznam, nezáleží tolik na tom, kdo nakonec nakoupí. Položky může průběžně doplňovat každý, hotové věci se odškrtnou a zbytek zůstane pro příště."),
            "scenarios": (("Něco právě došlo", "Poslední mléko nebo prací gel se zapíše hned, ne až při vzpomínání před obchodem."), ("V obchodě bez signálu", "Seznam funguje, i když telefon signál nechytá. Odškrtnuté položky se dorovnají, jakmile se připojení vrátí."), ("Nakupuje někdo jiný", "Partner cestou z práce otevře stejný seznam a nemusí si vyžádat novou zprávu.")),
            "help_title": "Jak mít společný nákupní seznam v Rodince",
            "help_intro": "Seznam je součástí rodinného prostoru, takže ho vidí pozvaní členové domácnosti na mobilu i počítači.",
            "steps": (("Přidávejte průběžně — psaním i hlasem", "Zapište položku ve chvíli, kdy doma dochází. Na podporovaných zařízeních nemusíte psát: řekněte, co chybí, a Rodinka z toho připraví položky, které před přidáním ještě uvidíte a můžete upravit."), ("Nakupujte ze stejné verze, i bez signálu", "V obchodě položky odškrtávejte. Ostatní vidí, co je hotové, a nepřidávají stejné věci podruhé. Seznam funguje i offline a změny se dorovnají po návratu připojení."), ("Propojte nákup s jídlem", "Při plánování večeří doplňte potřebné suroviny, aby týdenní jídelníček nezůstal jen přáním.")),
            "answers_title": "Praktické otázky ke společnému nákupu",
            "answers": (("Jak sdílet nákupní seznam s partnerem?", "Používejte jeden seznam ve společném rodinném prostoru. Oba do něj mohou přidávat a při nákupu odškrtávat, takže není potřeba posílat pokaždé novou verzi."), ("Je lepší seznam v aplikaci, nebo na papíře?", "Papír je rychlý, když u něj právě stojíte. Sdílený seznam je ale dostupný i mimo domov a může ho aktualizovat více lidí. Pro domácnost, kde se v nákupech střídáte, bývá praktičtější."), ("Dá se nákupní seznam nadiktovat?", "Na podporovaných zařízeních ano. Řeknete, co chybí, Rodinka z toho připraví jednotlivé položky a ukáže je k potvrzení — teprve pak se přidají do seznamu. Rozpoznané položky můžete před přidáním upravit nebo smazat a nahrávka ani přepis se nikam neukládají."), ("Funguje seznam i bez signálu?", "Ano. Nákupní seznam je navržený tak, aby šel používat offline: v obchodě přidáváte i odškrtáváte položky dál a změny se dorovnají, jakmile se telefon připojí."), ("Umí Rodinka navrhnout, co koupit?", "S Rodinkou Pro ano. Akce Navrhnout nákup projde, co jste za posledních 30 dní koupili aspoň dvakrát, a nabídne věci, které by se podle vašeho rytmu mohly znovu hodit. Co už na seznamu je nebo jste koupili nedávno, vynechá. Nic se nepřidá, dokud návrh nepotvrdíte, a množství můžete předtím upravit.")),
            "card": "Jeden aktuální seznam doma i v obchodě, který doplňuje celá rodina.",
            "cta_title": "Příští nákup nemusí začínat hledáním zpráv.",
            "cta_text": "Otevřete v Rodince společný seznam a přidejte první věc, která doma právě dochází.",
        },
        "chores": {
            "title": "Rodinné úkoly a domácí povinnosti přehledně | Rodinka",
            "description": "Rozdělte domácí úkoly mezi členy rodiny, přidejte termín a mějte jasno, kdo co zařídí. Prakticky pro rodiče i děti.",
            "og_title": "Domácí povinnosti bez nekonečného připomínání",
            "og_description": "Konkrétní rodinné úkoly, jasná odpovědnost a přehled o tom, co je hotové.",
            "og_alt": "Rodinné úkoly a rozdělené domácí povinnosti v Rodince",
            "eyebrow": "KDO CO DOMA ZAŘÍDÍ",
            "h1": "Rodinné úkoly, které neleží jen v hlavě jednoho rodiče",
            "lead": "Objednat dítě k zubaři, vrátit knížky, vynést koš nebo připravit věci na výlet. Když má úkol konkrétního člověka a termín, domácnost se nemusí spoléhat na opakované připomínání.",
            "problem_title": "„Musíme to udělat“ ještě není rozdělený úkol",
            "problem": ("Domácí práce bývají viditelné až ve chvíli, kdy nejsou hotové. Ještě méně viditelné jsou organizační povinnosti: hlídat přihlášku na tábor, koupit dárek nebo zavolat opraváři. Pokud je drží v hlavě jeden člověk, nese i většinu mentální zátěže.", "Smyslem rodinných úkolů není měřit výkon domácnosti. Jde o jednoduchou dohodu: co je potřeba, kdo to převezme a dokdy. Hotový úkol pak nemusí nikdo znovu kontrolovat v chatu."),
            "scenarios": (("Drobné denní povinnosti", "Koš, nádobí nebo příprava aktovky mohou mít jednoduché a srozumitelné zadání."), ("Neviditelná organizace", "Telefonát lékaři, platba kroužku nebo nákup dárku dostanou vlastníka i termín."), ("Úkoly pro děti", "Dítě může mít vlastní přihlášení a v něm jen svoje úkoly. K úkolu lze přidat odměnu nebo kapesné a splnění potvrdí dospělý.")),
            "help_title": "Jak rozdělit domácí úkoly mezi členy rodiny",
            "help_intro": "Rodinka pomáhá převést neurčité povinnosti na malé konkrétní kroky, které jsou vidět ve společném přehledu.",
            "steps": (("Pojmenujte výsledek", "Místo „řešit školu“ napište konkrétně „odeslat přihlášku na výlet“. Každý hned ví, co znamená hotovo."), ("Přiřaďte člověka a termín", "Úkol nemá zůstat společný tak dlouho, až ho udělá ten nejvšímavější. Domluvte odpovědnost rovnou."), ("Opakujte, co se opakuje", "Vynést koš každé úterý nastavíte jednou. Jednorázová poznámka bez termínu i pravidelná povinnost jsou přitom stejný typ úkolu."), ("Nechte hotové věci zmizet z hlavy", "Splnění je vidět ostatním. U úkolů s odměnou ho dospělý potvrdí a částka se dítěti připíše.")),
            "answers_title": "Otázky k domácím úkolům a povinnostem",
            "answers": (("Jak rozdělit domácí práce spravedlivě?", "Nezačínejte jen viditelným úklidem. Sepište i plánování, telefonáty a hlídání termínů. Rozdělení pak posuzujte podle času a zátěže, ne pouze podle počtu položek."), ("Jak zadávat úkoly dětem?", "Úkol má odpovídat věku, být konkrétní a mít dosažitelný termín. Menším dětem pomůže krátké zadání a společná kontrola; cílem je návyk a zapojení, ne dokonalost."), ("Jak připomínat úkoly bez hádek?", "Dohodněte odpovědnost a zapište ji na společné místo. Připomínka pak neznamená, že jeden rodič druhého řídí; oba se mohou opřít o stejnou dohodu."), ("Jak fungují odměny a kapesné za úkoly?", "K úkolu můžete přidat odměnu a vyžadovat schválení dospělým. Dítě úkol odškrtne, rodič potvrdí splnění a částka se připíše. Pravidelné kapesné může být podmíněné tím, že jsou domluvené úkoly hotové."), ("Dá se rychlý úkol nadiktovat?", "Na podporovaných zařízeních ano — přímo na obrazovce Dnes. Řeknete, co je potřeba udělat, Rodinka z toho připraví návrhy úkolů a ukáže je k úpravě. Nic nevznikne dřív, než potvrdíte.")),
            "card": "Konkrétní povinnosti, jasný člověk a termín pro rodiče i děti.",
            "cta_title": "Rozdělte první úkol dřív, než se ztratí v hlavě.",
            "cta_text": "Přidejte do Rodinky jednu konkrétní povinnost a domluvte, kdo ji převezme.",
        },
        "meals": {
            "title": "Plánování jídel na týden pro celou rodinu | Rodinka",
            "description": "Naplánujte rodinná jídla na celý týden, snižte každodenní rozhodování a přidejte suroviny do společného nákupního seznamu.",
            "og_title": "Týdenní plán jídel bez každodenní otázky „co vařit?“",
            "og_description": "Praktický jídelní plán pro rodinu, který navazuje na společný nákupní seznam.",
            "og_alt": "Týdenní plánování rodinných jídel v aplikaci Rodinka",
            "eyebrow": "MÉNĚ ROZHODOVÁNÍ KOLEM VEČEŘE",
            "h1": "Plánování jídel na týden, které počítá se skutečným životem",
            "lead": "Některé dny je čas vařit, jindy se rodina vrací pozdě z kroužků. Týdenní plán jídel nemusí být dokonalý jídelníček — stačí, když dopředu odpoví na pár večerů a usnadní nákup.",
            "problem_title": "Nejtěžší často není vaření, ale rozhodování",
            "problem": ("Otázka „co bude k večeři?“ přichází obvykle ve chvíli, kdy je hlad a málo času. Bez rámcového plánu se častěji nakupuje narychlo, některé suroviny chybí a jiné se doma nestihnou využít.", "Rodinný plán má respektovat rytmus týdne. Po náročném odpoledni může počítat s rychlou večeří, o volnějším dni s jídlem, které trvá déle. A když se plán změní, není to selhání — jen aktualizace společného přehledu."),
            "scenarios": (("Den plný kroužků", "Na večer se naplánuje rychlé jídlo, které nevyžaduje dlouhou přípravu po návratu domů."), ("Společné víkendové vaření", "Rodina dopředu vidí, kdy je prostor na oblíbené jídlo nebo vaření s dětmi."), ("Nákup bez hádání", "Z plánovaných jídel vzniknou konkrétní suroviny ve společném nákupním seznamu.")),
            "help_title": "Jak plánovat jídlo na celý týden v Rodince",
            "help_intro": "Nejde o detailní dietní program. Rodinka spojuje jednoduchou představu o jídlech s tím, co je potřeba nakoupit.",
            "steps": (("Podívejte se na rodinný kalendář", "Nejdřív zvažte, které dny jsou dlouhé a kdy bude někdo doma dřív. Plán pak vychází z reálného času."), ("Vyberte několik jistých jídel", "Nemusíte vyplnit každý chod. Jídla, která běžně vaříte, si uložte do knihovny a příště je vyberete jedním klepnutím."), ("Nechte rodinu rozhodnout", "Když se doma nemůžete shodnout, vypište pár možností a nechte o víkendovém obědě hlasovat. Hlasovat můžou i děti."), ("Pošlete suroviny do nákupu", "U naplánovaného jídla přenesete potřebné suroviny do sdíleného nákupního seznamu jedním krokem, takže se nepřepisují ručně.")),
            "answers_title": "Časté otázky k plánování rodinného jídla",
            "answers": (("Jak plánovat jídlo na celý týden?", "Začněte rodinným programem a vyberte hlavní jídla podle času na přípravu. Neplánujte příliš těsně; jeden volný večer pomůže využít zbytky nebo reagovat na změnu."), ("Jak zapojit rodinu do výběru jídel?", "V Rodince můžete otevřít hlasování o jídle: vypíšete možnosti a každý člen rodiny včetně dětí dá svůj hlas. Rozhodnutí tak není na jednom člověku a plán má větší šanci, že bude fungovat."), ("Jak propojit jídelníček s nákupním seznamem?", "U každého plánovaného jídla projděte hlavní suroviny a chybějící přidejte do společného seznamu. Před nákupem ještě zkontrolujte zásoby, aby se věci zbytečně nedublovaly."), ("Může Rodinka navrhnout jídelníček na týden?", "S Rodinkou Pro ano. Navrhnout jídelníček vyplní prázdná místa v týdnu jídly z vaší rodinné knihovny — s důrazem na pestrost, oblíbená nebo rychlá jídla — a hlídá, aby se jídla neopakovala příliš brzy. Každé místo můžete vyměnit nebo odebrat. Uložený návrh je zatím jen návrh; do kalendáře se jídlo dostane, až ho potvrdíte. Nové recepty ani dietní doporučení Rodinka nevymýšlí.")),
            "card": "Jednoduchý plán večeří podle rodinného týdne a potřebných nákupů.",
            "cta_title": "Naplánujte pár večeří a ulevte zbytku týdne.",
            "cta_text": "Otevřete Rodinku, vyberte první jídlo a doplňte, co k němu bude potřeba koupit.",
        },
        "app": {
            "title": "Aplikace pro rodinu: kalendář, úkoly i nákupy | Rodinka",
            "description": "Rodinka je aplikace pro rodinu, která spojuje kalendář, domácí úkoly, nákupní seznam a plán jídel v jednom společném přehledu.",
            "og_title": "Jedna aplikace pro každodenní organizaci rodiny",
            "og_description": "Místo roztříštěných chatů, poznámek a kalendářů má rodina společný prostor pro to, co právě řeší.",
            "og_alt": "Aplikace Rodinka pro společnou organizaci rodinného života",
            "eyebrow": "APLIKACE PRO KAŽDODENNÍ RODINNÝ PROVOZ",
            "h1": "Aplikace pro rodinu, která spojuje plán i domácí povinnosti",
            "lead": "Kalendář ukazuje termíny, ale ne vždy nákup. Chat obsahuje domluvu, ale špatně se v něm hledá za týden. Rodinka spojuje praktické části rodinného života, aby každý věděl, kam se podívat.",
            "problem_title": "Rodina nepotřebuje více míst, ale méně hledání",
            "problem": ("Každý nástroj může fungovat dobře sám o sobě, přesto se celek rozpadá. Termín je v osobním kalendáři, seznam na papíře, úkol v hlavě a změna ve skupinovém chatu. Informace existují, jen nejsou dostupné všem ve správný okamžik.", "Dobrá aplikace pro rodinu nesmí vyžadovat správce na plný úvazek. Zápis běžné věci má být rychlý, společný přehled srozumitelný a jednotlivé části mají odpovídat situacím, které domácnost opravdu řeší."),
            "scenarios": (("Před odchodem z domu", "Jeden pohled ukáže dnešní program, doprovod a povinnosti, které nesmějí zůstat doma."), ("Během dne", "Kdokoli přidá chybějící nákup nebo označí hotový úkol, aniž by musel psát všem zvlášť."), ("Při plánování týdne", "Kalendář, jídla a domácí úkoly dávají dohromady realistický obraz toho, co rodinu čeká.")),
            "help_title": "Co najdete v aplikaci Rodinka",
            "help_intro": "Rodinka není jen kalendář s úkoly. Níže jsou čtyři vrstvy, ze kterých se skládá — používáte z nich jen to, co vaší domácnosti dává smysl.",
            "steps": (("Každodenní provoz", "Obrazovka Dnes s programem, denní linkou a tím, co potřebuje pozornost. Sdílený kalendář s opakovanými aktivitami a doprovodem, úkoly s vlastníkem a termínem, nákupní seznam fungující i offline a jídelníček s rodinným hlasováním."), ("Rodina, ne jen logistika", "Vzpomínky s dětskými milníky, poklady a společnými zážitky, Dnešní Rodinka s otázkou nebo hlasováním pro celou domácnost, tipy a plány výletů, dětské účty s vlastními úkoly a kapesným, pět rodinných her, rodinný chat a přání, u kterých si dospělí potichu zarezervují dárek."), ("Věci, na které se zapomíná", "Připomínky s tichými hodinami, doklady s hlídáním platnosti, zdravotní termíny a očkování, mazlíčci s veterinární historií, narozeniny a významné dny, rodinná místa s navigací a Miminko na cestě."), ("Širší rodina", "Potvrzení doprovodu odkazem i bez účtu; pomocníci, kteří vidí jen své termíny, a to i ve vlastní Rodince; jeden účet ve více rodinách; a předání profilu dítěti, když začne používat vlastní účet.")),
            "answers_title": "Jak vybírat aplikaci pro rodinu",
            "answers": (("Co by měla aplikace pro rodinu umět?", "Měla by pokrýt nejčastější společné situace, být rychlá na mobilu i počítači a dovolit více členům pracovat se stejnými aktuálními informacemi."), ("Nahradí Rodinka rodinný chat?", "Ne. Chat je skvělý pro rozhovor. Rodinka slouží jako přehled pro termíny, úkoly a seznamy, které potřebujete najít i později bez procházení historie zpráv."), ("Musí rodina začít používat všechny funkce?", "Nemusí. Nejpraktičtější je začít jednou oblastí, která dnes způsobuje nejvíce dotazů. Další části přidejte až tehdy, když domácnosti opravdu pomohou."), ("Funguje Rodinka bez internetu?", "Z velké části ano. Dnes, kalendář, úkoly a nákupní seznam jdou používat i měnit offline a změny se po připojení dorovnají. Jídelníček, vzpomínky nebo tipy na výlety si přečtete; zprávy a zdravotní záznamy potřebují připojení."), ("Můžou Rodinku používat i prarodiče?", "Ano, a nemusí kvůli tomu vidět celou rodinu. Prarodiče můžete pozvat jako členy rodiny, nebo jim posílat jen termíny, kam jdou s dětmi: odkazem k potvrzení, nebo jako pomocníkům s vlastním přihlášením. Mají-li vlastní Rodinku, mohou své doprovody vidět přímo v ní.")),
            "card": "Kalendář, povinnosti, nákupní seznam a jídla v jednom rodinném prostoru.",
            "cta_title": "Dejte rodinným informacím jedno známé místo.",
            "cta_text": "Stáhněte si Rodinku do telefonu, nebo ji otevřete v prohlížeči. Vytvořte rodinu a začněte první praktickou věcí.",
        },
        "baby": {
            "title": "Příprava na miminko společně | Rodinka",
            "description": "Připravujte se na miminko společně. Orientační cesta po týdnech, praktické přípravy a výběr jména v rodinném plánovači Rodinka.",
            "og_title": "Čekáte miminko? Připravíme se spolu.",
            "og_description": "Cesta po týdnech, praktické přípravy i společný výběr jména v jednom rodinném prostoru.",
            "og_alt": "Miminko na cestě v Rodince s přehledem příprav a výběrem jména",
            "eyebrow": "MIMINKO NA CESTĚ",
            "h1": "Čekáte miminko? Připravíme se spolu.",
            "lead": "Cesta po týdnech, praktické přípravy i společný výběr jména. Rodinka pomůže držet věci pohromadě ještě předtím, než se nový člen rodiny narodí.",
            "problem_title": "Přípravy snadno skončí v poznámkách, chatu a několika seznamech",
            "problem": ("Něco je v poznámkách, nákupy na jiném seznamu a důležitou drobnost si pamatuje jen jeden rodič. Kandidátní jména mezitím mizí mezi běžnými zprávami a není jasné, co už je připravené.", "Společný prostor nepřidává další povinný plán. Dává oběma rodičům klidné místo pro věci, které chtějí před příchodem miminka řešit společně a vlastním tempem."),
            "scenarios": (("Seznamy na několika místech", "Výbava na cesty, spaní nebo první dny nemusí být rozdělená mezi papír, poznámky a chat."), ("Jména v chatu", "Nápady na jména zůstávají pohromadě s preferencemi zapojených dospělých."), ("Co už je připravené?", "Oba rodiče vidí stejný přehled a mohou navázat tam, kde ten druhý skončil.")),
            "help_title": "Jak Rodinka pomůže s přípravou na miminko",
            "help_intro": "Miminko na cestě je organizační část Rodinky, ne zdravotní aplikace. Nabízí lehkou orientaci a praktický prostor pro společné přípravy.",
            "steps": (("Cesta po týdnech", "Orientační týden, jednoduchý průběh a vybrané momenty pomohou zasadit přípravy do času. Nejde o medicínské měření ani hodnocení zdravotního stavu."), ("Přípravy podle témat", "Inspiraci najdete v oblastech na cesty, spaní, krmení a kojení, hygiena a přebalování, oblečení, doma, porodnice a první dny nebo administrativa. Z položky checklistu navíc uděláte běžný úkol, nákup nebo událost, takže příprava nezůstane v odděleném seznamu."), ("Jména, která řešíte spolu", "Zapisujte si kandidátní jména, označte favority a sdílejte preference jako líbí se mi, možná nebo spíš ne. Nejde o soutěž ani skóre.")),
            "answers_title": "Časté otázky k přípravě na miminko",
            "answers": (("Je Rodinka těhotenská aplikace?", "Ne. Rodinka nenahrazuje zdravotní aplikaci ani doporučení lékaře. Pomáhá rodině s orientační cestou a praktickou organizací příprav."), ("Musíme použít celý checklist?", "Nemusíte. Seznam je inspirace a přehled, ne povinný nákupní plán. Každá rodina si ponechá jen to, co odpovídá jejím potřebám."), ("Můžeme společně vybírat jméno?", "Ano. Můžete si vést kandidátní jména, označit favority a u každého zachytit preference zapojených dospělých bez vyhlašování vítěze."), ("Uvidí informace automaticky děti?", "Ne. Část Miminko na cestě je určená dospělým v rodině, takže přípravy a citlivé informace zůstávají v jejich společném prostoru.")),
            "card": "Cesta po týdnech, praktické přípravy a společný výběr jména pohromadě.",
            "cta_title": "Připravujte se na nového člena rodiny společně.",
            "cta_text": "Otevřete Rodinku, přidejte Miminko na cestě a začněte tím, co chcete mít připravené jako první.",
        },
        "memories": {
            "title": "Rodinné vzpomínky a dětské milníky v jedné kronice | Rodinka",
            "description": "Dětské milníky, rodinné poklady a fotografie na jedné časové ose. Vzpomínku přiřadíte členovi rodiny a z milníku si můžete vytisknout kartičku.",
            "og_title": "Rodinné vzpomínky, které nezapadnou v galerii telefonu",
            "og_description": "Jedna společná kronika rodiny: dětské milníky, poklady a okamžiky, ke kterým se chcete vracet.",
            "og_alt": "Rodinné vzpomínky a dětské milníky v aplikaci Rodinka",
            "eyebrow": "RODINNÁ PAMĚŤ",
            "h1": "Rodinné vzpomínky a dětské milníky, které nezapadnou",
            "lead": "První krok, vysvědčení, kamínek z dovolené i fotka, u které se pokaždé smějete. Většina těchhle věcí skončí v galerii telefonu jednoho rodiče mezi tisíci dalšími snímky. Rodinka jim dává společné místo, kde je najde celá rodina.",
            "problem_title": "Vzpomínky se neztrácejí naráz, ale postupně",
            "problem": ("Fotek přibývá rychleji, než stíháme třídit. Za dva roky se k prvnímu kroku nedostanete přes dovolenou, Vánoce a stovky náhodných snímků — a příběh k té fotce zná jen ten, kdo ji vyfotil. Druhý rodič často nemá přístup vůbec.", "Rodinná paměť nepotřebuje další galerii. Potřebuje pár vět u fotky, datum, jméno člověka, kterého se to týká, a jedno místo, kam se dá vrátit. Rodinka proto vede vzpomínky jako společnou kroniku, ne jako úložiště souborů."),
            "scenarios": (("Dětské milníky", "První krok, první slovo, první den ve škole. Zapíšete, co se stalo a kdy, a přidáte fotku."), ("Rodinné poklady", "Obrázek, mušle z výletu nebo dopis od babičky. Fotografie, krátký popis a datum z nich udělají exponát rodinné sbírky."), ("Společné zážitky", "Výlet do zoo nebo obyčejný večer doma. Rodinné vzpomínce stačí pár vět, datum a klidně jedna fotka — a vznikne i z výletu nebo události v kalendáři.")),
            "help_title": "Jak Rodinka vede rodinné vzpomínky",
            "help_intro": "Vzpomínky jsou jedna sekce, ne rozcestník. Milníky, poklady, dětské hlášky i společné zážitky se prolínají na jedné ose, řazené rok za rokem, a každou položku můžete přiřadit konkrétnímu členovi rodiny.",
            "steps": (("Přidejte vzpomínku", "Fotografie, krátký popis a datum stačí. Nic dalšího není povinné a uložení nic neblokuje."), ("Přiřaďte ji člověku", "U milníku i pokladu je vidět, koho se týká. Každé dítě tak má vlastní časovou osu v rámci rodinné kroniky."), ("Vracejte se k nim", "Na obrazovce Dnes se občas připomene, co se stalo v tentýž den v minulých letech. Z milníku si můžete připravit kartičku k vytištění.")),
            "answers_title": "Časté otázky o rodinných vzpomínkách",
            "answers": (("Je Rodinka náhrada za fotogalerii nebo cloud?", "Ne. Rodinka není úložiště na všechny fotky z telefonu a nesnaží se jím být. Je to místo pro vybrané okamžiky, které chcete mít popsané, zařazené v čase a dostupné celé rodině — ne pro zálohu celé galerie."), ("Sledují dětské milníky, jestli je dítě „napřed“ nebo „pozadu“?", "Ne. Milník je vzpomínka na něco, co se stalo, ne tvrzení o tom, kdy by to dítě mělo umět. Rodinka proto nemá očekávaný věk, normy ani porovnávání dětí mezi sebou a nikdy neupozorní na to, že nějaký milník chybí."), ("Můžou vzpomínky vidět i děti?", "Ano, kronika je pro celou rodinu ke čtení. Zakládání a úpravy zůstávají na dospělých, takže se dítě může dívat, ale nic nesmaže."), ("Co se stane se vzpomínkami, když dítě vyroste?", "Zůstanou, kde jsou. Když dítě začne používat vlastní účet, předáte mu jeho profil i s celou historií: milníky, poklady a vzpomínky, které se ho týkají, má dál ve stejné rodinné kronice."), ("Dá se z rodinných vzpomínek udělat kniha?", "S Rodinkou Pro ano. Rodinná ročenka poskládá rok ze vzpomínek, Momentů dne, dětských milníků a hlášek, pokladů a dokončených výletů do knihy ve třech stylech. Stránky můžete přesouvat, upravit text i výřez fotografie a výsledek uložit jako PDF pro obrazovku nebo pro tisk se spadávkou a ořezovými značkami. Ročenku tvoří dospělí ve Vzpomínkách v nabídce ⋮.")),
            "card": "Dětské milníky, poklady a rodinné okamžiky na jedné časové ose.",
            "cta_title": "Dejte rodinným vzpomínkám společné místo.",
            "cta_text": "Otevřete v Rodince Vzpomínky a přidejte první milník nebo poklad. Stačí fotka, pár vět a datum.",
        },
        "documents": {
            "title": "Hlídání platnosti dokladů celé rodiny | Rodinka",
            "description": "Evidujte pasy, občanky a další doklady s datem platnosti. Rodinka pošle připomínku s předstihem, takže končící doklad nezjistíte až před dovolenou.",
            "og_title": "Platnost dokladů, kterou nemusíte nosit v hlavě",
            "og_description": "U každého dokladu je vidět, komu patří a do kdy platí. Připomínka přijde včas, ne na poslední chvíli.",
            "og_alt": "Přehled rodinných dokladů a jejich platnosti v aplikaci Rodinka",
            "eyebrow": "DOKLADY A JEJICH PLATNOST",
            "h1": "Platnost pasů a dokladů celé rodiny pod dohledem",
            "lead": "Pas se nedá vyřídit ze dne na den. Přesto se na jeho platnost obvykle přijde ve chvíli, kdy je zarezervovaná dovolená. U čtyřčlenné rodiny je to osm dokladů a osm různých dat, která si nikdo nepamatuje.",
            "problem_title": "Termín, na který si nikdo nevzpomene včas",
            "problem": ("Doklady mají jednu nepříjemnou vlastnost: mezi vyřízením a další potřebou uplyne pět nebo deset let. Připomínka v kalendáři se za tu dobu ztratí, telefon se vymění a papír ve šuplíku nikdo nečte. Platnost se tak nejčastěji řeší pod tlakem.", "Přitom stačí zapsat dvě informace — komu doklad patří a do kdy platí — a nechat je hlídat něco jiného než vlastní paměť. Rodinka je proto vede u rodiny, ne u jednoho člověka, a ozve se dřív, než je pozdě."),
            "scenarios": (("Před dovolenou", "Platnost pasů celé rodiny zkontrolujete na jedné obrazovce, ne přebíráním šuplíku."), ("Doklady dětí", "Dětské pasy a průkazy mají kratší platnost než ty vaše. U každého je vidět, komu patří."), ("Nejen doklady totožnosti", "Řidičský průkaz, technická nebo kartička pojišťovny — hlídat se dá cokoli, co má datum platnosti.")),
            "help_title": "Jak hlídání platnosti v Rodince funguje",
            "help_intro": "Doklady jsou v Rodince dostupné jen dospělým členům rodiny. Model je postavený kolem jediné otázky: co brzy přestane platit a čí to je.",
            "steps": (("Zapište doklad", "Název, majitel a datum platnosti. Volitelně datum vydání a poznámka, kde doklad fyzicky je."), ("Nechte si připomenout", "Ve výchozím nastavení přijde připomínka 180, 90, 30 a 7 dní před koncem platnosti a v den, kdy platnost končí; po vypršení se Rodinka ozve jednou týdně. Předstihy si můžete upravit a připomínky respektují tiché hodiny."), ("Mějte přehled o stavu", "Doklady jsou rozdělené podle toho, čemu brzy končí platnost, co už prošlo a co je v pořádku.")),
            "answers_title": "Časté otázky o dokladech a připomínkách",
            "answers": (("Kdy má připomínka na končící doklad přijít?", "U cestovního pasu nebo občanského průkazu se vyplatí vědět o blížícím se konci platnosti několik měsíců dopředu — vyřízení má svou lhůtu a před prázdninami bývají fronty delší. Rodinka proto upozorňuje s předstihem, ne až v posledním týdnu."), ("Vidí doklady i děti?", "Ne. Doklady jsou v Rodince dostupné jen dospělým členům rodiny. Dítě se na tuto část aplikace nedostane."), ("Musím do Rodinky nahrávat sken dokladu?", "Ne. K hlídání platnosti stačí název, majitel a datum — sken není podmínkou. Rodinka je postavená na tom, aby vám připomněla termín, ne aby nahradila místo, kde doklady fyzicky máte.")),
            "card": "Pasy, občanky a další doklady s datem platnosti a včasnou připomínkou.",
            "cta_title": "Ať vás končící pas nepřekvapí před odletem.",
            "cta_text": "Přidejte do Rodinky první doklad s datem platnosti a nechte připomenutí na aplikaci.",
        },
        "trips": {
            "title": "Plánování rodinných výletů a dovolených | Rodinka",
            "description": "Ukládejte tipy na výlety s dětmi, složte z nich plán cesty a nechte rodinu hlasovat. Vybraný tip se propíše do kalendáře a z výletu bude vzpomínka.",
            "og_title": "Rodinné výlety, o kterých rozhoduje celá rodina",
            "og_description": "Zásobník tipů, plán cesty, hlasování a kalendář — od prvního nápadu po společnou vzpomínku.",
            "og_alt": "Plánování rodinných výletů a hlasování o tipech v aplikaci Rodinka",
            "eyebrow": "VÝLETY A DOVOLENÉ",
            "h1": "Rodinné výlety od prvního nápadu po společnou vzpomínku",
            "lead": "Tip na hrad přišel v chatu, rozhledna je v záložkách jednoho rodiče a na zoo se čeká, „až bude čas“. Rodinka dává nápadům na výlety jedno místo, ze kterého se dá opravdu vyrazit — a o cíli rozhoduje celá rodina.",
            "problem_title": "Nápadů je dost. Chybí místo, kde vydrží do víkendu",
            "problem": ("Tipy na výlety přicházejí nahodile: odkaz od kamarádky, článek, doporučení u školní brány. Když pak přijde volná sobota, nikdo si nevzpomene, kam se vlastně chtěli podívat, a rozhodování začíná znovu od nuly.", "Rodinný výlet navíc není rozhodnutí jednoho člověka. Děti chtějí do zoo, jeden rodič na hrad a druhý potřebuje vědět, jestli se to stihne za den. Společný zásobník tipů a jednoduché hlasování udělají z debaty v autě domluvu předem."),
            "scenarios": (("Tip z odkazu", "Někdo pošle odkaz na zajímavé místo. Vložíte ho do Rodinky a tip má název, náhled i místo na mapě."), ("Volný víkend", "Z několika tipů složíte plán cesty s orientačním termínem a rodina hlasuje, co se komu líbí."), ("Po návratu", "Klepnete na Byli jsme a z výletu uděláte rodinnou vzpomínku s fotkou a datem.")),
            "help_title": "Jak Rodinka pomáhá s rodinnými výlety",
            "help_intro": "Tipy a plány cest jsou jedno místo pro celou rodinu. Všichni je vidí a reagují na ně, plánování a zápis do kalendáře zůstávají na dospělých.",
            "steps": (("Ukládejte tipy průběžně", "Výlet nebo dovolená s odkazem, místem a krátkým popisem. Zásobník nápadů si prohlédnete v kartách nebo na mapě, a když se nemůžete rozhodnout, Rodinka vybere náhodný tip."), ("Složte plán cesty", "Plán má název, orientační termín, oblast a vybrané tipy. Jeden tip může patřit do více plánů a aktivní plán si připnete na obrazovku Dnes."), ("Nechte rodinu hlasovat", "U každého tipu v plánu dá každý svůj hlas: líbí se, neutrální, nelíbí se. Dospělý pak vybraný tip jedním krokem převede na událost v rodinném kalendáři."), ("Uchovejte, co jste zažili", "Po výletu označíte Byli jsme a Rodinka nabídne uložit ho jako rodinnou vzpomínku — s názvem, datem i místem už předvyplněnými.")),
            "answers_title": "Časté otázky k plánování rodinných výletů",
            "answers": (("Jak vybrat výlet, se kterým budou spokojení všichni?", "Sepište několik tipů předem a nechte každého hlasovat. Když rozhodnutí nestojí na jednom člověku, výlet má větší šanci bavit děti i dospělé — a debata se nepřesune až do auta."), ("Kam ukládat tipy na výlety s dětmi?", "Na jedno místo, které vidí celá rodina. V Rodince stačí vložit odkaz a tip se uloží s náhledem, takže nápady nezapadnou v chatu ani v záložkách jednoho telefonu."), ("Řeší Rodinka podrobný itinerář, rezervace nebo dopravu?", "Ne. Plán cesty je záměrně lehký: termín, oblast, tipy a hlasování. Hodinový program, rezervace ani jízdenky neřeší — vybraný tip se ale propíše do rodinného kalendáře jako běžná událost."), ("Můžou hlasovat i děti?", "Ano. Tipy a plány vidí celá rodina a každý člen s vlastním přihlášením může u tipu v plánu hlasovat a reagovat. Zakládání, úpravy a zápis do kalendáře zůstávají na dospělých."), ("Jak nezapomenout, co s sebou?", "V Rodince Pro si balicí seznam uložíte jako Rodinný scénář, třeba z připravených základů Na výlet nebo Víkend pryč. Před cestou z něj vytvoříte přípravu, připnete ji ke konkrétní události a dospělí ji společně odškrtávají, uložený seznam i bez připojení. U položky jde určit, pro koho je a kdo ji připraví.")),
            "card": "Zásobník tipů, plán cesty a hlasování celé rodiny — od nápadu po vzpomínku.",
            "cta_title": "Uložte první tip, kam se chcete podívat.",
            "cta_text": "Otevřete v Rodince Tipy na výlety a dovolené a vložte odkaz na místo, kam byste rádi vyrazili.",
        },
        "circle": {
            "title": "Rodina napříč generacemi: prarodiče a pomocníci | Rodinka",
            "description": "Prarodiče a další blízcí mohou doprovody potvrdit odkazem nebo ze svého kalendáře v Rodince. Údaje jednotlivých rodin zůstávají oddělené.",
            "og_title": "Domluvte vyzvednutí s prarodiči i dalšími blízkými",
            "og_description": "Rodinka propojí generace, aniž byste museli sdílet celý rodinný život. Každý vidí jen to, co se ho týká.",
            "og_alt": "Rodinka – rodinný plánovač pro rodiče, děti, prarodiče i pomocníky",
            "eyebrow": "RODINA NAPŘÍČ GENERACEMI",
            "h1": "Rodina napříč generacemi. Každý vidí, co se ho týká.",
            "lead": "Ve středu vyzvedává babička, ve čtvrtek veze Emu na trénink děda. Dospělé děti můžou mít vlastní domácnost a pořád zůstat v Rodince rodičů. Každý vidí jen to, co se ho týká.",
            "problem_title": "Pomoc od blízkých se pořád domlouvá telefonem",
            "problem": ("Kalendář máte sdílený s partnerem, ale babička se o změně dozví z telefonátu a chůva ze zprávy, která zapadne. Když rodič odchází z práce, často neví, jestli vyzvednutí opravdu platí.", "Dát prarodičům celý rodinný kalendář ale také není řešení. Mají vlastní domácnost a vlastní program, nechtějí procházet vaše nákupy a vy nechcete sdílet všechno. Potřebují vidět své doprovody tam, kde plánují svůj den, a říct, jestli půjdou."),
            "scenarios": (
                ("Úterní plavání s babičkou", "Babička má vlastní Rodinku. Plavání vnučky se jí ukáže v jejím kalendáři a odpoví přímo tam. Děda ani nikdo další z její rodiny ho nevidí."),
                ("Chůva na celý měsíc", "Chůva se přihlásí jako pomocnice a v Moje pomoc vidí všechny své doprovody pohromadě. Jména dětí uvidí, jen pokud to povolíte."),
                ("Dvě rodiny, jedno přihlášení", "Dospělé dítě má vlastní domácnost a zůstává i v rodině rodičů. Mezi oběma Rodinkami přepne jedním klepnutím, jejich údaje se nemíchají."),
            ),
            "help_title": "Jak Rodinka propojuje generace",
            "help_intro": "Pět možností, které můžete používat jednotlivě. Žádná z nich nikomu nedá přístup k celé rodině, dokud ho sami nepozvete jako člena.",
            "steps": (
                ("Potvrzení doprovodu odkazem", "U termínu, kam jde s dětmi někdo mimo rodinu, vytvoříte odkaz a pošlete ho zprávou, jak jste zvyklí. Příjemce uvidí název, čas, místo, vaše pokyny a jména dětí, pokud je povolíte. Odpoví „Potvrzuji, půjdu“, nebo „Nemůžu“, klidně s krátkým vzkazem, a vy odpověď uvidíte u termínu. Účet v Rodince k tomu nepotřebuje."),
                ("Pomocníci s vlastním přihlášením", "Kdo vám pomáhá pravidelně, může mít vlastní účet. Pozvete ho na jeho e-mail a v Moje pomoc pak uvidí jen termíny, na které ho vyberete jako doprovod — název, čas a místo — a u každého odpoví, jestli půjde. Jména dětí uvidí, jen když to povolíte. Přístup můžete časově omezit nebo kdykoli odebrat."),
                ("Pomoc z vlastní Rodinky", "Babička nebo děda, kteří mají vlastní Rodinku, si doprovody pro vaši rodinu zobrazí ve svém kalendáři a na obrazovce Dnes. Vidí je jen oni, ne zbytek jejich rodiny. Událost zůstává ve vaší rodině: když změníte čas nebo místo, změna se jim ukáže a požádá je o nové potvrzení."),
                ("Jeden účet ve více rodinách", "Účet může patřit do více rodin — třeba do vaší domácnosti a do rodiny vašich rodičů. V každé má člověk tu roli, kterou v ní skutečně má, každá rodina má své údaje i nastavení a mezi rodinami přepnete v záhlaví aplikace."),
                ("Předání profilu dítěti", "Když dítě začne používat vlastní e-mail a heslo, předáte mu jeho profil. Vzpomínky, milníky, úkoly i kapesné zůstanou a heslo, které jste znali vy, přestane platit. Profil zůstává dětský se stejnými pravidly jako dosud."),
            ),
            "answers_title": "Časté otázky o rodině napříč generacemi",
            "answers": (
                ("Jde potvrdit doprovod bez účtu?", "Ano. K potvrzení jednoho termínu stačí odkaz, který pošlete třeba babičce nebo dědovi. Kdo pomáhá pravidelně, může přijmout pozvánku vlastním účtem v Rodince a mít všechny své doprovody na jednom místě."),
                ("Jdou doprovody zobrazit ve vlastním kalendáři?", "Ano. Kdo má vlastní Rodinku a je v ní dospělým členem, může si po přijetí pozvánky v sekci Moje pomoc vybrat kalendář, nebo doprovody v kalendáři vůbec nezobrazovat. Nastavení jde kdykoli změnit. Doprovody tam vidí jen ten, koho se týkají. Kdo vlastní Rodinku nemá, najde je v sekci Moje pomoc."),
                ("Co pomocník uvidí?", "Jen termíny, na které ho vyberete jako doprovod: název, datum a čas, místo a stav potvrzení, z minulosti nejvýš za posledních 31 dní. Jména dětí, které doprovází, jen pokud to povolíte. Kalendář rodiny, poznámky k aktivitě, úkoly, nákupy, zprávy ani doklady neuvidí. Když mu přístup odeberete, termíny mu zmizí."),
                ("Co když termín změníme?", "Událost patří jen vaší rodině a pomocník ji nemůže upravit. Když změníte čas nebo místo, změna se mu ukáže a jeho dřívější potvrzení se vrátí do stavu „čeká“ — u termínu pak vidíte „Čeká na opětovné potvrzení“. Zrušení termínu nebo výběr jiného doprovodu se mu také promítne."),
                ("Dozví se o sobě rodiny navzájem?", "Ne. Pozvánka propojí konkrétního člověka s vaší rodinou, ne dvě rodiny navzájem. Uvidíte e-mail účtu, který pozvánku přijal, a odpovědi na doprovody. Nezjistíte, jestli má pozvaný člověk vlastní Rodinku ani kde si doprovody zobrazuje. Zbytek jeho rodiny o vaší rodině nic neuvidí."),
                ("Jak pomoc skončí?", "Přístup můžete kdykoli odebrat, nebo mu už při pozvání nastavit platnost. Pomocník může sám zvolit Ukončit pomoc a vy se to dozvíte. Ukončený přístup se sám neobnoví — znovu pomáhat lze jen na novou pozvánku."),
                ("Kdo uvidí odkaz s pozvánkou k doprovodu?", "Kdokoli, komu ho pošlete, proto ho posílejte jen tomu, koho se týká. Stránka ukáže název, datum a čas, místo s adresou, jména vás obou a vaše pokyny; jména dětí jen tehdy, když to povolíte. Odkaz platí nejdéle týden po termínu a můžete ho kdykoli zrušit."),
                ("Mohu být součástí více rodin?", "Ano. Jeden účet může patřit do více rodin. V jedné můžete být rodičem, ve druhé třeba dítětem nebo dalším dospělým. Informace rodin se nemíchají a mezi rodinami přepnete v záhlaví. Upozornění na jednom zařízení zatím dostáváte z rodiny, pro kterou jste je zapnuli."),
                ("Co se stane, když dítě začne používat vlastní účet?", "Předáte mu profil odkazem, který funguje jen s jeho potvrzeným e-mailem. Celá historie zůstane u stejného profilu a dětské přihlášení, které jste spravovali, přestane fungovat. Profil se tím nemění na dospělý: v rodině platí stejná pravidla jako dosud a rodiče vidí totéž co předtím. Samostatnější režim pro dospělé děti Rodinka zatím nemá."),
                ("Je to součást Rodinky Pro?", "Ne. Potvrzení doprovodu, pomocníci, doprovody ve vlastním kalendáři, více rodin i předání profilu fungují i bez Rodinky Pro."),
            ),
            "card": "Prarodiče a další blízcí vidí jen termíny, které se jich týkají, i ve své vlastní Rodince.",
            "cta_title": "Domluvte první doprovod.",
            "cta_text": "Otevřete v Rodince termín, kam s dětmi půjde někdo mimo domácnost, a vyberte ho jako doprovod. Pošlete mu odkaz k potvrzení, nebo ho pozvěte jako pomocníka.",
        },
    },
    "sk": {},
    "en": {},
}


# Slovak and English pages intentionally use native, independently written copy.
TOPICS["sk"] = {
    "planner": {
        "title": "Rodinný plánovač pre pokojnejšiu domácnosť | Rodinka",
        "description": "Rodinný plánovač spojí kalendár, úlohy, nákupy a jedlá do jedného prehľadu. Rozdeľte si domáce plánovanie bez ďalšieho chaosu.",
        "og_title": "Rodinný plánovač, ktorý nie je ďalším domácim projektom",
        "og_description": "Spoločný prehľad termínov, povinností, nákupov a jedál, aby organizovanie neležalo na jednom človeku.",
        "og_alt": "Rodinka ako spoločný rodinný plánovač pre každodennú domácnosť",
        "eyebrow": "SPOLOČNÝ RODINNÝ PREHĽAD", "h1": "Rodinný plánovač pre veci, ktoré doma riešite každý deň",
        "lead": "Krúžky, vyzdvihovanie, nákupy, večere aj úlohy sa ľahko rozdelia medzi kalendár, správy a papierik na chladničke. Rodinný plánovač dá celej domácnosti jedno miesto, kam sa môže pozrieť.",
        "problem_title": "Rodinné plánovanie nemá byť prácou jedného človeka",
        "problem": ("V mnohých domácnostiach drží termíny a povinnosti v hlave jeden rodič. Ostatní sa pýtajú, čo treba vybaviť, a odpoveď sa znovu hľadá v správach. Informácie jednoducho nemajú spoločný domov.", "Dobrý plánovač nepridáva administratívu. Za pár sekúnd má ukázať, kto dnes vyzdvihne dieťa, kedy začína krúžok, čo treba kúpiť a čo bude tento týždeň na večeru."),
        "scenarios": (("Ráno bez pátrania", "Pred odchodom každý vidí dnešné termíny, sprievod aj dôležité domáce úlohy."), ("Zmena sa nestratí", "Keď sa tréning posunie alebo niekto pridá nákup, zmena je v spoločnom prehľade."), ("Menej mentálnej záťaže", "Plán nemusí strážiť jediný človek. Rodina si zdieľa informácie aj zodpovednosť.")),
        "help_title": "Ako Rodinka pomáha organizovať rodinu", "help_intro": "Začnite jednou oblasťou a ďalšie pridajte až vtedy, keď dávajú zmysel. Všetky zostanú prepojené v jednom rodinnom priestore.",
        "steps": (("Zdieľajte rovnaký plán", "Rodinný kalendár ukazuje spoločné aj osobné udalosti a pomáha ujasniť, kto má čo na starosti."), ("Rozdeľte konkrétne povinnosti", "Úloha dostane človeka a termín, takže z neurčitého „mali by sme“ vznikne zrozumiteľná dohoda."), ("Majte chod domácnosti poruke", "Nákupný zoznam a plán jedál doplnia termíny o praktické veci, ktoré sa riešia každý týždeň.")),
        "answers_title": "Časté otázky o rodinnom plánovaní",
        "answers": (("Čo má vedieť dobrý rodinný plánovač?", "Najmä rýchlo ukázať spoločný kalendár, rozdelené úlohy a praktické zoznamy. Ovládanie má byť dosť jednoduché pre všetkých dospelých v domácnosti a podľa veku aj pre deti."), ("Ako začať, keď rodina nechce ďalšiu aplikáciu?", "Vyberte jednu opakovanú ťažkosť, napríklad krúžky alebo nákup. Keď spoločný prehľad ušetrí niekoľko otázok, pridajte ďalšiu oblasť."), ("Ako obmedziť rodinné dohadovanie cez chat?", "V chate sa rozprávajte, no termíny, úlohy a nákupné položky ukladajte na spoločné miesto. Dôležitá informácia tak nezapadne medzi ostatné správy."), ("Ako zapojiť starých rodičov a ďalších blízkych do plánu?", "Nemusia vidieť celý plán. K termínu, kam idú s deťmi, im pošlete odkaz na potvrdenie, alebo ich pozvete ako pomocníkov. Potom uvidia len svoje sprievody a nič ďalšie z rodiny. Ak majú vlastnú Rodinku, môžu ich mať aj vo svojom kalendári."), ("Pomôže Rodinka naplánovať celý týždeň dopredu?", "S Rodinkou Pro áno. Rodinný týždeň ukáže na jednom mieste, čo treba v týždni doriešiť: sprievody bez priradeného dospelého, prípravy na akcie, úlohy, termíny platieb a na želanie aj nenaplánované večere. Sám nič nevytvára, len vás nasmeruje tam, kde sa vec rieši. Na situácie, ktoré sa opakujú — víkend preč, výlet alebo oslava — si uložíte Rodinný scenár a z neho zakaždým vytvoríte novú prípravu, ktorú dospelí spoločne odškrtávajú.")),
        "card": "Jeden prehľad pre termíny, domáce povinnosti, nákupy aj jedlá.", "cta_title": "Začnite tým, čo doma riešite najčastejšie.", "cta_text": "Vytvorte Rodinku a pridajte prvý termín, úlohu alebo nákupnú položku. Zvyšok môže prísť postupne.",
    },
    "calendar": {
        "title": "Rodinný kalendár pre rodičov aj deti | Rodinka", "description": "Zdieľaný rodinný kalendár na krúžky, školu, lekára aj vyzdvihovanie. Všetci vidia, čo sa deje a kto má čo zariadiť.",
        "og_title": "Rodinný kalendár bez otázok „kto vyzdvihne deti?“", "og_description": "Majte školu, krúžky, lekára, návštevy aj sprievod v jednom kalendári pre celú domácnosť.", "og_alt": "Zdieľaný rodinný kalendár Rodinka s termínmi a sprievodom",
        "eyebrow": "TERMÍNY PRE CELÚ DOMÁCNOSŤ", "h1": "Zdieľaný rodinný kalendár, v ktorom je jasno", "lead": "Kedy je besiedka, kto vezie na plávanie a či sobotná návšteva stále platí? Rodinný kalendár drží termíny aj dohodnutý sprievod pokope, aby sa každý mohol pozrieť sám.",
        "problem_title": "Samotný termín často nestačí", "problem": ("Rodinný program nie je iba zoznam hodín. Pri detských aktivitách treba vedieť aj to, koho sa udalosť týka, kam sa ide a ktorý dospelý zabezpečí cestu. Ak časť informácie zostane v chate, kalendár nepomôže naplno.", "Spoločný kalendár má byť rýchly pri rannej kontrole aj plánovaní týždňa. Pravidelné krúžky zapíšete raz, jednorazovú zmenu uvidia všetci a rodina nemusí udržiavať viac verzií plánu."),
        "scenarios": (("Krúžky detí", "Plávanie, hudobná aj tréning majú čas, miesto, dieťa a dohodnutý sprievod."), ("Škola a lekári", "Rodičovské združenia, preventívne prehliadky a voľné dni nezostanú iba v e-maile jedného rodiča."), ("Víkendy a návštevy", "Rodinné oslavy či víkend u starých rodičov sú viditeľné skôr, než niekto naplánuje ďalšiu akciu.")),
        "help_title": "Ako funguje zdieľaný rodinný kalendár v Rodinke", "help_intro": "Udalosti zapisujete do jedného rodinného priestoru. Každý dospelý pracuje s aktuálnym plánom a nemusí čakať na novú snímku obrazovky.",
        "steps": (("Pridajte udalosť", "Zapíšte čas, miesto a člena rodiny, ktorého sa týka. Pri pravidelnom krúžku nastavte opakovanie."), ("Oddeľte, koho sa to týka, od toho, kto to zabezpečí", "Pri udalosti je zvlášť vidieť účastníka — napríklad dieťa, ktoré ide na plávanie — a zvlášť dospelého, ktorý ho tam odvezie. Sú to dve rôzne informácie a Rodinka ich nezlučuje do jednej."), ("Kontrolujte spoločný týždeň", "Prepnete si mesiac, týždeň alebo agendu podľa naliehavosti. Pri plánovaní vlastného programu všetci dospelí vidia rovnaké rodinné záväzky."), ("Nechajte dôležité dni prísť samy", "Narodeniny členov rodiny, výročia aj vlastné dni sa v kalendári zobrazujú ako tichá vrstva, ktorá neblokuje čas. Na tie dôležité vám Rodinka môže pripomenúť s predstihom.")),
        "answers_title": "Čo ľudia hľadajú pri rodinnom kalendári", "answers": (("Ako zdieľať rodinný kalendár medzi rodičmi?", "Vytvorte spoločný rodinný priestor a pozvite druhého dospelého. Udalosti zapisujte tam a pri aktivitách doplňte aj dohodnutý sprievod."), ("Ako zorganizovať krúžky detí?", "Pri každom krúžku evidujte deň, čas, miesto, dieťa a sprievod. Pravidelné termíny nastavte ako opakované a výnimky upravujte samostatne."), ("Čo keď jeden týždeň vezie dieťa niekto iný?", "Zmeníte sprievod len pri tom jednom termíne. Opakovaná aktivita zostane nedotknutá, takže kvôli jednej výnimke nemusíte rozbíjať celú sériu ani ju zakladať nanovo."), ("Patria do rodinného kalendára aj úlohy?", "Udalosť hovorí, kedy sa niečo deje. Prípravu, napríklad kúpiť darček alebo odovzdať prihlášku, veďte ako úlohu s termínom a zodpovednou osobou."), ("Upozorní kalendár na kolíziu?", "Áno, keď by jeden člen rodiny mal dva záväzky v rovnakom čase — napríklad krúžok a lekára. Dve deti na dvoch krúžkoch naraz kolízia nie sú, ak každé vezie niekto iný. Upozornenie nikdy nebráni uloženiu."), ("Dá sa potvrdiť sprievod bez účtu?", "Áno. Na potvrdenie jedného termínu stačí odkaz, ktorý pošlete napríklad starej mame alebo starému otcovi. Kto pomáha pravidelne, môže prijať pozvánku vlastným účtom v Rodinke a mať všetky svoje sprievody na jednom mieste."), ("Dajú sa sprievody zobraziť vo vlastnom kalendári?", "Áno. Kto má vlastnú Rodinku a je v nej dospelým členom, môže si po prijatí pozvánky v časti Moja pomoc vybrať kalendár alebo sprievody v kalendári vôbec nezobrazovať. Nastavenie sa dá kedykoľvek zmeniť. Sprievody vidí iba ten, koho sa týkajú. Kto vlastnú Rodinku nemá, nájde ich v časti Moja pomoc.")),
        "card": "Krúžky, škola, návštevy a vyzdvihovanie v spoločnom kalendári.", "cta_title": "Nech sa na plán nemusí nikto znovu pýtať.", "cta_text": "Pridajte do Rodinky prvú udalosť a dohodnite rovno aj to, kto ju zabezpečí.",
    },
    "shopping": {
        "title": "Zdieľaný nákupný zoznam pre celú rodinu | Rodinka", "description": "Spoločný nákupný zoznam, ktorý môže rodina priebežne dopĺňať a v obchode odškrtávať. Bez papierikov a položiek stratených v chate.",
        "og_title": "Spoločný nákupný zoznam, ktorý máte vždy poruke", "og_description": "Pridávajte, čo doma dochádza, a nakupujte z rovnakého aktuálneho zoznamu.", "og_alt": "Zdieľaný rodinný nákupný zoznam v aplikácii Rodinka",
        "eyebrow": "NÁKUPY BEZ ZABUDNUTÝCH SPRÁV", "h1": "Zdieľaný nákupný zoznam, do ktorého môže pridať každý", "lead": "Mlieko sa minulo ráno, pečivo niekto napísal do chatu a zoznam na chladničke zostal doma. Spoločný nákupný zoznam zachytí položku vtedy, keď si na ňu niekto spomenie — a v obchode zostáva aktuálny.",
        "problem_title": "Najväčším problémom nákupu býva zber informácií", "problem": ("Samotné nakupovanie je jednoduché. Ťažšie je zistiť, čo naozaj chýba, či to už niekto pridal a kto sa dnes dostane do obchodu. Papierik funguje iba doma a správa v chate rýchlo zapadne.", "Keď má domácnosť jeden zoznam, nezáleží na tom, kto napokon nakúpi. Položky môže pridávať každý, hotové veci sa odškrtnú a zvyšok zostane na neskôr."),
        "scenarios": (("Niečo sa práve minulo", "Posledné mlieko alebo prací gél sa zapíšu hneď, nie až pri spomínaní pred obchodom."), ("V obchode bez signálu", "Zoznam funguje, aj keď telefón nechytá signál. Odškrtnuté položky sa dorovnajú, len čo sa pripojenie vráti."), ("Nakupuje niekto iný", "Partner cestou z práce otvorí rovnaký zoznam a nemusí žiadať ďalšiu správu.")),
        "help_title": "Ako mať spoločný nákupný zoznam v Rodinke", "help_intro": "Zoznam je súčasťou rodinného priestoru, preto ho pozvaní členovia domácnosti vidia v mobile aj počítači.",
        "steps": (("Pridávajte priebežne — písaním aj hlasom", "Položku zapíšte vo chvíli, keď doma dochádza. Na podporovaných zariadeniach nemusíte písať: povedzte, čo chýba, a Rodinka z toho pripraví položky, ktoré pred pridaním ešte uvidíte a môžete upraviť."), ("Nakupujte z rovnakej verzie, aj bez signálu", "V obchode položky odškrtávajte. Ostatní vidia, čo je hotové, a nepridajú tú istú vec druhýkrát. Zoznam funguje aj offline a zmeny sa dorovnajú po návrate pripojenia."), ("Prepojte nákup s jedlom", "Pri plánovaní večerí doplňte potrebné suroviny, aby týždenný plán nezostal iba želaním.")),
        "answers_title": "Praktické otázky k spoločnému nákupu", "answers": (("Ako zdieľať nákupný zoznam s partnerom?", "Používajte jeden zoznam v spoločnom rodinnom priestore. Obaja doň môžete pridávať aj odškrtávať, takže netreba posielať novú verziu."), ("Je lepší zoznam v aplikácii alebo na papieri?", "Papier je rýchly pri chladničke. Zdieľaný zoznam je však dostupný mimo domu a aktualizuje ho viac ľudí, čo pomáha, keď sa v nákupoch striedate."), ("Dá sa nákupný zoznam nadiktovať?", "Na podporovaných zariadeniach áno. Poviete, čo chýba, Rodinka z toho pripraví jednotlivé položky a ukáže ich na potvrdenie — až potom sa pridajú do zoznamu. Rozpoznané položky môžete pred pridaním upraviť alebo zmazať a nahrávka ani prepis sa nikam neukladajú."), ("Funguje zoznam aj bez signálu?", "Áno. Nákupný zoznam je navrhnutý tak, aby sa dal používať offline: v obchode pridávate aj odškrtávate položky ďalej a zmeny sa dorovnajú, len čo sa telefón pripojí."), ("Vie Rodinka navrhnúť, čo kúpiť?", "S Rodinkou Pro áno. Akcia Navrhnúť nákup prejde, čo ste za posledných 30 dní kúpili aspoň dvakrát, a ponúkne veci, ktoré by sa podľa vášho rytmu mohli znova hodiť. Čo už na zozname je alebo ste kúpili nedávno, vynechá. Nič sa nepridá, kým návrh nepotvrdíte, a množstvo môžete predtým upraviť.")),
        "card": "Jeden aktuálny zoznam doma aj v obchode, ktorý dopĺňa celá rodina.", "cta_title": "Ďalší nákup nemusí začať hľadaním správ.", "cta_text": "Otvorte v Rodinke spoločný zoznam a pridajte prvú vec, ktorá doma práve dochádza.",
    },
    "chores": {
        "title": "Úlohy pre rodinu a domáce povinnosti | Rodinka", "description": "Rozdeľte domáce úlohy medzi členov rodiny, pridajte termín a majte jasno, kto čo zariadi. Prakticky pre rodičov aj deti.",
        "og_title": "Domáce povinnosti bez nekonečného pripomínania", "og_description": "Konkrétne rodinné úlohy, jasná zodpovednosť a prehľad o tom, čo je hotové.", "og_alt": "Úlohy pre rodinu a rozdelené domáce povinnosti v Rodinke",
        "eyebrow": "KTO ČO DOMA ZARIADI", "h1": "Úlohy pre rodinu, ktoré nenosí v hlave iba jeden rodič", "lead": "Objednať dieťa k zubárovi, vrátiť knihy, vyniesť kôš alebo pripraviť veci na výlet. Keď má úloha konkrétneho človeka a termín, domácnosť sa nemusí spoliehať na opakované pripomínanie.",
        "problem_title": "„Musíme to urobiť“ ešte nie je rozdelená úloha", "problem": ("Domáce práce si často všimneme až vtedy, keď nie sú hotové. Ešte menej viditeľné sú organizačné povinnosti: sledovať prihlášku do tábora, kúpiť darček či zavolať opravárovi. Ak ich drží jeden človek, nesie aj väčšinu mentálnej záťaže.", "Rodinné úlohy nemajú merať výkon domácnosti. Ide o jednoduchú dohodu: čo treba urobiť, kto to prevezme a dokedy. Hotovú vec potom netreba kontrolovať v chate."),
        "scenarios": (("Drobné denné povinnosti", "Kôš, riad alebo príprava školskej tašky môžu mať jednoduché a zrozumiteľné zadanie."), ("Neviditeľná organizácia", "Telefonát lekárovi, platba za krúžok alebo nákup darčeka dostanú človeka aj termín."), ("Úlohy pre deti", "Dieťa môže mať vlastné prihlásenie a v ňom len svoje úlohy. K úlohe sa dá pridať odmena alebo vreckové a splnenie potvrdí dospelý.")),
        "help_title": "Ako rozdeliť domáce úlohy medzi členov rodiny", "help_intro": "Rodinka pomáha premeniť neurčité povinnosti na malé konkrétne kroky, ktoré vidno v spoločnom prehľade.",
        "steps": (("Pomenujte výsledok", "Namiesto „riešiť školu“ napíšte „odoslať prihlášku na výlet“. Každý vie, čo znamená hotovo."), ("Priraďte človeka a termín", "Úloha nemá zostať spoločná dovtedy, kým ju urobí ten najvšímavejší. Zodpovednosť si dohodnite rovno."), ("Opakujte, čo sa opakuje", "Vyniesť kôš každý utorok nastavíte raz. Jednorazová poznámka bez termínu aj pravidelná povinnosť sú pritom rovnaký typ úlohy."), ("Nechajte hotové veci odísť z hlavy", "Splnenie vidia ostatní. Pri úlohách s odmenou ho dospelý potvrdí a suma sa dieťaťu pripíše.")),
        "answers_title": "Otázky k domácim úlohám a povinnostiam", "answers": (("Ako rozdeliť domáce práce spravodlivo?", "Nezačínajte iba viditeľným upratovaním. Spíšte aj plánovanie, telefonáty a sledovanie termínov. Rozdelenie potom posudzujte podľa času a záťaže."), ("Ako zadávať úlohy deťom?", "Úloha má zodpovedať veku, byť konkrétna a mať dosiahnuteľný termín. Cieľom je návyk a zapojenie, nie dokonalosť."), ("Ako pripomínať úlohy bez hádok?", "Dohodnite zodpovednosť a zapíšte ju na spoločné miesto. Obaja rodičia sa tak môžu oprieť o rovnakú dohodu, nie o pamäť jedného z nich."), ("Ako fungujú odmeny a vreckové za úlohy?", "K úlohe môžete pridať odmenu a vyžadovať schválenie dospelým. Dieťa úlohu odškrtne, rodič potvrdí splnenie a suma sa pripíše. Pravidelné vreckové môže byť podmienené tým, že sú dohodnuté úlohy hotové."), ("Dá sa rýchla úloha nadiktovať?", "Na podporovaných zariadeniach áno — priamo na obrazovke Dnes. Poviete, čo treba spraviť, Rodinka z toho pripraví návrhy úloh a ukáže ich na úpravu. Nič nevznikne skôr, než potvrdíte.")),
        "card": "Konkrétne povinnosti, jasný človek a termín pre rodičov aj deti.", "cta_title": "Rozdeľte prvú úlohu skôr, než sa stratí v hlave.", "cta_text": "Pridajte do Rodinky jednu konkrétnu povinnosť a dohodnite sa, kto ju prevezme.",
    },
    "meals": {
        "title": "Plánovanie jedál na týždeň pre rodinu | Rodinka", "description": "Naplánujte rodinné jedlá na celý týždeň, obmedzte každodenné rozhodovanie a pridajte suroviny do spoločného nákupného zoznamu.",
        "og_title": "Týždenný plán jedál bez každodennej otázky „čo variť?“", "og_description": "Praktický plán jedál pre rodinu, ktorý nadväzuje na spoločný nákupný zoznam.", "og_alt": "Týždenné plánovanie rodinných jedál v aplikácii Rodinka",
        "eyebrow": "MENEJ ROZHODOVANIA OKOLO VEČERE", "h1": "Plánovanie jedál na týždeň, ktoré počíta so skutočným životom", "lead": "Niektoré dni je čas variť, inokedy sa rodina vracia neskoro z krúžkov. Týždenný plán jedál nemusí byť dokonalý jedálny lístok — stačí, keď vopred vyrieši pár večerov a uľahčí nákup.",
        "problem_title": "Najťažšie často nie je varenie, ale rozhodovanie", "problem": ("Otázka „čo bude na večeru?“ prichádza zvyčajne vtedy, keď je hlad a málo času. Bez rámcového plánu sa častejšie nakupuje narýchlo, niektoré suroviny chýbajú a iné sa nestihnú využiť.", "Rodinný plán má rešpektovať rytmus týždňa. Po náročnom popoludní môže počítať s rýchlym jedlom, vo voľnejší deň s dlhším varením. Zmena plánu nie je zlyhanie, iba aktualizácia spoločného prehľadu."),
        "scenarios": (("Deň plný krúžkov", "Na večer sa naplánuje rýchle jedlo, ktoré po návrate domov nevyžaduje dlhú prípravu."), ("Spoločné víkendové varenie", "Rodina vopred vidí, kedy je priestor na obľúbené jedlo alebo varenie s deťmi."), ("Nákup bez hádania", "Z plánovaných jedál vzniknú konkrétne suroviny v spoločnom nákupnom zozname.")),
        "help_title": "Ako plánovať jedlo na celý týždeň v Rodinke", "help_intro": "Nejde o podrobný diétny program. Rodinka spája jednoduchú predstavu o jedlách s tým, čo treba nakúpiť.",
        "steps": (("Pozrite si rodinný kalendár", "Najskôr zvážte, ktoré dni sú dlhé a kedy bude niekto doma skôr. Plán potom vychádza zo skutočného času."), ("Vyberte niekoľko istých jedál", "Nemusíte vyplniť každý chod. Jedlá, ktoré bežne varíte, si uložte do knižnice a nabudúce ich vyberiete jedným klepnutím."), ("Nechajte rodinu rozhodnúť", "Keď sa doma neviete zhodnúť, vypíšte pár možností a nechajte o víkendovom obede hlasovať. Hlasovať môžu aj deti."), ("Pošlite suroviny do nákupu", "Pri naplánovanom jedle prenesiete potrebné suroviny do zdieľaného nákupného zoznamu jedným krokom, takže sa neprepisujú ručne.")),
        "answers_title": "Časté otázky k plánovaniu rodinného jedla", "answers": (("Ako plánovať jedlo na celý týždeň?", "Začnite rodinným programom a hlavné jedlá vyberte podľa času na prípravu. Jeden voľný večer pomôže využiť zvyšky alebo reagovať na zmenu."), ("Ako zapojiť rodinu do výberu jedál?", "V Rodinke môžete otvoriť hlasovanie o jedle: vypíšete možnosti a každý člen rodiny vrátane detí dá svoj hlas. Rozhodnutie tak nie je na jednom človeku a plán má väčšiu šancu fungovať."), ("Ako prepojiť jedálny lístok s nákupným zoznamom?", "Pri každom plánovanom jedle prejdite hlavné suroviny a chýbajúce pridajte do spoločného zoznamu. Pred nákupom ešte skontrolujte zásoby."), ("Môže Rodinka navrhnúť jedálniček na týždeň?", "S Rodinkou Pro áno. Navrhnúť jedálniček vyplní prázdne miesta v týždni jedlami z vašej rodinnej knižnice — s dôrazom na pestrosť, obľúbené alebo rýchle jedlá — a stráži, aby sa jedlá neopakovali príliš skoro. Každé miesto môžete vymeniť alebo odobrať. Uložený návrh je zatiaľ len návrh; do kalendára sa jedlo dostane, až keď ho potvrdíte. Nové recepty ani diétne odporúčania Rodinka nevymýšľa.")),
        "card": "Jednoduchý plán večerí podľa rodinného týždňa a potrebných nákupov.", "cta_title": "Naplánujte pár večerí a uľahčite zvyšok týždňa.", "cta_text": "Otvorte Rodinku, vyberte prvé jedlo a doplňte, čo k nemu treba kúpiť.",
    },
    "app": {
        "title": "Aplikácia pre rodinu: kalendár, úlohy a nákupy | Rodinka", "description": "Rodinka je aplikácia pre rodinu, ktorá spája kalendár, domáce úlohy, nákupný zoznam a plán jedál v jednom spoločnom prehľade.",
        "og_title": "Jedna aplikácia na každodennú organizáciu rodiny", "og_description": "Namiesto roztrúsených správ, poznámok a kalendárov má rodina spoločný priestor pre to, čo práve rieši.", "og_alt": "Aplikácia Rodinka na spoločnú organizáciu rodinného života",
        "eyebrow": "APLIKÁCIA PRE KAŽDODENNÝ CHOD RODINY", "h1": "Aplikácia pre rodinu, ktorá spája plán aj domáce povinnosti", "lead": "Kalendár ukazuje termíny, no nie vždy nákup. Chat obsahuje dohodu, ale o týždeň sa v ňom ťažko hľadá. Rodinka spája praktické časti rodinného života, aby každý vedel, kam sa pozrieť.",
        "problem_title": "Rodina nepotrebuje viac miest, ale menej hľadania", "problem": ("Každý nástroj môže fungovať dobre, no celok sa aj tak rozpadá. Termín je v osobnom kalendári, zoznam na papieri, úloha v hlave a zmena v skupinovom chate. Informácie existujú, iba nie sú dostupné všetkým v správnej chvíli.", "Dobrá aplikácia pre rodinu nemá potrebovať správcu na plný úväzok. Bežná vec sa zapíše rýchlo, spoločný prehľad je zrozumiteľný a jednotlivé časti zodpovedajú situáciám zo skutočnej domácnosti."),
        "scenarios": (("Pred odchodom z domu", "Jeden pohľad ukáže dnešný program, sprievod aj povinnosti, ktoré nesmú zostať doma."), ("Počas dňa", "Ktokoľvek pridá chýbajúci nákup alebo označí hotovú úlohu bez správy pre všetkých."), ("Pri plánovaní týždňa", "Kalendár, jedlá a domáce úlohy spolu vytvoria reálny obraz toho, čo rodinu čaká.")),
        "help_title": "Čo nájdete v aplikácii Rodinka", "help_intro": "Rodinka nie je len kalendár s úlohami. Nižšie sú štyri vrstvy, z ktorých sa skladá — použijete z nich len to, čo vašej domácnosti dáva zmysel.",
        "steps": (("Každodenná prevádzka", "Obrazovka Dnes s programom, dennou linkou a tým, čo potrebuje pozornosť. Zdieľaný kalendár s opakovanými aktivitami a sprievodom, úlohy s vlastníkom a termínom, nákupný zoznam fungujúci aj offline a jedálniček s rodinným hlasovaním."), ("Rodina, nie iba logistika", "Spomienky s detskými míľnikmi, pokladmi a spoločnými zážitkami, Dnešná Rodinka s otázkou alebo hlasovaním pre celú domácnosť, tipy a plány výletov, detské účty s vlastnými úlohami a vreckovým, päť rodinných hier, rodinný chat a priania, pri ktorých si dospelí potichu zarezervujú darček."), ("Veci, na ktoré sa zabúda", "Pripomienky s tichými hodinami, doklady so strážením platnosti, zdravotné termíny a očkovania, zvieratká s veterinárnou históriou, narodeniny a významné dni, rodinné miesta s navigáciou a Bábätko na ceste."), ("Širšia rodina", "Potvrdenie sprievodu odkazom aj bez účtu; pomocníci, ktorí vidia len svoje termíny, a to aj vo vlastnej Rodinke; jeden účet vo viacerých rodinách; a odovzdanie profilu dieťaťu, keď začne používať vlastný účet.")),
        "answers_title": "Ako vyberať aplikáciu pre rodinu", "answers": (("Čo by mala vedieť aplikácia pre rodinu?", "Mala by pokrývať najčastejšie spoločné situácie, fungovať rýchlo v mobile aj počítači a dovoliť viacerým členom pracovať s rovnakými aktuálnymi informáciami."), ("Nahradí Rodinka rodinný chat?", "Nie. Chat je výborný na rozhovor. Rodinka je prehľad termínov, úloh a zoznamov, ktoré chcete nájsť aj neskôr bez prechádzania histórie správ."), ("Musí rodina používať všetky funkcie?", "Nemusí. Začnite oblasťou, ktorá dnes spôsobuje najviac otázok. Ďalšie časti pridajte až vtedy, keď domácnosti naozaj pomôžu."), ("Funguje Rodinka bez internetu?", "Z veľkej časti áno. Dnes, kalendár, úlohy a nákupný zoznam sa dajú používať aj meniť offline a zmeny sa po pripojení dorovnajú. Jedálniček, spomienky alebo tipy na výlety si prečítate; správy a zdravotné záznamy potrebujú pripojenie."), ("Môžu Rodinku používať aj starí rodičia?", "Áno, a nemusia kvôli tomu vidieť celú rodinu. Starých rodičov môžete pozvať ako členov rodiny alebo im posielať len termíny, kam idú s deťmi: odkazom na potvrdenie alebo ako pomocníkom s vlastným prihlásením. Ak majú vlastnú Rodinku, môžu svoje sprievody vidieť priamo v nej.")),
        "card": "Kalendár, povinnosti, nákupný zoznam a jedlá v jednom rodinnom priestore.", "cta_title": "Dajte rodinným informáciám jedno známe miesto.", "cta_text": "Stiahnite si Rodinku do telefónu alebo ju otvorte v prehliadači. Vytvorte rodinu a začnite prvou praktickou vecou.",
    },
    "baby": {
        "title": "Príprava na bábätko spoločne | Rodinka",
        "description": "Pripravujte sa na bábätko spoločne. Orientačná cesta po týždňoch, praktické prípravy a výber mena v rodinnom plánovači Rodinka.",
        "og_title": "Čakáte bábätko? Pripravíme sa spolu.",
        "og_description": "Cesta po týždňoch, praktické prípravy aj spoločný výber mena v jednom rodinnom priestore.",
        "og_alt": "Bábätko na ceste v Rodinke s prehľadom príprav a výberom mena",
        "eyebrow": "BÁBÄTKO NA CESTE",
        "h1": "Príprava na bábätko, ktorú zvládnete spolu",
        "lead": "Cesta po týždňoch, praktické prípravy aj spoločný výber mena. Rodinka pomôže udržať veci pokope ešte predtým, než sa nový člen rodiny narodí.",
        "problem_title": "Prípravy ľahko skončia v poznámkach, chate a niekoľkých zoznamoch",
        "problem": ("Výbava je v poznámkach, nákupy na inom zozname a dôležitú drobnosť si pamätá iba jeden rodič. Mená, o ktorých sa rozprávate, zatiaľ miznú medzi bežnými správami a nie je jasné, čo už máte pripravené.", "Spoločný priestor nepridáva ďalší povinný plán. Dáva obom rodičom pokojné miesto pre veci, ktoré chcú pred príchodom bábätka riešiť spolu a vlastným tempom."),
        "scenarios": (("Zoznamy na viacerých miestach", "Výbava na cesty, spánok alebo prvé dni nemusí zostať rozdelená medzi papier, poznámky a chat."), ("Mená v chate", "Nápady na mená zostávajú pokope aj s preferenciami zapojených dospelých."), ("Čo je už pripravené?", "Obaja rodičia vidia rovnaký prehľad a môžu pokračovať tam, kde ten druhý skončil.")),
        "help_title": "Ako Rodinka pomôže s prípravou na bábätko",
        "help_intro": "Bábätko na ceste je organizačná časť Rodinky, nie zdravotná aplikácia. Ponúka ľahkú orientáciu a praktický priestor na spoločné prípravy.",
        "steps": (("Cesta po týždňoch", "Orientačný týždeň, jednoduchý priebeh a vybrané momenty pomôžu zaradiť prípravy do času. Nejde o medicínske meranie ani hodnotenie zdravotného stavu."), ("Prípravy podľa tém", "Inšpiráciu nájdete v oblastiach na cesty, spánok, kŕmenie a dojčenie, hygienu a prebaľovanie, oblečenie, domov, pôrodnicu a prvé dni alebo administratívu. Z položky checklistu navyše spravíte bežnú úlohu, nákup alebo udalosť, takže príprava nezostane v oddelenom zozname."), ("Mená, ktoré riešite spolu", "Zapisujte si kandidátne mená, označte favoritov a zdieľajte preferencie ako páči sa mi, možno alebo skôr nie. Nejde o súťaž ani skóre.")),
        "answers_title": "Časté otázky k príprave na bábätko",
        "answers": (("Je Rodinka tehotenská aplikácia?", "Nie. Rodinka nenahrádza zdravotnú aplikáciu ani odporúčania lekára. Pomáha rodine s orientačnou cestou a praktickou organizáciou príprav."), ("Musíme použiť celý checklist?", "Nemusíte. Zoznam je inšpirácia a prehľad, nie povinný nákupný plán. Každá rodina si ponechá iba to, čo zodpovedá jej potrebám."), ("Môžeme spoločne vyberať meno?", "Áno. Môžete si viesť kandidátne mená, označiť favoritov a pri každom zachytiť preferencie zapojených dospelých bez vyhlasovania víťaza."), ("Uvidia informácie automaticky deti?", "Nie. Časť Bábätko na ceste je určená dospelým v rodine, takže prípravy a citlivé informácie zostávajú v ich spoločnom priestore.")),
        "card": "Cesta po týždňoch, praktické prípravy a spoločný výber mena pokope.",
        "cta_title": "Pripravujte sa na nového člena rodiny spoločne.",
        "cta_text": "Otvorte Rodinku, pridajte Bábätko na ceste a začnite tým, čo chcete mať pripravené ako prvé.",
    },
    "memories": {
        "title": "Rodinné spomienky a detské míľniky v jednej kronike | Rodinka",
        "description": "Detské míľniky, rodinné poklady a fotografie na jednej časovej osi. Spomienku priradíte členovi rodiny a z míľnika si môžete vytlačiť kartičku.",
        "og_title": "Rodinné spomienky, ktoré nezapadnú v galérii telefónu",
        "og_description": "Jedna spoločná kronika rodiny: detské míľniky, poklady a okamihy, ku ktorým sa chcete vracať.",
        "og_alt": "Rodinné spomienky a detské míľniky v aplikácii Rodinka",
        "eyebrow": "RODINNÁ PAMÄŤ",
        "h1": "Rodinné spomienky a detské míľniky, ktoré nezapadnú",
        "lead": "Prvý krok, vysvedčenie, kamienok z dovolenky aj fotka, na ktorej sa zakaždým smejete. Väčšina týchto vecí skončí v galérii telefónu jedného rodiča medzi tisíckami ďalších snímok. Rodinka im dáva spoločné miesto, kde ich nájde celá rodina.",
        "problem_title": "Spomienky sa nestrácajú naraz, ale postupne",
        "problem": ("Fotiek pribúda rýchlejšie, než ich stíhame triediť. O dva roky sa k prvému kroku nedostanete cez dovolenku, Vianoce a stovky náhodných snímok — a príbeh k tej fotke pozná len ten, kto ju odfotil. Druhý rodič často nemá prístup vôbec.", "Rodinná pamäť nepotrebuje ďalšiu galériu. Potrebuje pár viet pri fotke, dátum, meno človeka, ktorého sa to týka, a jedno miesto, kam sa dá vrátiť. Rodinka preto vedie spomienky ako spoločnú kroniku, nie ako úložisko súborov."),
        "scenarios": (("Detské míľniky", "Prvý krok, prvé slovo, prvý deň v škole. Zapíšete, čo sa stalo a kedy, a pridáte fotku."), ("Rodinné poklady", "Obrázok, mušľa z výletu alebo list od starej mamy. Fotografia, krátky popis a dátum z nich spravia exponát rodinnej zbierky."), ("Spoločné zážitky", "Výlet do zoo alebo obyčajný večer doma. Rodinnej spomienke stačí pár viet, dátum a pokojne jedna fotka — a vznikne aj z výletu alebo udalosti v kalendári.")),
        "help_title": "Ako Rodinka vedie rodinné spomienky",
        "help_intro": "Spomienky sú jedna sekcia, nie rázcestník. Míľniky, poklady, detské hlášky aj spoločné zážitky sa prelínajú na jednej osi, zoradené rok po roku, a každú položku môžete priradiť konkrétnemu členovi rodiny.",
        "steps": (("Pridajte spomienku", "Fotografia, krátky popis a dátum stačia. Nič ďalšie nie je povinné a uloženie nič neblokuje."), ("Priraďte ju človeku", "Pri míľniku aj poklade vidieť, koho sa týka. Každé dieťa tak má vlastnú časovú os v rámci rodinnej kroniky."), ("Vracajte sa k nim", "Na obrazovke Dnes sa občas pripomenie, čo sa stalo v ten istý deň v minulých rokoch. Z míľnika si môžete pripraviť kartičku na vytlačenie.")),
        "answers_title": "Časté otázky o rodinných spomienkach",
        "answers": (("Je Rodinka náhrada za fotogalériu alebo cloud?", "Nie. Rodinka nie je úložisko na všetky fotky z telefónu a ani sa ním nesnaží byť. Je to miesto pre vybrané okamihy, ktoré chcete mať popísané, zaradené v čase a dostupné celej rodine — nie pre zálohu celej galérie."), ("Sledujú detské míľniky, či je dieťa „napred“ alebo „pozadu“?", "Nie. Míľnik je spomienka na niečo, čo sa stalo, nie tvrdenie o tom, kedy by to dieťa malo vedieť. Rodinka preto nemá očakávaný vek, normy ani porovnávanie detí medzi sebou a nikdy neupozorní na to, že nejaký míľnik chýba."), ("Môžu spomienky vidieť aj deti?", "Áno, kronika je pre celú rodinu na čítanie. Zakladanie a úpravy zostávajú na dospelých, takže dieťa sa môže pozerať, ale nič nezmaže."), ("Čo sa stane so spomienkami, keď dieťa vyrastie?", "Zostanú, kde sú. Keď dieťa začne používať vlastný účet, odovzdáte mu jeho profil aj s celou históriou: míľniky, poklady a spomienky, ktoré sa ho týkajú, má ďalej v tej istej rodinnej kronike."), ("Dá sa z rodinných spomienok urobiť kniha?", "S Rodinkou Pro áno. Rodinná ročenka poskladá rok zo spomienok, Momentov dňa, detských míľnikov a hlášok, pokladov a dokončených výletov do knihy v troch štýloch. Stránky môžete presúvať, upraviť text aj výrez fotografie a výsledok uložiť ako PDF na obrazovku alebo na tlač so spadávkou a orezovými značkami. Ročenku tvoria dospelí v Spomienkach v ponuke ⋮.")),
        "card": "Detské míľniky, poklady a rodinné okamihy na jednej časovej osi.",
        "cta_title": "Dajte rodinným spomienkam spoločné miesto.",
        "cta_text": "Otvorte v Rodinke Spomienky a pridajte prvý míľnik alebo poklad. Stačí fotka, pár viet a dátum.",
    },
    "documents": {
        "title": "Stráženie platnosti dokladov celej rodiny | Rodinka",
        "description": "Evidujte pasy, občianske preukazy a ďalšie doklady s dátumom platnosti. Rodinka pošle pripomienku s predstihom, takže končiaci doklad nezistíte až pred dovolenkou.",
        "og_title": "Platnosť dokladov, ktorú nemusíte nosiť v hlave",
        "og_description": "Pri každom doklade vidieť, komu patrí a dokedy platí. Pripomienka príde včas, nie na poslednú chvíľu.",
        "og_alt": "Prehľad rodinných dokladov a ich platnosti v aplikácii Rodinka",
        "eyebrow": "DOKLADY A ICH PLATNOSŤ",
        "h1": "Platnosť pasov a dokladov celej rodiny pod dohľadom",
        "lead": "Pas sa nedá vybaviť zo dňa na deň. Napriek tomu sa na jeho platnosť obvykle príde vo chvíli, keď je dovolenka zarezervovaná. Pri štvorčlennej rodine je to osem dokladov a osem rôznych dátumov, ktoré si nikto nepamätá.",
        "problem_title": "Termín, na ktorý si nikto nespomenie včas",
        "problem": ("Doklady majú jednu nepríjemnú vlastnosť: medzi vybavením a ďalšou potrebou uplynie päť alebo desať rokov. Pripomienka v kalendári sa za ten čas stratí, telefón sa vymení a papier v zásuvke nikto nečíta. Platnosť sa tak najčastejšie rieši pod tlakom.", "Pritom stačí zapísať dve informácie — komu doklad patrí a dokedy platí — a nechať ich strážiť niečo iné než vlastnú pamäť. Rodinka ich preto vedie pri rodine, nie pri jednom človeku, a ozve sa skôr, než je neskoro."),
        "scenarios": (("Pred dovolenkou", "Platnosť pasov celej rodiny skontrolujete na jednej obrazovke, nie preberaním zásuvky."), ("Doklady detí", "Detské pasy a preukazy majú kratšiu platnosť než tie vaše. Pri každom vidieť, komu patrí."), ("Nielen doklady totožnosti", "Vodičský preukaz, technická alebo kartička poisťovne — strážiť sa dá čokoľvek, čo má dátum platnosti.")),
        "help_title": "Ako stráženie platnosti v Rodinke funguje",
        "help_intro": "Doklady sú v Rodinke dostupné len dospelým členom rodiny. Model je postavený okolo jedinej otázky: čo čoskoro prestane platiť a čie to je.",
        "steps": (("Zapíšte doklad", "Názov, majiteľ a dátum platnosti. Voliteľne dátum vydania a poznámka, kde doklad fyzicky je."), ("Nechajte si pripomenúť", "V predvolenom nastavení príde pripomienka 180, 90, 30 a 7 dní pred koncom platnosti a v deň, keď platnosť končí; po vypršaní sa Rodinka ozve raz týždenne. Predstihy si môžete upraviť a pripomienky rešpektujú tiché hodiny."), ("Majte prehľad o stave", "Doklady sú rozdelené podľa toho, čomu čoskoro končí platnosť, čo už prešlo a čo je v poriadku.")),
        "answers_title": "Časté otázky o dokladoch a pripomienkach",
        "answers": (("Kedy má pripomienka na končiaci doklad prísť?", "Pri cestovnom pase alebo občianskom preukaze sa oplatí vedieť o blížiacom sa konci platnosti niekoľko mesiacov dopredu — vybavenie má svoju lehotu a pred prázdninami bývajú rady dlhšie. Rodinka preto upozorňuje s predstihom, nie až v poslednom týždni."), ("Vidia doklady aj deti?", "Nie. Doklady sú v Rodinke dostupné len dospelým členom rodiny. Dieťa sa do tejto časti aplikácie nedostane."), ("Musím do Rodinky nahrávať sken dokladu?", "Nie. Na stráženie platnosti stačí názov, majiteľ a dátum — sken nie je podmienkou. Rodinka je postavená na tom, aby vám pripomenula termín, nie aby nahradila miesto, kde doklady fyzicky máte.")),
        "card": "Pasy, občianske preukazy a ďalšie doklady s dátumom platnosti a včasnou pripomienkou.",
        "cta_title": "Nech vás končiaci pas neprekvapí pred odletom.",
        "cta_text": "Pridajte do Rodinky prvý doklad s dátumom platnosti a pripomenutie nechajte na aplikácii.",
    },
    "trips": {
        "title": "Plánovanie rodinných výletov a dovoleniek | Rodinka",
        "description": "Ukladajte tipy na výlety s deťmi, zostavte z nich plán cesty a nechajte rodinu hlasovať. Vybraný tip sa prenesie do kalendára a z výletu bude spomienka.",
        "og_title": "Rodinné výlety, o ktorých rozhoduje celá rodina",
        "og_description": "Zásobník tipov, plán cesty, hlasovanie a kalendár — od prvého nápadu po spoločnú spomienku.",
        "og_alt": "Plánovanie rodinných výletov a hlasovanie o tipoch v aplikácii Rodinka",
        "eyebrow": "VÝLETY A DOVOLENKY",
        "h1": "Rodinné výlety od prvého nápadu po spoločnú spomienku",
        "lead": "Tip na hrad prišiel v chate, rozhľadňa je v záložkách jedného rodiča a na zoo sa čaká, „keď bude čas“. Rodinka dáva nápadom na výlety jedno miesto, z ktorého sa dá naozaj vyraziť — a o cieli rozhoduje celá rodina.",
        "problem_title": "Nápadov je dosť. Chýba miesto, kde vydržia do víkendu",
        "problem": ("Tipy na výlety prichádzajú náhodne: odkaz od kamarátky, článok, odporúčanie pri školskej bráne. Keď potom príde voľná sobota, nikto si nespomenie, kam sa vlastne chceli pozrieť, a rozhodovanie sa začína odznova.", "Rodinný výlet navyše nie je rozhodnutie jedného človeka. Deti chcú do zoo, jeden rodič na hrad a druhý potrebuje vedieť, či sa to stihne za deň. Spoločný zásobník tipov a jednoduché hlasovanie urobia z debaty v aute dohodu vopred."),
        "scenarios": (("Tip z odkazu", "Niekto pošle odkaz na zaujímavé miesto. Vložíte ho do Rodinky a tip má názov, náhľad aj miesto na mape."), ("Voľný víkend", "Z niekoľkých tipov zostavíte plán cesty s orientačným termínom a rodina hlasuje, čo sa komu páči."), ("Po návrate", "Ťuknete na Boli sme a z výletu spravíte rodinnú spomienku s fotkou a dátumom.")),
        "help_title": "Ako Rodinka pomáha s rodinnými výletmi",
        "help_intro": "Tipy a plány ciest sú jedno miesto pre celú rodinu. Všetci ich vidia a reagujú na ne, plánovanie a zápis do kalendára zostávajú na dospelých.",
        "steps": (("Ukladajte tipy priebežne", "Výlet alebo dovolenka s odkazom, miestom a krátkym popisom. Zásobník nápadov si prezriete v kartách alebo na mape, a keď sa neviete rozhodnúť, Rodinka vyberie náhodný tip."), ("Zostavte plán cesty", "Plán má názov, orientačný termín, oblasť a vybrané tipy. Jeden tip môže patriť do viacerých plánov a aktívny plán si pripnete na obrazovku Dnes."), ("Nechajte rodinu hlasovať", "Pri každom tipe v pláne dá každý svoj hlas: páči sa, neutrálne, nepáči sa. Dospelý potom vybraný tip jedným krokom prenesie do rodinného kalendára ako udalosť."), ("Uchovajte, čo ste zažili", "Po výlete označíte Boli sme a Rodinka ponúkne uložiť ho ako rodinnú spomienku — s názvom, dátumom aj miestom už predvyplnenými.")),
        "answers_title": "Časté otázky k plánovaniu rodinných výletov",
        "answers": (("Ako vybrať výlet, s ktorým budú spokojní všetci?", "Spíšte niekoľko tipov vopred a nechajte každého hlasovať. Keď rozhodnutie nestojí na jednom človeku, výlet má väčšiu šancu baviť deti aj dospelých — a debata sa nepresunie až do auta."), ("Kam ukladať tipy na výlety s deťmi?", "Na jedno miesto, ktoré vidí celá rodina. V Rodinke stačí vložiť odkaz a tip sa uloží s náhľadom, takže nápady nezapadnú v chate ani v záložkách jedného telefónu."), ("Rieši Rodinka podrobný itinerár, rezervácie alebo dopravu?", "Nie. Plán cesty je zámerne ľahký: termín, oblasť, tipy a hlasovanie. Hodinový program, rezervácie ani lístky nerieši — vybraný tip sa však prenesie do rodinného kalendára ako bežná udalosť."), ("Môžu hlasovať aj deti?", "Áno. Tipy a plány vidí celá rodina a každý člen s vlastným prihlásením môže pri tipe v pláne hlasovať a reagovať. Zakladanie, úpravy a zápis do kalendára zostávajú na dospelých."), ("Ako nezabudnúť, čo so sebou?", "V Rodinke Pro si baliaci zoznam uložíte ako Rodinný scenár, napríklad z pripravených základov Na výlet alebo Víkend preč. Pred cestou z neho vytvoríte prípravu, pripnete ju ku konkrétnej udalosti a dospelí ju spoločne odškrtávajú, uložený zoznam aj bez pripojenia. Pri položke sa dá určiť, pre koho je a kto ju pripraví.")),
        "card": "Zásobník tipov, plán cesty a hlasovanie celej rodiny — od nápadu po spomienku.",
        "cta_title": "Uložte prvý tip, kam sa chcete pozrieť.",
        "cta_text": "Otvorte v Rodinke Tipy na výlety a dovolenky a vložte odkaz na miesto, kam by ste radi vyrazili.",
    },
    "circle": {
        "title": "Rodina naprieč generáciami: starí rodičia a pomocníci | Rodinka",
        "description": "Starí rodičia a ďalší blízki môžu sprievody potvrdiť odkazom alebo zo svojho kalendára v Rodinke. Údaje jednotlivých rodín zostávajú oddelené.",
        "og_title": "Dohodnite vyzdvihovanie so starými rodičmi aj ďalšími blízkymi",
        "og_description": "Rodinka prepojí generácie bez toho, aby ste museli zdieľať celý rodinný život. Každý vidí len to, čo sa ho týka.",
        "og_alt": "Rodinka – rodinný plánovač pre rodičov, deti, starých rodičov aj pomocníkov",
        "eyebrow": "RODINA NAPRIEČ GENERÁCIAMI",
        "h1": "Rodina naprieč generáciami. Každý vidí, čo sa ho týka.",
        "lead": "V stredu vyzdvihuje babka, vo štvrtok vezie Emu na tréning dedko. Dospelé deti môžu mať vlastnú domácnosť a zostať aj v Rodinke rodičov. Každý vidí len to, čo sa ho týka.",
        "problem_title": "Pomoc od blízkych sa stále dohaduje telefonicky",
        "problem": ("Kalendár máte zdieľaný s partnerom, ale stará mama sa o zmene dozvie z telefonátu a opatrovateľka zo správy, ktorá zapadne. Keď rodič odchádza z práce, často nevie, či vyzdvihnutie naozaj platí.", "Dať starým rodičom celý rodinný kalendár však tiež nie je riešenie. Majú vlastnú domácnosť a vlastný program, nechcú prechádzať vaše nákupy a vy nechcete zdieľať všetko. Potrebujú vidieť svoje sprievody tam, kde si plánujú deň, a povedať, či pôjdu."),
        "scenarios": (
            ("Utorňajšie plávanie so starou mamou", "Stará mama má vlastnú Rodinku. Plávanie vnučky sa jej ukáže v jej kalendári a odpovie priamo tam. Starý otec ani nikto ďalší z jej rodiny ho nevidí."),
            ("Opatrovateľka na celý mesiac", "Opatrovateľka sa prihlási ako pomocníčka a v Moja pomoc vidí všetky svoje sprievody pokope. Mená detí uvidí, len ak to povolíte."),
            ("Dve rodiny, jedno prihlásenie", "Dospelé dieťa má vlastnú domácnosť a zostáva aj v rodine rodičov. Medzi oboma Rodinkami prepne jedným ťuknutím, ich údaje sa nemiešajú."),
        ),
        "help_title": "Ako Rodinka spája generácie",
        "help_intro": "Päť možností, ktoré môžete používať jednotlivo. Žiadna z nich nikomu nedá prístup k celej rodine, kým ho sami nepozvete ako člena.",
        "steps": (
            ("Potvrdenie sprievodu odkazom", "Pri termíne, kam ide s deťmi niekto mimo rodiny, vytvoríte odkaz a pošlete ho správou, ako ste zvyknutí. Príjemca uvidí názov, čas, miesto, vaše pokyny a mená detí, ak ich povolíte. Odpovie „Potvrdzujem, pôjdem“ alebo „Nemôžem“, pokojne s krátkym odkazom, a vy odpoveď uvidíte pri termíne. Účet v Rodinke na to nepotrebuje."),
            ("Pomocníci s vlastným prihlásením", "Kto vám pomáha pravidelne, môže mať vlastný účet. Pozvete ho na jeho e-mail a v Moja pomoc potom uvidí len termíny, na ktoré ho vyberiete ako sprievod — názov, čas a miesto — a pri každom odpovie, či pôjde. Mená detí uvidí, len keď to povolíte. Prístup môžete časovo obmedziť alebo kedykoľvek odobrať."),
            ("Pomoc z vlastnej Rodinky", "Stará mama alebo starý otec, ktorí majú vlastnú Rodinku, si sprievody pre vašu rodinu zobrazia vo svojom kalendári a na obrazovke Dnes. Vidia ich len oni, nie zvyšok ich rodiny. Udalosť zostáva vo vašej rodine: keď zmeníte čas alebo miesto, zmena sa im ukáže a požiada ich o nové potvrdenie."),
            ("Jeden účet vo viacerých rodinách", "Účet môže patriť do viacerých rodín — napríklad do vašej domácnosti a do rodiny vašich rodičov. V každej má človek tú rolu, ktorú v nej naozaj má, každá rodina má svoje údaje aj nastavenia a medzi rodinami prepnete v hlavičke aplikácie."),
            ("Odovzdanie profilu dieťaťu", "Keď dieťa začne používať vlastný e-mail a heslo, odovzdáte mu jeho profil. Spomienky, míľniky, úlohy aj vreckové zostanú a heslo, ktoré ste poznali vy, prestane platiť. Profil zostáva detský s rovnakými pravidlami ako doteraz."),
        ),
        "answers_title": "Časté otázky o rodine naprieč generáciami",
        "answers": (
            ("Dá sa potvrdiť sprievod bez účtu?", "Áno. Na potvrdenie jedného termínu stačí odkaz, ktorý pošlete napríklad starej mame alebo starému otcovi. Kto pomáha pravidelne, môže prijať pozvánku vlastným účtom v Rodinke a mať všetky svoje sprievody na jednom mieste."),
            ("Dajú sa sprievody zobraziť vo vlastnom kalendári?", "Áno. Kto má vlastnú Rodinku a je v nej dospelým členom, môže si po prijatí pozvánky v časti Moja pomoc vybrať kalendár alebo sprievody v kalendári vôbec nezobrazovať. Nastavenie sa dá kedykoľvek zmeniť. Sprievody vidí iba ten, koho sa týkajú. Kto vlastnú Rodinku nemá, nájde ich v časti Moja pomoc."),
            ("Čo pomocník uvidí?", "Len termíny, na ktoré ho vyberiete ako sprievod: názov, dátum a čas, miesto a stav potvrdenia, z minulosti najviac za posledných 31 dní. Mená detí, ktoré sprevádza, len ak to povolíte. Kalendár rodiny, poznámky k aktivite, úlohy, nákupy, správy ani doklady neuvidí. Keď mu prístup odoberiete, termíny mu zmiznú."),
            ("Čo keď termín zmeníme?", "Udalosť patrí len vašej rodine a pomocník ju nemôže upraviť. Keď zmeníte čas alebo miesto, zmena sa mu ukáže a jeho skoršie potvrdenie sa vráti do stavu „čaká“ — pri termíne potom vidíte, že čaká na opätovné potvrdenie. Zrušenie termínu alebo výber iného sprievodu sa mu tiež premietne."),
            ("Dozvedia sa o sebe rodiny navzájom?", "Nie. Pozvánka prepojí konkrétneho človeka s vašou rodinou, nie dve rodiny navzájom. Uvidíte e-mail účtu, ktorý prijal pozvánku, a odpovede na sprievody. Nedozviete sa, či má pozvaná osoba vlastnú Rodinku ani kde si sprievody zobrazuje. Zvyšok jej rodiny z tej vašej neuvidí nič."),
            ("Ako sa pomoc skončí?", "Prístup môžete kedykoľvek odobrať alebo mu už pri pozvaní nastaviť platnosť. Pomocník môže sám zvoliť Ukončiť pomoc a vy sa to dozviete. Ukončený prístup sa sám neobnoví — znova pomáhať sa dá len na novú pozvánku."),
            ("Kto uvidí odkaz s pozvánkou na sprievod?", "Ktokoľvek, komu ho pošlete, preto ho posielajte len tomu, koho sa týka. Stránka ukáže názov, dátum a čas, miesto s adresou, mená vás oboch a vaše pokyny; mená detí len vtedy, keď to povolíte. Odkaz platí najdlhšie týždeň po termíne a môžete ho kedykoľvek zrušiť."),
            ("Môžem byť súčasťou viacerých rodín?", "Áno. Jeden účet môže patriť do viacerých rodín. V jednej môžete byť rodičom, v druhej napríklad dieťaťom alebo ďalším dospelým. Informácie rodín sa nemiešajú a medzi rodinami prepnete v hlavičke. Upozornenia na jednom zariadení zatiaľ dostávate z rodiny, pre ktorú ste ich zapli."),
            ("Čo sa stane, keď dieťa začne používať vlastný účet?", "Odovzdáte mu profil odkazom, ktorý funguje len s jeho potvrdeným e-mailom. Celá história zostane pri rovnakom profile a detské prihlásenie, ktoré ste spravovali, prestane fungovať. Profil sa tým nemení na dospelý: v rodine platia rovnaké pravidlá ako doteraz a rodičia vidia to isté čo predtým. Samostatnejší režim pre dospelé deti Rodinka zatiaľ nemá."),
            ("Je to súčasť Rodinky Pro?", "Nie. Potvrdenie sprievodu, pomocníci, sprievody vo vlastnom kalendári, viac rodín aj odovzdanie profilu fungujú aj bez Rodinky Pro."),
        ),
        "card": "Starí rodičia a ďalší blízki vidia iba termíny, ktoré sa ich týkajú, aj vo svojej vlastnej Rodinke.",
        "cta_title": "Dohodnite prvý sprievod.",
        "cta_text": "Otvorte v Rodinke termín, kam s deťmi pôjde niekto mimo domácnosti, a vyberte ho ako sprievod. Pošlite mu odkaz na potvrdenie alebo ho pozvite ako pomocníka.",
    },
}


TOPICS["en"] = {
    "planner": {
        "title": "A practical family planner for everyday life | Rodinka", "description": "Bring your family calendar, chores, shopping and meals into one shared planner. Organize home life without creating another job to manage.",
        "og_title": "A family planner that does not become another household project", "og_description": "One practical place for schedules, responsibilities, shopping and meals, shared by the people who run the household.", "og_alt": "Rodinka family planner showing a shared overview of everyday home life",
        "eyebrow": "ONE SHARED FAMILY OVERVIEW", "h1": "A family planner for everything home life asks you to remember", "lead": "Activities, pick-ups, groceries, dinners and chores easily scatter across calendars, chat threads and notes on the fridge. A shared family planner gives everyone one reliable place to look.",
        "problem_title": "Organizing family life should not be one person’s invisible job", "problem": ("In many households, one parent carries the schedule and the mental list of what needs doing. Everyone else asks for updates, and the answer gets searched for in messages again. The problem is rarely effort; the information simply has no shared home.", "A useful planner should reduce admin, not create it. In a few seconds it should answer who is picking up today, when practice starts, what the house needs and which dinners are planned for the week."),
        "scenarios": (("Mornings without detective work", "Before anyone leaves, the day’s events, pick-ups and important chores are clear."), ("Changes stay visible", "A moved practice or newly added grocery item appears in the shared overview."), ("A lighter mental load", "One person no longer has to monitor the entire plan; information and responsibility are genuinely shared.")),
        "help_title": "How Rodinka helps organize family life", "help_intro": "Start with one area and add the others only when they become useful. Everything remains connected inside the same family space.",
        "steps": (("Share the same schedule", "The family calendar brings joint and individual events together and shows who is handling each practical detail."), ("Turn loose intentions into clear chores", "Give a task an owner and a due date so “we should do this” becomes an understandable agreement."), ("Keep the household basics close", "A shopping list and meal plan sit alongside the schedule for the things your family handles every week.")),
        "answers_title": "Common questions about family planners", "answers": (("What should a good family planner include?", "It should quickly show the shared calendar, assigned chores and practical lists. It also needs to be simple enough for every adult in the household, and for children when that suits their age."), ("How do we start if nobody wants another app?", "Choose one repeated source of friction, such as activities or groceries. Once the shared view saves a few messages, add another area. You do not need to move everything on day one."), ("How can a family rely less on group chat?", "Keep the conversation in chat, but put dates, tasks and shopping items somewhere designed for later reference. Important details will no longer disappear between unrelated messages."), ("How can grandparents and others close to you join the plan?", "They do not need to see all of it. Send them a link to confirm a session they are taking the children to, or invite them as helpers. Either way they see only their own sessions and nothing else from the family. If they have their own Rodinka, the sessions can appear in their own calendar too."), ("Can Rodinka help us plan the whole week ahead?", "With Rodinka Pro, yes. The Family week shows in one place what still needs sorting that week: sessions without an adult to take the children, preparations for events, tasks, payment dates and, if you want, dinners that are not planned yet. It creates nothing by itself; it takes you to where each thing is handled. For situations that come round again, such as a weekend away, a day trip or a celebration, save a Family scenario and turn it into a fresh preparation each time for the adults to tick off together.")),
        "card": "One shared overview for schedules, chores, shopping and meals.", "cta_title": "Start with the thing your household discusses most.", "cta_text": "Create your Rodinka and add the first event, chore or shopping item. Everything else can follow gradually.",
    },
    "calendar": {
        "title": "Shared family calendar for parents and children | Rodinka", "description": "A shared family calendar for school, activities, appointments and pick-ups. Everyone can see what is happening and who is handling it.",
        "og_title": "A family calendar that answers “who is picking up?”", "og_description": "Keep school, activities, appointments, visits and companions in one calendar for the whole household.", "og_alt": "Rodinka shared family calendar with events and pick-up details",
        "eyebrow": "A SCHEDULE FOR THE WHOLE HOUSEHOLD", "h1": "A shared family calendar that includes the practical details", "lead": "When is the school concert, who is driving to swimming and is Saturday’s visit confirmed? A family calendar keeps the dates and the hand-offs together, so everyone can check for themselves.",
        "problem_title": "A date and time are often only half the plan", "problem": ("Family schedules are not just a list of appointments. Children’s activities also need a place, the right child and a clear adult going with them. If half of that information remains in chat, the calendar cannot do its full job.", "The shared view needs to work for a quick morning check and for planning the week ahead. Recurring activities are added once, exceptions are visible to everyone and nobody maintains a separate version of the family schedule."),
        "scenarios": (("Children’s activities", "Swimming, music lessons and practice include the time, place, child and who is taking them."), ("School and appointments", "Parent meetings, check-ups and days off no longer sit only in one parent’s inbox."), ("Weekends and visits", "Birthdays and time with grandparents are visible before another plan is made.")),
        "help_title": "How a shared family calendar works in Rodinka", "help_intro": "Events live in the same family space, so every invited adult sees the current schedule instead of waiting for a screenshot or forwarded message.",
        "steps": (("Add the full event", "Record the time, place and family member involved. Set regular activities to repeat so they do not need weekly re-entry."), ("Separate who it is about from who is handling it", "An event shows the participant — the child going to swimming — separately from the adult driving them there. They are two different facts and Rodinka does not collapse them into one."), ("Review one family week", "Switch between a month, a week or an agenda grouped by urgency. When any adult makes plans, everyone sees the same family commitments."), ("Let the important days turn up on their own", "Family birthdays, anniversaries and your own special days appear in the calendar as a quiet layer that does not block time, and Rodinka can remind you ahead of the ones that matter.")),
        "answers_title": "Questions families ask about shared calendars", "answers": (("How do parents share a family calendar?", "Create one family space and invite the other adult. Put shared events there, and include who is taking the children whenever it affects the plan."), ("How can we organize children’s activities?", "For every activity, record the day, time, place, child and companion. Repeat regular sessions and edit exceptions individually so the weekly view stays accurate."), ("What if someone else drives just one week?", "Change the companion on that single occurrence. The repeating activity itself is untouched, so one exception does not mean breaking up the series or recreating it."), ("Should chores go in the family calendar?", "Use an event for something that happens at a time. Preparation, such as buying a gift or returning a form, works better as a separate chore with an owner and due date."), ("Does the calendar warn about clashes?", "Yes, when one family member would have two commitments at the same time — say an activity and a doctor’s appointment. Two children at two activities at once is not a clash as long as someone different takes each of them. The warning never stops you from saving."), ("Can someone confirm a pick-up without an account?", "Yes. For a single pick-up, send a link to whoever is going, such as a grandparent. Regular helpers can accept an invitation with their own Rodinka account and see all their sessions in one place."), ("Can helpers see their sessions in their own calendar?", "Yes. Adult members of their own Rodinka can go to My help after accepting the invitation and choose a calendar, or choose not to show these sessions in a calendar. They can change the setting at any time. Only the helper sees their sessions. Someone without a family of their own in Rodinka can find them in My help.")),
        "card": "School, activities, visits and pick-ups in one shared calendar.", "cta_title": "Make the plan available without another message.", "cta_text": "Add your first family event in Rodinka and include who is handling the practical side.",
    },
    "shopping": {
        "title": "Shared family shopping list that stays up to date | Rodinka", "description": "A shared shopping list everyone can add to and check off in the store. Keep groceries out of scattered messages and forgotten paper notes.",
        "og_title": "One household shopping list, always close at hand", "og_description": "Add what is running out at home and shop from the same current list.", "og_alt": "Rodinka shared family shopping list for groceries and household items",
        "eyebrow": "SHOPPING WITHOUT THE LOST MESSAGES", "h1": "A shared shopping list the whole family can update", "lead": "The milk ran out this morning, someone mentioned bread in chat and the note on the fridge stayed at home. A shared list catches an item when anyone remembers it — and it is still current in the store.",
        "problem_title": "Collecting the list is often harder than the shopping", "problem": ("Buying groceries is straightforward. Working out what is actually missing, whether someone has already added it and who is going to the store is the messy part. Paper only works where it is left, while a chat message quickly disappears.", "With one household list, it matters less who ends up shopping. Everyone can add items, completed ones are checked off and anything left stays available for later."),
        "scenarios": (("Something just ran out", "The last milk or laundry detergent goes on the list immediately, not during a rushed memory test later."), ("In a shop with no signal", "The list keeps working when the phone has no reception. Items you tick off catch up as soon as the connection returns."), ("Someone else is shopping", "A partner stopping on the way home opens the same list without asking for an updated message.")),
        "help_title": "How to keep a shared shopping list in Rodinka", "help_intro": "The list belongs to your family space, so invited household members can open and update it on a phone or computer.",
        "steps": (("Add items by typing or by voice", "Capture an item when you notice it. On supported devices you do not have to type: say what has run out and Rodinka turns it into items you review, edit and confirm before anything is added."), ("Shop from the same version, signal or not", "Check things off in the store. Everyone else can see what is done and avoid adding or buying it twice, and the list keeps working offline until the connection returns."), ("Connect shopping with meals", "When you choose dinners for the week, add the ingredients you need so the meal plan is practical.")),
        "answers_title": "Practical questions about shared grocery lists", "answers": (("How do I share a grocery list with my partner?", "Use one list inside a shared family space. Both of you can add and check off items, so there is no need to send a fresh version before every trip."), ("Is an app better than a paper shopping list?", "Paper is quick beside the fridge. A shared digital list is also available away from home and can be updated by several people, which helps when different family members shop."), ("Can I dictate the shopping list?", "On supported devices, yes. You say what is missing, Rodinka turns it into separate items and shows them for confirmation — only then are they added. You can edit or remove anything it got wrong first, and no recording or transcript is stored."), ("Does the list work without a signal?", "Yes. The shopping list is built to be used offline: you can keep adding and ticking off items in the shop, and the changes catch up once the phone reconnects."), ("Can Rodinka suggest what to buy?", "With Rodinka Pro, yes. Suggest items looks at what you bought at least twice in the last 30 days and offers things you may need again based on your own rhythm. It leaves out anything already on the list or bought very recently. Nothing is added until you confirm, and you can adjust quantities first.")),
        "card": "One current list at home and in the store, updated by the whole family.", "cta_title": "Your next shop can start without searching through chat.", "cta_text": "Open the shared list in Rodinka and add the first thing your household is running low on.",
    },
    "chores": {
        "title": "Family chores and household responsibilities | Rodinka", "description": "Assign family chores, add a due date and make it clear who is handling what. A practical shared view for parents and children.",
        "og_title": "Household chores without endless reminders", "og_description": "Clear family tasks, visible responsibility and a shared view of what is done.", "og_alt": "Family chores and household responsibilities assigned in Rodinka",
        "eyebrow": "WHO IS HANDLING WHAT AT HOME", "h1": "Family chores that do not live in one parent’s head", "lead": "Book the dentist, return library books, take out the recycling or pack for a trip. When a task has a person and a due date, the household does not have to run on repeated reminders.",
        "problem_title": "“We need to do that” is not an assigned chore", "problem": ("Housework often becomes visible only when it is not done. Planning work is even easier to miss: watching a camp deadline, buying a birthday gift or calling a repair service. If one person holds those details, they also carry most of the mental load.", "A family task list is not a household performance score. It is a simple agreement about what needs doing, who has taken it and when it matters. Once complete, the task no longer needs another check-in message."),
        "scenarios": (("Small daily responsibilities", "Recycling, dishes or packing a school bag can each have a short, clear definition of done."), ("Invisible organizing work", "A doctor’s call, activity payment or gift purchase gets an owner and a due date."), ("Chores for children", "A child can have their own sign-in showing only their chores. A chore can carry a reward or pocket money, and an adult confirms it is done.")),
        "help_title": "How to divide household chores across the family", "help_intro": "Rodinka turns loose household intentions into small, specific actions that everyone can see in the shared overview.",
        "steps": (("Name the outcome", "Replace “sort out school” with “send the trip form”. A concrete task makes it obvious what completion means."), ("Choose a person and a date", "Do not leave every task shared until the most attentive person does it. Agree on ownership while the need is clear."), ("Let repeating work repeat itself", "Taking the bins out every Tuesday is set up once. A one-off note with no due date and a standing weekly duty are the same kind of task here."), ("Let completed work leave your head", "Everyone can see that the chore is done, and where a reward is attached an adult confirms it and the amount is credited.")),
        "answers_title": "Questions about family chores and responsibilities", "answers": (("How can we divide household work fairly?", "Include planning, calls and deadline tracking as well as visible cleaning. Then consider time and mental effort, not only the number of items each person has."), ("How should we give chores to children?", "Choose something age-appropriate, specific and achievable by a clear time. The aim is participation and a habit of helping, not a perfect result."), ("How can we remind each other without arguing?", "Agree on the owner and put the task in a shared place. A reminder then refers to the same visible agreement instead of one person managing the other."), ("How do rewards and pocket money work?", "A chore can carry a reward and require an adult to approve it. The child ticks it off, a parent confirms, and the amount is credited. Regular pocket money can depend on the agreed chores being done."), ("Can a quick task be dictated?", "On supported devices, yes — straight from the Today screen. You say what needs doing, Rodinka turns it into draft tasks and shows them for editing. Nothing is created until you confirm.")),
        "card": "Specific responsibilities, a clear owner and a due date for adults and children.", "cta_title": "Assign one task before it disappears into someone’s mental list.", "cta_text": "Add a concrete household responsibility in Rodinka and agree on who will take it.",
    },
    "meals": {
        "title": "Simple weekly meal planning for families | Rodinka", "description": "Plan family meals for the week, reduce daily decisions and add missing ingredients to the same shared shopping list.",
        "og_title": "A weekly family meal plan for fewer “what’s for dinner?” moments", "og_description": "A practical meal plan shaped around the family calendar and connected to your shopping list.", "og_alt": "Weekly family meal planning in the Rodinka organizer app",
        "eyebrow": "FEWER LAST-MINUTE DINNER DECISIONS", "h1": "Weekly meal planning built around real family life", "lead": "Some days leave room to cook; others end late after children’s activities. A weekly meal plan does not need to be perfect — it only needs to settle a few evenings ahead of time and make the next shop easier.",
        "problem_title": "The hardest part is often deciding, not cooking", "problem": ("“What’s for dinner?” tends to arrive when everyone is hungry and short on time. Without a loose plan, the family shops in a rush, useful ingredients are missing and other food goes unused.", "A family meal plan should follow the shape of the week. Busy afternoons call for something quick; a slower day can hold a longer recipe. When plans change, updating the overview is enough — it is not a failed system."),
        "scenarios": (("An activity-packed day", "A quick dinner is planned for the evening when everyone gets home late."), ("Cooking together at the weekend", "The family can see where there is space for a favorite meal or cooking with children."), ("A shopping list with a reason", "Planned dinners become the specific ingredients needed alongside regular household shopping.")),
        "help_title": "How to plan a week of meals in Rodinka", "help_intro": "This is not a detailed diet program. Rodinka connects a simple dinner plan with the groceries required to make it happen.",
        "steps": (("Check the family calendar", "Notice which days are long and when someone will be home earlier. Build the meal plan around the time you actually have."), ("Choose a few reliable meals", "You do not need to fill every slot. Save the dinners you cook often to the meal library and pick them again in one tap."), ("Let the family decide", "When nobody can agree, list a few options and put the weekend lunch to a vote. Children get a vote too."), ("Send ingredients to the shopping list", "From a planned meal, move the ingredients you need into the shared shopping list in one step instead of retyping them.")),
        "answers_title": "Common questions about family meal planning", "answers": (("How do I plan meals for the whole week?", "Start with the family schedule and choose main meals by the time available to prepare them. Leave one evening open for leftovers or an unexpected change."), ("How can the whole family help choose meals?", "Rodinka can open a vote on a meal: you list the options and every family member, children included, casts a vote. The decision stops resting on one person and the plan is more likely to stick."), ("How do I connect a meal plan to a grocery list?", "Review the main ingredients for each planned meal and add what is missing to the shared list. Check the cupboards once more before shopping to avoid duplicates."), ("Can Rodinka suggest a meal plan for the week?", "With Rodinka Pro, yes. Suggest a meal plan fills the empty spots in your week with meals from your own family library, favouring variety, favourites or quick meals, and avoids repeating a meal too soon. You can swap or remove any spot. A saved suggestion stays Proposed and reaches the calendar only once you confirm it. Rodinka does not invent recipes or give dietary advice.")),
        "card": "A simple dinner plan shaped around the week and the groceries it needs.", "cta_title": "Plan a few dinners and make the rest of the week lighter.", "cta_text": "Open Rodinka, choose the first meal and add anything the family needs to buy.",
    },
    "app": {
        "title": "Family organizer app for calendars, chores and lists | Rodinka", "description": "Rodinka is a family organizer app combining a shared calendar, household chores, shopping lists and meal planning in one practical place.",
        "og_title": "One family organizer for the details of everyday home life", "og_description": "Give schedules, chores, groceries and meals a shared home instead of scattering them across chats and notes.", "og_alt": "Rodinka family organizer app for shared schedules and household tasks",
        "eyebrow": "AN APP FOR THE EVERYDAY WORK OF FAMILY LIFE", "h1": "A family organizer app for schedules, chores, shopping and meals", "lead": "A calendar holds dates but not always groceries. Chat holds conversations but makes last week’s detail hard to find. Rodinka brings the practical parts of family life together so everyone knows where to look.",
        "problem_title": "Families need fewer places to search, not more", "problem": ("Every tool may work on its own while the complete picture still falls apart. An event sits in a personal calendar, a list is on paper, a chore stays in someone’s head and the latest change is in group chat. The information exists, but not for everyone at the right moment.", "A good family organizer should not need its own full-time administrator. Everyday updates must be quick, the shared overview must be easy to read and each part should match a real household situation."),
        "scenarios": (("Before leaving home", "One view shows today’s schedule, pick-ups and the responsibilities that cannot be forgotten."), ("During the day", "Anyone can add a missing grocery item or complete a chore without messaging the entire family."), ("Planning the week", "The calendar, meals and household tasks create a realistic picture of what the family is taking on.")),
        "help_title": "What the Rodinka family organizer includes", "help_intro": "Rodinka is not just a calendar with chores attached. These are the four layers it is built from — use only the parts that earn their place in your household.",
        "steps": (("Everyday logistics", "A Today screen with the day’s schedule, a day line and whatever needs attention. A shared calendar with recurring activities and companions, chores with an owner and a due date, a shopping list that works offline and a meal plan the family can vote on."), ("Family, not just logistics", "Memories holding children’s milestones, treasures and shared experiences, Rodinka Today with a question or vote for the household, trip ideas and plans, child accounts with their own chores and pocket money, five family games, a family chat and wish lists where adults can quietly reserve a present."), ("The things that slip", "Reminders with quiet hours, documents with expiry tracking, health appointments and vaccinations, pets with their vet history, birthdays and special days, family places with navigation, and Expected Child."), ("The wider family", "Companion confirmation by link, even without an account; helpers who see only their own sessions, even in their own Rodinka; one account in several families; and handing a profile to a child who starts using their own account.")),
        "answers_title": "How to choose a family organizer app", "answers": (("What should a family organizer app do?", "It should cover the shared situations your household handles most, work well on phones and computers, and let several people use the same current information."), ("Does Rodinka replace family group chat?", "No. Chat is excellent for conversation. Rodinka is the reference point for schedules, chores and lists you want to find later without scrolling through message history."), ("Do we need to use every feature?", "Not at all. Start with the area causing the most repeated questions today. Add another part only when it meets a real need in your household."), ("Does Rodinka work without an internet connection?", "Largely, yes. Today, the calendar, chores and the shopping list can be used and changed offline, and the changes catch up once you reconnect. The meal plan, memories and trip ideas stay readable; messages and health records need a connection."), ("Can grandparents use Rodinka too?", "Yes, and they do not have to see the whole family to do it. Invite grandparents as family members, or share only the sessions they take the children to: by a link they confirm, or as helpers with their own sign-in. If they run their own Rodinka, they can see those sessions right there.")),
        "card": "A calendar, household responsibilities, shopping and meals in one family space.", "cta_title": "Give family information one familiar home.", "cta_text": "Get Rodinka on your phone or open it in a browser. Create your family and start with the first practical thing you need to share.",
    },
    "baby": {
        "title": "Preparing for a baby together | Rodinka",
        "description": "Prepare for a baby together with a light week-by-week journey, practical checklists and shared name choices in the Rodinka family organizer.",
        "og_title": "Expecting a baby? Get ready together.",
        "og_description": "A week-by-week journey, practical preparation and shared name choices in one family space.",
        "og_alt": "Rodinka expected-child journey with preparation checklists and shared name choices",
        "eyebrow": "EXPECTED CHILD",
        "h1": "Prepare for your baby together, one practical step at a time",
        "lead": "A gentle week-by-week journey, practical preparation and a shared place for possible names. Rodinka keeps the organizing together before your new family member arrives.",
        "problem_title": "Preparation easily scatters across notes, chats and several lists",
        "problem": ("Travel gear may sit in one note, first-week essentials in another list and one important detail only in a parent’s head. Possible names disappear between ordinary messages, while neither person has a clear view of what is already prepared.", "A shared space is not another compulsory plan. It gives both parents a calm place for the things they want to arrange together, in an order and at a pace that suits their family."),
        "scenarios": (("Lists in too many places", "Ideas for travel, sleep and the first days can stay together instead of being split across paper, notes and chat."), ("Names lost in messages", "Possible names and each adult’s preferences remain easy to find when you return to the conversation."), ("What have we already handled?", "Both parents see the same overview and can pick up where the other person stopped.")),
        "help_title": "How Rodinka helps you prepare for a baby",
        "help_intro": "Expected Child is an organizing space inside Rodinka, not a health or pregnancy-tracking app. It offers light orientation and a practical place to prepare together.",
        "steps": (("A week-by-week journey", "An approximate week, simple progress and selected moments help place preparation in time. This is not medical measurement, monitoring or health advice."), ("Preparation by topic", "Browse optional ideas for travel, sleep, feeding and breastfeeding, hygiene and changing, clothing, home, hospital and the first days, or administration. A checklist item can also become an ordinary chore, shopping item or event, so preparation does not stay in a list of its own."), ("Names you consider together", "Collect possible names, mark favorites and share preferences such as like, maybe or probably not. It is a conversation aid, not a contest or score.")),
        "answers_title": "Common questions about preparing for a baby",
        "answers": (("Is Rodinka a pregnancy tracker?", "No. Rodinka does not replace a medical app, professional guidance or advice from your doctor. It helps a family organize practical preparation with a light, approximate journey."), ("Do we have to complete the whole checklist?", "No. It is optional inspiration and an overview, not a required shopping plan. Every family can keep only what matches its own needs."), ("Can we choose a name together?", "Yes. You can collect possible names, mark favorites and capture each participating adult’s preference without turning the choice into a leaderboard."), ("Will children automatically see this information?", "No. Expected Child is for the adults in the family, so preparation and sensitive information stay in their shared adult space.")),
        "card": "A week-by-week journey, practical preparation and shared name choices, together.",
        "cta_title": "Get ready for your new family member together.",
        "cta_text": "Open Rodinka, add Expected Child and start with the first thing you would like to have ready.",
    },
    "memories": {
        "title": "Family memories and children’s milestones in one chronicle | Rodinka",
        "description": "Children\u2019s milestones, family treasures and photos on a single timeline. Assign a memory to a family member and turn a milestone into a card you can print.",
        "og_title": "Family memories that do not disappear into a camera roll",
        "og_description": "One shared family chronicle: children\u2019s milestones, treasures and the moments you want to come back to.",
        "og_alt": "Family memories and children\u2019s milestones in the Rodinka app",
        "eyebrow": "YOUR FAMILY\u2019S MEMORY",
        "h1": "Family memories and milestones that do not get lost",
        "lead": "A first step, a school report, a pebble from a holiday, the photo that still makes everyone laugh. Most of it ends up in one parent\u2019s camera roll among thousands of other pictures. Rodinka gives those moments a shared home the whole family can reach.",
        "problem_title": "Memories are not lost all at once",
        "problem": ("Photos pile up faster than anyone can sort them. Two years later the first step sits behind a holiday, a Christmas and several hundred incidental shots \u2014 and the story behind the picture is known only to whoever took it. The other parent often has no access at all.", "A family\u2019s memory does not need another gallery. It needs a few sentences next to the photo, a date, the name of the person it belongs to, and one place to return to. That is why Rodinka keeps memories as a shared chronicle rather than a file store."),
        "scenarios": (("Children\u2019s milestones", "A first step, a first word, a first day at school. Record what happened and when, and add a photo."), ("Family treasures", "A drawing, a shell from a trip, a letter from a grandparent. A photo, a short description and a date turn it into part of the family collection."), ("Shared experiences", "A trip to the zoo or an ordinary evening at home. A family memory needs only a few sentences, a date and perhaps one photo — and it can start from a trip or a calendar event.")),
        "help_title": "How Rodinka keeps family memories",
        "help_intro": "Memories are one section, not a menu of separate tools. Milestones, treasures, things kids say and shared experiences share a single timeline, year by year, and each entry can belong to a particular family member.",
        "steps": (("Add a memory", "A photo, a short description and a date are enough. Nothing else is required and nothing blocks saving."), ("Give it a person", "Milestones and treasures show who they belong to, so each child has their own thread within the family chronicle."), ("Come back to them", "The Today screen occasionally resurfaces what happened on the same date in earlier years, and a milestone can become a card you print at home.")),
        "answers_title": "Common questions about family memories",
        "answers": (("Does Rodinka replace a photo gallery or cloud backup?", "No. Rodinka is not storage for every photo on your phone and does not try to be. It is a place for chosen moments you want described, placed in time and available to the whole family \u2014 not a backup of your camera roll."), ("Do milestones track whether a child is ahead or behind?", "No. A milestone records something that happened; it is not a statement about when a child should be able to do it. There is no expected age, no norm, no comparison between children, and Rodinka never flags a milestone as missing."), ("Can children see the memories too?", "Yes, the chronicle is readable by the whole family. Creating and editing stay with adults, so a child can look through it without changing anything."), ("What happens to the memories when a child grows up?", "They stay where they are. When a child starts using their own account, you hand over their profile with its whole history: the milestones, treasures and memories about them remain in the same family chronicle."), ("Can we turn our family memories into a book?", "With Rodinka Pro, yes. The Family yearbook gathers a year of memories, Moments of the Day, children’s milestones and sayings, treasures and finished trips into a book in three styles. You can reorder pages, edit text and photo crops, and save the result as a PDF for the screen or for print with bleed and crop marks. Adults create the yearbook from the ⋮ menu in Memories.")),
        "card": "Children\u2019s milestones, treasures and family moments on one timeline.",
        "cta_title": "Give your family memories a shared home.",
        "cta_text": "Open Memories in Rodinka and add a first milestone or treasure. A photo, a few sentences and a date are enough.",
    },
    "documents": {
        "title": "Track passport and ID expiry for the whole family | Rodinka",
        "description": "Record passports, ID cards and other documents with their expiry dates. Rodinka reminds you in good time, so an expiring document does not surface days before a trip.",
        "og_title": "Document expiry dates you do not have to remember",
        "og_description": "Every document shows who it belongs to and when it runs out, with a reminder that arrives early enough to act on.",
        "og_alt": "An overview of family documents and their expiry dates in the Rodinka app",
        "eyebrow": "DOCUMENTS AND THEIR EXPIRY",
        "h1": "Passport and ID expiry dates for the whole family",
        "lead": "A passport cannot be renewed overnight. Yet most households discover an expiry date right after the holiday is booked. For a family of four that is eight documents and eight different dates nobody is keeping track of.",
        "problem_title": "A deadline nobody remembers in time",
        "problem": ("Documents have an awkward property: five or ten years pass between getting one and needing it again. A calendar reminder does not survive that long, the phone gets replaced and nobody reads the paper in the drawer. So expiry dates tend to be handled under pressure.", "Two pieces of information are enough \u2014 who the document belongs to and when it expires \u2014 as long as something other than your memory is watching them. Rodinka keeps them with the family rather than with one person, and speaks up before it is too late."),
        "scenarios": (("Before a holiday", "Check every passport in the household on one screen instead of going through a drawer."), ("Children\u2019s documents", "Children\u2019s passports and ID cards expire sooner than yours, and each one shows who it belongs to."), ("Not only identity documents", "A driving licence, a vehicle inspection or an insurance card \u2014 anything with an expiry date can be tracked the same way.")),
        "help_title": "How expiry tracking works in Rodinka",
        "help_intro": "Documents are available to adult family members only. The model is built around a single question: what stops being valid soon, and whose is it?",
        "steps": (("Record the document", "A name, an owner and an expiry date. The issue date and a note about where the document physically lives are optional."), ("Let it remind you", "By default a reminder arrives 180, 90, 30 and 7 days before the expiry date and on the day itself; once a document has lapsed, Rodinka nudges once a week. You can change the lead times, and reminders respect your quiet hours."), ("See where things stand", "Documents are grouped by what expires soon, what has already lapsed and what is still fine.")),
        "answers_title": "Common questions about documents and reminders",
        "answers": (("How far ahead should a document reminder arrive?", "For a passport or an ID card it helps to know several months in advance \u2014 processing takes its own time and queues get longer before the summer. Rodinka raises it early rather than in the final week."), ("Can children see the documents?", "No. Documents in Rodinka are available to adult family members only; a child account cannot open that part of the app."), ("Do I have to upload a scan of each document?", "No. A name, an owner and a date are enough to track expiry \u2014 a scan is optional. Rodinka is built to remind you of the deadline, not to replace wherever you keep the documents themselves.")),
        "card": "Passports, ID cards and other documents with expiry dates and timely reminders.",
        "cta_title": "Do not let an expiring passport surprise you at the airport.",
        "cta_text": "Add your first document with its expiry date and let Rodinka handle the reminder.",
    },
    "trips": {
        "title": "Plan family trips and holidays together | Rodinka",
        "description": "Save ideas for days out with the kids, turn them into a trip plan and let the family vote. The chosen idea lands in the calendar and the trip becomes a memory.",
        "og_title": "Family trips the whole family gets a say in",
        "og_description": "An idea backlog, trip plans, voting and the calendar — from first idea to shared memory.",
        "og_alt": "Planning family trips and voting on ideas in the Rodinka app",
        "eyebrow": "TRIPS AND HOLIDAYS",
        "h1": "Family trips, from the first idea to a shared memory",
        "lead": "The castle idea arrived in a chat, the lookout tower sits in one parent’s bookmarks and the zoo waits for “when we have time”. Rodinka gives trip ideas one place you can actually set off from — and the whole family decides where to go.",
        "problem_title": "There are plenty of ideas. They just need to last until the weekend",
        "problem": ("Trip ideas turn up at random: a link from a friend, an article, a tip at the school gate. When a free Saturday finally comes, nobody remembers where they wanted to go, and the decision starts from scratch.", "A family trip is not one person’s decision either. The children want the zoo, one parent wants a castle and the other needs to know whether it fits into a day. A shared idea backlog and a simple vote turn the argument in the car into a plan made in advance."),
        "scenarios": (("An idea from a link", "Someone sends a link to an interesting place. Paste it into Rodinka and the idea has a title, a preview and a spot on the map."), ("A free weekend", "Turn a few ideas into a trip plan with rough dates, and the family votes on what they like."), ("Back home", "Tap Been there and turn the trip into a family memory with a photo and a date.")),
        "help_title": "How Rodinka helps with family trips",
        "help_intro": "Trip ideas and plans are one place for the whole family. Everyone can see them and react; planning and adding to the calendar stay with the adults.",
        "steps": (("Save ideas as they come", "A day trip or a holiday, with a link, a place and a short note. Browse the idea backlog as cards or on a map, and when nobody can decide, Rodinka picks a random idea."), ("Build a trip plan", "A plan has a name, rough dates, an area and the ideas you picked. One idea can belong to several plans, and an active plan can be pinned to the Today screen."), ("Let the family vote", "Everyone gives each idea in the plan a vote: like, neutral or dislike. An adult then turns the chosen idea into an event in the family calendar in one step."), ("Keep what you lived", "After the trip, mark it Been there and Rodinka offers to save it as a family memory — with the title, date and place already filled in.")),
        "answers_title": "Common questions about planning family trips",
        "answers": (("How do we pick a trip everyone is happy with?", "Collect a few ideas in advance and let everyone vote. When the decision does not rest on one person, the trip is more likely to work for children and adults alike — and the debate does not move into the car."), ("Where should we keep ideas for days out with the kids?", "In one place the whole family can see. In Rodinka, pasting a link saves the idea with a preview, so ideas do not get lost in chat or in the bookmarks of one phone."), ("Does Rodinka handle itineraries, bookings or transport?", "No. A trip plan is deliberately light: dates, area, ideas and votes. There is no hour-by-hour schedule, no bookings and no tickets — but the chosen idea becomes an ordinary event in the family calendar."), ("Can children vote too?", "Yes. The whole family can see ideas and plans, and every member with their own sign-in can vote on and react to ideas in a plan. Creating, editing and adding to the calendar stay with the adults."), ("How do we remember what to pack?", "In Rodinka Pro you save a packing list as a Family scenario, for example from the ready-made Day trip or Weekend away starting points. Before you leave, turn it into a preparation, attach it to the event and let the adults tick it off together; a saved checklist works without a connection too. Each item can say who it is for and who prepares it.")),
        "card": "An idea backlog, trip plans and the whole family’s vote — from first idea to memory.",
        "cta_title": "Save the first place you would like to visit.",
        "cta_text": "Open Trip ideas in Rodinka and paste a link to somewhere you would love to go.",
    },
    "circle": {
        "title": "Family across generations: grandparents and helpers | Rodinka",
        "description": "Grandparents and other helpers can confirm pick-ups by link or in their own Rodinka calendar. Each family’s information stays separate.",
        "og_title": "Arrange pick-ups with grandparents and other helpers",
        "og_description": "Rodinka connects the generations without asking you to share your whole family life. Everyone sees only what concerns them.",
        "og_alt": "Rodinka – a family organizer for parents, children, grandparents and helpers",
        "eyebrow": "FAMILY ACROSS GENERATIONS",
        "h1": "Family across generations. Everyone sees what concerns them.",
        "lead": "Grandma does the Wednesday pick-up. On Thursday, Grandpa takes Ema to practice. Grown-up children can have a home of their own and stay in their parents’ Rodinka. Everyone sees only what concerns them.",
        "problem_title": "Help from family still gets arranged by phone",
        "problem": ("You share a calendar with your partner, but Grandma hears about a change on the phone and the nanny from a message that gets buried. By the time a parent leaves work, they often do not know whether the pick-up is really on.", "Giving grandparents the whole family calendar is not the answer either. They have a household and plans of their own, they do not want to scroll through your shopping, and you do not want to share everything. They need to see their sessions where they plan their own day, and say whether they can go."),
        "scenarios": (
            ("Tuesday swimming with Grandma", "Grandma has her own Rodinka. Her granddaughter’s swimming shows up in her own calendar, and she answers right there. Grandad and the rest of her family do not see it."),
            ("A nanny for the whole month", "The nanny signs in as a helper and sees all her sessions together in My help. She sees the children’s names only if you allow it."),
            ("Two families, one sign-in", "A grown-up child can have a home of their own and still belong to their parents’ family. They switch between the two with a tap, and each family’s information stays separate."),
        ),
        "help_title": "How Rodinka connects the generations",
        "help_intro": "Five options you can use on their own. None of them gives anyone access to your whole family unless you invite them in as a member.",
        "steps": (
            ("Companion confirmation by link", "For a session where someone outside the family takes the children, create a link and send it however you usually message. They see the title, time, place, your notes and the children’s names if you allow it. They answer “Yes, I’ll go” or “I can’t”, with a short note if they like, and you see the answer on the session. They do not need a Rodinka account."),
            ("Helpers with their own sign-in", "Someone who helps regularly can have their own account. You invite them by email, and in My help they then see only the sessions you pick them for as the companion — the title, time and place — and answer for each one whether they can go. They see the children’s names only if you allow it. You can give their access an end date or remove it at any time."),
            ("Helping from their own Rodinka", "Grandparents who have their own Rodinka can show the sessions for your family in their own calendar and on the Today screen. Only they see them, not the rest of their family. The event stays in your family: when you change the time or place, they see the change and are asked to confirm again."),
            ("One account in several families", "An account can belong to more than one family — your own household and your parents’ family, say. In each one a person has the role they actually have there, each family keeps its own information and settings, and you switch between them in the app header."),
            ("Handing a profile to a child", "When a child starts using their own email and password, you hand their profile over. Memories, milestones, chores and pocket money stay, and the password you knew stops working. The profile remains a child profile with the same rules as before."),
        ),
        "answers_title": "Questions about family across generations",
        "answers": (
            ("Can someone confirm a pick-up without an account?", "Yes. For a single pick-up, send a link to whoever is going, such as a grandparent. Regular helpers can accept an invitation with their own Rodinka account and see all their sessions in one place."),
            ("Can helpers see their sessions in their own calendar?", "Yes. Adult members of their own Rodinka can go to My help after accepting the invitation and choose a calendar, or choose not to show these sessions in a calendar. They can change the setting at any time. Only the helper sees their sessions. Someone without a family of their own in Rodinka can find them in My help."),
            ("What does a helper see?", "Only the sessions you pick them for as the companion: the title, date and time, place and whether it is confirmed, going back no more than 31 days. The names of the children they accompany only if you allow it. They never see the family calendar, activity notes, chores, shopping, messages or documents. When you remove their access, the sessions disappear for them."),
            ("What if we change a session?", "The event belongs to your family only, and a helper cannot edit it. When you change the time or place, they see the change and their earlier confirmation goes back to waiting — on the session you then see that it is waiting to be confirmed again. A cancelled session or a different companion shows up for them too."),
            ("Do the families learn anything about each other?", "No. An invitation connects one person to your family, not two families to each other. You see the email address of the account that accepted and their replies. You don’t learn whether they have their own Rodinka or where they show the sessions. The rest of their family sees nothing from yours."),
            ("How does the help end?", "You can remove access at any time, or set an end date when you invite. A helper can choose Stop helping themselves, and you will know. Ended access never comes back on its own — helping again takes a new invitation."),
            ("Who can see a companion invitation link?", "Anyone you send it to, so send it only to the person it is for. The page shows the title, date and time, the place with its address, both your names and your notes; the children’s names only if you allow it. The link stays valid until a week after the session at most, and you can cancel it at any time."),
            ("Can I belong to more than one family?", "Yes. One account can belong to several families. In one you might be a parent, in another a child or another adult. The families’ information never mixes, and you switch between them in the header. For now, notifications on one device come from the family you turned them on for."),
            ("What happens when a child starts using their own account?", "You hand the profile over with a link that works only with their confirmed email address. The whole history stays with the same profile, and the managed child sign-in you looked after stops working. The profile does not become an adult one: the family’s rules stay as they were and parents see what they saw before. Rodinka does not yet have a more independent mode for grown-up children."),
            ("Is this part of Rodinka Pro?", "No. Companion confirmation, helpers, sessions in their own calendar, several families and handing over a profile all work without Rodinka Pro."),
        ),
        "card": "Grandparents and other helpers see only their own sessions, including in their own Rodinka.",
        "cta_title": "Arrange the first pick-up or drop-off.",
        "cta_text": "Open a session in Rodinka where someone from outside the household takes the children, and pick them as the companion. Send them a link to confirm, or invite them as a helper.",
    },
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def canonical(path: str) -> str:
    for key in ("terms", "privacy"):
        for locale, legal_path in PATHS[key].items():
            if path == legal_path:
                suffix = "" if locale == "cs" else f"?lang={locale}"
                return f"{APP_URL}/{key}{suffix}"
    return f"{SITE_URL}{path}"


def og_image_url(locale: str) -> str:
    return canonical(OG_IMAGES[locale])


def localized_product_src(base_src: str, locale: str) -> str:
    if locale == "cs":
        return base_src
    return f"{base_src.removesuffix('.webp')}-{locale}.webp"


def output_path(path: str) -> Path:
    if path == "/":
        return ROOT / "index.html"
    return ROOT / path.strip("/") / "index.html"


def alternates(page_key: str) -> str:
    lines = []
    for locale in LOCALE_CODES:
        if locale not in PATHS[page_key]:
            continue
        lines.append(f'    <link rel="alternate" hreflang="{locale}" href="{canonical(PATHS[page_key][locale])}" />')
    if "cs" in PATHS[page_key]:
        lines.append(f'    <link rel="alternate" hreflang="x-default" href="{canonical(PATHS[page_key]["cs"])}" />')
    return "\n".join(lines)


def schema(page_key: str, locale: str, name: str, description: str) -> str:
    path = PATHS[page_key][locale]
    image, width, height = social_preview(page_key, locale)
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": f"{SITE_URL}/#website",
                "url": f"{SITE_URL}/",
                "name": "Rodinka",
                "description": LOCALES[locale]["site_description"],
                "inLanguage": list(LOCALE_CODES),
            },
            {
                "@type": "WebApplication",
                "@id": f"{SITE_URL}/#webapp",
                "name": "Rodinka",
                "url": APP_URL,
                "description": LOCALES[locale]["site_description"],
                "applicationCategory": "LifestyleApplication",
                "operatingSystem": "Web",
                "isPartOf": {"@id": f"{SITE_URL}/#website"},
            },
            *[
                {
                    "@type": "MobileApplication",
                    "@id": f"{SITE_URL}/#{platform}-app",
                    "name": "Rodinka",
                    "url": url,
                    "installUrl": url,
                    "operatingSystem": "iOS" if platform == "ios" else "Android",
                    "applicationCategory": "LifestyleApplication",
                    "isPartOf": {"@id": f"{SITE_URL}/#website"},
                }
                for platform, url in STORE_URLS.items()
            ],
            {
                "@type": "WebPage",
                "@id": f"{canonical(path)}#webpage",
                "url": canonical(path),
                "name": name,
                "description": description,
                "inLanguage": LOCALES[locale]["lang"],
                "isPartOf": {"@id": f"{SITE_URL}/#website"},
                "about": {"@id": f"{SITE_URL}/#webapp"},
                "primaryImageOfPage": {"@id": f"{image}#image"},
            },
            {
                "@type": "ImageObject",
                "@id": f"{image}#image",
                "url": image,
                "contentUrl": image,
                "width": width,
                "height": height,
            },
        ],
    }
    if page_key in blog.PATHS:
        webpage = next(item for item in graph["@graph"] if item["@type"] == "WebPage")
        graph["@graph"].extend(blog.schema_nodes(page_key, locale, webpage, PATHS, canonical, LOCALES[locale]["home"]))
    if page_key in COMPARE_KEYS:
        graph["@graph"].extend(comparison_schema_nodes(page_key, locale, name, description))
    if page_key in FREE_TOOL_PATHS:
        webpage = next(item for item in graph["@graph"] if item["@type"] == "WebPage")
        graph["@graph"].extend(ft.schema_nodes(page_key, locale, webpage, canonical))
    proof = PRODUCT_PROOFS.get(page_key)
    if proof:
        proof_url = canonical(localized_product_src(proof["src"], locale))
        webpage = next(item for item in graph["@graph"] if item.get("@type") == "WebPage")
        webpage["associatedMedia"] = {"@id": f"{proof_url}#product-image"}
        graph["@graph"].append(
            {
                "@type": "ImageObject",
                "@id": f"{proof_url}#product-image",
                "url": proof_url,
                "contentUrl": proof_url,
                "encodingFormat": "image/webp",
                "width": PRODUCT_IMAGE_WIDTH,
                "height": PRODUCT_IMAGE_HEIGHT,
                "name": proof["alt"][locale],
                "caption": proof["caption"][locale],
                "inLanguage": LOCALES[locale]["lang"],
            }
        )
    return json.dumps(graph, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def analytics_head() -> str:
    return f'''    <!-- Consent Mode defaults must be queued before Google Tag Manager loads. -->
    <script>
      window.dataLayer = window.dataLayer || [];
      window.gtag = window.gtag || function() {{ window.dataLayer.push(arguments); }};
      window.rodinkaConsent = {{ key: "{CONSENT_STORAGE_KEY}", version: {CONSENT_VERSION}, analytics: "denied" }};
      (function () {{
        var analyticsConsent = "denied";
        try {{
          var savedConsent = JSON.parse(window.localStorage.getItem(window.rodinkaConsent.key));
          if (savedConsent && savedConsent.version === window.rodinkaConsent.version &&
              (savedConsent.analytics === "granted" || savedConsent.analytics === "denied")) {{
            analyticsConsent = savedConsent.analytics;
          }}
        }} catch (error) {{}}
        window.rodinkaConsent.analytics = analyticsConsent;
        window.gtag("consent", "default", {{
          analytics_storage: analyticsConsent,
          ad_storage: "denied",
          ad_user_data: "denied",
          ad_personalization: "denied"
        }});
      }})();
    </script>
    <!-- Google Tag Manager -->
    <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
    new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
    j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
    'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
    }})(window,document,'script','dataLayer','{GTM_CONTAINER_ID}');</script>
    <!-- End Google Tag Manager -->'''


def analytics_body() -> str:
    return f'''    <!-- Google Tag Manager (noscript) -->
    <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_CONTAINER_ID}"
    height="0" width="0" style="display:none;visibility:hidden" title="Google Tag Manager"></iframe></noscript>
    <!-- End Google Tag Manager (noscript) -->'''


def consent_panel(locale: str) -> str:
    cfg = LOCALES[locale]
    return f'''    <section class="cookie-consent" data-cookie-consent hidden role="region" aria-live="polite" aria-labelledby="cookie-consent-title" aria-describedby="cookie-consent-description">
      <div class="cookie-consent-copy">
        <h2 id="cookie-consent-title">{esc(cfg["consent_title"])}</h2>
        <p id="cookie-consent-description">{esc(cfg["consent_text"])}</p>
      </div>
      <div class="cookie-consent-actions">
        <button class="consent-button consent-allow" type="button" data-consent-choice="granted">{esc(cfg["consent_allow"])}</button>
        <button class="consent-button consent-reject" type="button" data-consent-choice="denied">{esc(cfg["consent_reject"])}</button>
      </div>
    </section>'''


def social_preview(page_key: str, locale: str) -> tuple[str, int, int]:
    edition = ft.tool_edition(page_key, locale)
    if edition:
        return canonical(edition.sample), 640, 480
    if photo := blog.story_photo(page_key):
        return canonical(photo.share), *blog.PHOTO_SIZE
    return og_image_url(locale), OG_IMAGE_WIDTH, OG_IMAGE_HEIGHT


def head(page_key: str, locale: str, data: dict) -> str:
    cfg = LOCALES[locale]
    path = PATHS[page_key][locale]
    image, image_width, image_height = social_preview(page_key, locale)
    edition = ft.tool_edition(page_key, locale)
    image_alt = edition.sample_alt if edition else data["og_alt"]
    other_locales = "\n".join(
        f'    <meta property="og:locale:alternate" content="{LOCALES[other]["og_locale"]}" />'
        for other in LOCALE_CODES if other != locale and other in PATHS[page_key]
    )
    tool_style = (
        f'    <link rel="stylesheet" href="{ft.ASSETS}tools.css?v={ASSET_VERSION}" />\n'
        if page_key in FREE_TOOL_PATHS else ""
    )
    if page_key in blog.PATHS:
        tool_style += '    <link rel="stylesheet" href="/assets/blog/blog.css?v=2" />\n'
    return f'''  <head>
    <meta charset="UTF-8" />
    <meta name="format-detection" content="telephone=no" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
{analytics_head()}
    <title>{esc(data["title"])}</title>
    <meta name="description" content="{esc(data["description"])}" />
    <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" />
    <meta name="color-scheme" content="light dark" />
    <meta name="theme-color" content="#fffdf8" />
    <script>
      (function () {{
        var choice;
        try {{ choice = localStorage.getItem('rodinka_theme'); }} catch (error) {{}}
        var dark = choice === 'dark' || (choice !== 'light' && matchMedia('(prefers-color-scheme: dark)').matches);
        document.documentElement.dataset.theme = dark ? 'dark' : 'light';
        document.querySelector('meta[name="theme-color"]').content = dark ? '#282b24' : '#fffdf8';
      }})();
    </script>
    <meta name="application-name" content="Rodinka" />
    <link rel="canonical" href="{canonical(path)}" />
{alternates(page_key)}
    <meta property="og:title" content="{esc(data["og_title"])}" />
    <meta property="og:description" content="{esc(data["og_description"])}" />
    <meta property="og:type" content="{"article" if page_key in (*VS_KEYS, "best") or page_key.startswith(blog.PREFIX) else "website"}" />
    <meta property="og:url" content="{canonical(path)}" />
    <meta property="og:site_name" content="Rodinka" />
    <meta property="og:locale" content="{cfg["og_locale"]}" />
{other_locales}
    <meta property="og:image" content="{image}" />
    <meta property="og:image:width" content="{image_width}" />
    <meta property="og:image:height" content="{image_height}" />
    <meta property="og:image:alt" content="{esc(image_alt)}" />
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="{esc(data["og_title"])}" />
    <meta name="twitter:description" content="{esc(data["og_description"])}" />
    <meta name="twitter:image" content="{image}" />
    <meta name="twitter:image:alt" content="{esc(image_alt)}" />
    <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
    <link rel="icon" href="/favicon-96.png" type="image/png" sizes="96x96" />
    <link rel="apple-touch-icon" href="/apple-touch-icon.png" sizes="180x180" />
    <link rel="preload" href="{MANROPE_WOFF2}" as="font" type="font/woff2" crossorigin />
    <link rel="stylesheet" href="/styles.css?v={ASSET_VERSION}" />
{tool_style}    <script>document.documentElement.classList.add('js');</script>
    <script type="application/ld+json">{schema(page_key, locale, data["title"], data["description"])}</script>
  </head>'''


# ---------------------------------------------------------------------------
# Brand and icons. Both are ports of the app, not look-alikes: the family mark
# is Rodinka/src/utils/familyMark.ts drawn with the same petal geometry, and the
# four navigation glyphs are the app's own navigation icons.

FAMILY_MARK_BOX = 64
STATIC_FAMILY_MARK_COLORS = ("#e9785e", "#f2c85b", "#8bc6ad")


def _num(value: float) -> str:
    text = f"{value:.3f}".rstrip("0").rstrip(".")
    return "0" if text in ("", "-0") else text


def _clamp(value: float, low: float, high: float) -> float:
    return min(high, max(low, value))


def static_family_mark_slots() -> list[dict]:
    scale = 1.355
    widths = [value * scale for value in (11, 12, 11)]
    heights = [value * scale for value in (18, 27, 21)]
    rotations = (-14, 0, 12)
    gap = 2 * scale
    cursor = FAMILY_MARK_BOX / 2 - (sum(widths) + gap * 2) / 2
    slots = []
    for width, height, rotation in zip(widths, heights, rotations):
        slots.append({"cx": cursor + width / 2, "cy": FAMILY_MARK_BOX / 2, "width": width, "height": height, "rotation": rotation})
        cursor += width + gap
    return slots


def family_mark_slots(roles: list[str]) -> list[dict]:
    """createFamilyMarkSlots(): one petal per person, adults a little taller."""
    total = max(1, len(roles))
    width = _clamp(54 / (1 + (total - 1) * 1.16), 9.5, 15.5)
    step = min(width * 1.16, (54 - width) / (total - 1)) if total > 1 else 0
    tallest = _clamp(width * 2.6, 28, 42)
    first = FAMILY_MARK_BOX / 2 - (width + step * (total - 1)) / 2 + width / 2
    center = (total - 1) / 2
    spread = center or 1
    wobble = (0, 0.04, -0.03, 0.02, -0.04, 0.03, -0.02, 0.05)
    role_height = {"parent": 1.06, "child": 0.9}
    slots = []
    for index, role in enumerate(roles):
        offset = (index - center) / spread
        height = tallest * (1 - 0.24 * abs(offset)) * role_height[role] * (1 + wobble[index % len(wobble)])
        slots.append({"cx": first + step * index, "cy": FAMILY_MARK_BOX / 2, "width": width, "height": _clamp(height, tallest * 0.6, 42), "rotation": 13 * offset})
    return slots


def _bounds(slots: list[dict]) -> tuple[float, float]:
    lefts, rights = [], []
    for slot in slots:
        radians = math.radians(abs(slot["rotation"]))
        half = (slot["width"] * math.cos(radians) + slot["height"] * math.sin(radians)) / 2
        lefts.append(slot["cx"] - half)
        rights.append(slot["cx"] + half)
    return min(lefts), max(rights)


def family_mark_row(roles: list[str], pets: int) -> tuple[list[dict], list[dict]]:
    """layoutFamilyMarkRow(): the people, then at most two smaller pet petals."""
    members = family_mark_slots(roles)
    pets = min(max(0, pets), 2)
    if not pets:
        return members, []
    box = FAMILY_MARK_BOX / 2
    member_width = members[0]["width"]

    def compose(scale: float) -> tuple[list[dict], list[dict]]:
        scaled = [dict(slot, cx=box + (slot["cx"] - box) * scale, width=slot["width"] * scale, height=slot["height"] * scale) for slot in members]
        cursor = _bounds(scaled)[1]
        tallest = max(slot["height"] for slot in scaled)
        pet_slots = []
        for index in range(pets):
            width = member_width * 0.48 * scale
            height = tallest * (0.5, 0.38)[index]
            rotation = (5, 7)[index]
            radians = math.radians(rotation)
            half = (width * math.cos(radians) + height * math.sin(radians)) / 2
            cx = cursor + member_width * 0.16 * scale + half
            cursor = cx + half
            pet_slots.append({"cx": cx, "cy": box, "width": width, "height": height, "rotation": rotation})
        return scaled, pet_slots

    scaled, pet_slots = compose(1)
    left, right = _bounds(scaled + pet_slots)
    scale = min(1, 60 / (right - left))
    if scale < 1:
        scaled, pet_slots = compose(scale)
    left, right = _bounds(scaled + pet_slots)
    shift = box - (left + right) / 2
    return [dict(slot, cx=slot["cx"] + shift) for slot in scaled], [dict(slot, cx=slot["cx"] + shift) for slot in pet_slots]


def _petal(slot: dict, fill: str, extra: str = "") -> str:
    half_width, half_height = slot["width"] / 2, slot["height"] / 2
    corner_x, corner_y = slot["width"] * 0.45, slot["height"] * 0.45
    left, right, bottom = -half_width, half_width, half_height
    path = (
        f"M {_num(left)} 0 A {_num(half_width)} {_num(half_height)} 0 0 1 {_num(right)} 0 "
        f"L {_num(right)} {_num(bottom - corner_y)} A {_num(corner_x)} {_num(corner_y)} 0 0 1 {_num(right - corner_x)} {_num(bottom)} "
        f"L {_num(left + corner_x)} {_num(bottom)} A {_num(corner_x)} {_num(corner_y)} 0 0 1 {_num(left)} {_num(bottom - corner_y)} Z"
    )
    return f'<path d="{path}" transform="translate({_num(slot["cx"])} {_num(slot["cy"])}) rotate({_num(slot["rotation"])})" fill="{fill}"{extra}/>'


def family_mark(slots: list[dict], fills: list[str], pet_slots: list[dict] | None = None) -> str:
    petals = "".join(_petal(slot, fill) for slot, fill in zip(slots, fills))
    petals += "".join(_petal(slot, "var(--text-muted)", ' opacity=".55"') for slot in pet_slots or [])
    return f'<svg class="family-mark" viewBox="0 0 64 64" aria-hidden="true" focusable="false">{petals}</svg>'


STATIC_MARK = family_mark(static_family_mark_slots(), list(STATIC_FAMILY_MARK_COLORS))

# The illustrative household the homepage draws: two adults, two children and a
# dog, in member identity colours. Only ever decorative (aria-hidden).
DEMO_FAMILY = (
    ("Martin", "MA", "parent", "var(--member-blue)"),
    ("Klára", "KL", "parent", "var(--member-coral)"),
    ("Ema", "EM", "child", "var(--member-honey)"),
    ("Tobiáš", "TO", "child", "var(--member-mint)"),
)
DEMO_FILLS = [member[3] for member in DEMO_FAMILY]
DEMO_MARK = family_mark(family_mark_slots([member[2] for member in DEMO_FAMILY]), DEMO_FILLS)
_PORTRAIT_SLOTS, _PORTRAIT_PETS = family_mark_row([member[2] for member in DEMO_FAMILY], 1)
DEMO_PORTRAIT = family_mark(_PORTRAIT_SLOTS, DEMO_FILLS, _PORTRAIT_PETS)

ICONS = {
    "social-instagram": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/>',
    "social-facebook": '<path d="M14 22v-9h3l.5-4H14V7c0-1.1.3-2 2-2h2V1.4A26 26 0 0 0 15 1c-3 0-5 1.8-5 5v3H7v4h3v9Z" fill="currentColor" stroke="none"/>',
    "social-youtube": '<rect x="2" y="5" width="20" height="14" rx="4"/><path d="m10 9 5 3-5 3Z" fill="currentColor" stroke="none"/>',
    # The app's navigation glyphs (Rodinka/src/components/icons/navigation).
    "today": '<path d="M4.75 10.25 12 4.5l7.25 5.75V18c0 .97-.78 1.75-1.75 1.75h-11c-.97 0-1.75-.78-1.75-1.75v-7.75Z"/><path d="M9.5 19.75v-5h5v5"/><circle cx="18.6" cy="6.1" r="1.7" fill="var(--nav-icon-accent)" stroke="none"/>',
    "calendar": '<rect x="4.25" y="5.75" width="15.5" height="14" rx="3.2"/><path d="M7.75 3.9v3.45M16.25 3.9v3.45M4.9 9.5h14.2"/><rect x="9.2" y="12.2" width="5.6" height="4.8" rx="1.4" fill="var(--nav-icon-accent)" stroke="none"/>',
    "memories": '<path d="M7.6 5.35h9.15a2.85 2.85 0 0 1 2.85 2.85v7.3"/><rect x="4.4" y="8" width="13.2" height="11.4" rx="2.9"/><path d="M11 15.9c-2.05-1.35-3.05-2.4-3.05-3.5a1.7 1.7 0 0 1 3.05-1 1.7 1.7 0 0 1 3.05 1c0 1.1-1 2.15-3.05 3.5Z" stroke="var(--nav-icon-accent)" stroke-width="1.5"/>',
    "planning": '<rect x="5" y="3.75" width="14" height="16.5" rx="3.2"/><path d="m8.3 8.65 1.15 1.15 2.1-2.1" stroke="var(--nav-icon-accent)" stroke-width="2"/><path d="M13.35 8.75h2.75"/><path d="m8.3 13 1.15 1.15 2.1-2.1" stroke="var(--nav-icon-accent)" stroke-width="2"/><path d="M13.35 13.1h2.75M8.3 17.35h7.8"/>',
    # Module glyphs in the same 24-unit, 1.9 stroke language.
    "chores": '<rect x="4.5" y="4.5" width="15" height="15" rx="4"/><path d="m8.6 12.2 2.3 2.3 4.6-4.9"/>',
    "shopping": '<path d="M4.5 9.5h15l-1.5 8.2a2.2 2.2 0 0 1-2.2 1.8H8.2A2.2 2.2 0 0 1 6 17.7L4.5 9.5Z"/><path d="m9 9.5 2.2-5M15 9.5l-2.2-5M9.5 13.5v2.5M14.5 13.5v2.5"/>',
    "school": '<path d="M7 9.5a5 5 0 0 1 10 0v9a1.5 1.5 0 0 1-1.5 1.5h-7A1.5 1.5 0 0 1 7 18.5v-9Z"/><path d="M10 4.6h4M9.5 13h5v3.5h-5z"/>',
    "trips": '<path d="M9 5.5 4.5 7.2v11.3L9 16.8l6 1.7 4.5-1.7V5.5L15 7.2 9 5.5Z"/><path d="M9 5.5v11.3M15 7.2v11.3"/>',
    "documents": '<rect x="3.5" y="5.5" width="17" height="13" rx="2.6"/><circle cx="9" cy="11" r="2"/><path d="M6.4 15.6c.6-1.2 1.5-1.8 2.6-1.8s2 .6 2.6 1.8M14 10h3.5M14 13.3h3.5"/>',
    "meals": '<path d="M4.5 11h15v4.5a4 4 0 0 1-4 4h-7a4 4 0 0 1-4-4V11Z"/><path d="M3 11h18M9.2 7.6c0-1 .8-1.3.8-2.3M13 7.6c0-1 .8-1.3.8-2.3"/>',
    "sparkle": '<path d="M12 4.5 13.6 9l4.4 1.5-4.4 1.6L12 16.5l-1.6-4.4L6 10.5 10.4 9 12 4.5Z"/><path d="M18 16.2v3.2M16.4 17.8h3.2"/>',
    "child": '<circle cx="12" cy="12" r="7.8"/><path d="M9 13.8c.8.9 1.8 1.4 3 1.4s2.2-.5 3-1.4M9.4 10h.01M14.6 10h.01"/>',
    "chat": '<path d="M5 7a2.5 2.5 0 0 1 2.5-2.5h9A2.5 2.5 0 0 1 19 7v6.5a2.5 2.5 0 0 1-2.5 2.5H11l-4 3.5V16a2 2 0 0 1-2-2V7Z"/><path d="M9 9.5h6M9 12.5h4"/>',
    "health": '<path d="M12 19.5s-7.2-4.3-7.2-9.4A3.9 3.9 0 0 1 12 7.9a3.9 3.9 0 0 1 7.2 2.2c0 5.1-7.2 9.4-7.2 9.4Z"/><path d="M8 12.6h2l1.1-2 1.8 3.8 1.1-1.8h2"/>',
    "lock": '<rect x="5" y="10.5" width="14" height="9.5" rx="2.6"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5M12 14.2v2.3"/>',
    "shield": '<path d="M12 4 5.5 6.6v5c0 4 2.8 7 6.5 8.4 3.7-1.4 6.5-4.4 6.5-8.4v-5L12 4Z"/><path d="m9.2 12 2 2 3.8-4"/>',
    "image": '<rect x="4" y="5" width="16" height="14" rx="3"/><circle cx="9" cy="10" r="1.6"/><path d="m5 17 4.5-4 3 2.5 2.5-2 4 3.5"/>',
    "offline": '<path d="M5 9.6a10.4 10.4 0 0 1 14 0M7.8 12.7a6.4 6.4 0 0 1 8.4 0M10.5 15.7a2.4 2.4 0 0 1 3 0M12 19h.01"/>',
    "languages": '<path d="M4.5 6.2h9M9 4.2v2c0 4-2.2 7-4.5 8.5M6.6 10.2c1.3 2 3.3 3.5 5.4 4.4"/><path d="m13 20 3.5-8 3.5 8M14.2 17.4h4.6"/>',
    "bell": '<path d="M6.5 16.5V11a5.5 5.5 0 0 1 11 0v5.5l1.5 1.5H5l1.5-1.5Z"/><path d="M10 20.5a2 2 0 0 0 4 0"/>',
    "devices": '<rect x="3.5" y="5" width="12.5" height="9.5" rx="2"/><path d="M7 19h5.5M9.75 14.5V19"/><rect x="16" y="9" width="5" height="10.5" rx="1.6"/>',
    "box": '<path d="M4.5 8 12 4.5 19.5 8v8L12 19.5 4.5 16V8Z"/><path d="M4.5 8 12 11.5 19.5 8M12 11.5v8"/>',
    "confirm": '<circle cx="12" cy="12" r="8"/><path d="m8.4 12.3 2.4 2.4 4.8-5"/>',
    "people": '<circle cx="9" cy="8.5" r="3"/><path d="M3.8 19c.6-3 2.6-4.8 5.2-4.8s4.6 1.8 5.2 4.8"/><circle cx="16.6" cy="9.6" r="2.4"/><path d="M15.6 14.4c2.4-.2 4.2 1.4 4.7 4.1"/>',
    "homes": '<path d="M3.5 11.2 8 7.5l4.5 3.7V19h-9v-7.8Z"/><path d="M12.5 9.6 16 6.8l4.5 3.7V19h-8"/><path d="M6.5 19v-3.5h3V19"/>',
    "sprout": '<path d="M12 20v-8"/><path d="M12 12c0-3.6-2.4-5.8-6.5-5.8 0 3.8 2.4 5.8 6.5 5.8Z"/><path d="M12 10.5c0-3 2-5 5.6-5 0 3.2-2 5-5.6 5Z"/><path d="M8 20h8"/>',
    "compare": '<rect x="3.5" y="5" width="7.5" height="14" rx="2.2"/><rect x="13" y="5" width="7.5" height="14" rx="2.2"/><path d="M6 9.5h2.5M6 13h2.5M15.5 9.5h2.5M15.5 13h2.5"/>',
    "gift": '<rect x="4" y="9" width="16" height="11" rx="2.2"/><path d="M3.5 9h17M12 9v11"/><path d="M12 9c-1.6-3.2-5.4-3.4-5.4-1.2C6.6 9 9.2 9 12 9Zm0 0c1.6-3.2 5.4-3.4 5.4-1.2 0 1.2-2.6 1.2-5.4 1.2Z"/>',
}


def icon(name: str) -> str:
    return (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{ICONS[name]}</svg>'
    )


def tone_icon(tone: str, name: str) -> str:
    return f'<span class="tone-icon" data-tone="{tone}" aria-hidden="true">{icon(name)}</span>'


# Module tone and glyph per topic page: the category token the app uses for that
# module, so a page reads in the same colour as the screen it describes.
TOPIC_TONES = {
    "planner": ("activities", "planning"),
    "calendar": ("calendar", "calendar"),
    "shopping": ("family", "shopping"),
    "chores": ("tasks", "chores"),
    "meals": ("meals", "meals"),
    "trips": ("travel", "trips"),
    "memories": ("memories", "memories"),
    "documents": ("documents", "documents"),
    "baby": ("memories", "child"),
    "app": ("calendar", "today"),
    "circle": ("activities", "people"),
}


# ---------------------------------------------------------------------------
# Page chrome

def language_switcher(page_key: str, locale: str) -> str:
    label, name = LANGUAGE_SWITCH[locale]
    links = []
    for code in LOCALE_CODES:
        _, option = LANGUAGE_SWITCH[code]
        current = ' aria-current="page"' if code == locale else ""
        path = PATHS[page_key].get(code, PATHS["home"][code])
        href = canonical(path) if page_key in LEGAL_KEYS else path
        links.append(f'<li><a href="{href}" lang="{code}" hreflang="{code}"{current}>{esc(option)}</a></li>')
    accessible_label = esc(f'{LOCALES[locale]["language_label"]} ({name})')
    return (
        f'<details class="language-switcher"><summary aria-label="{accessible_label}">{esc(label)}</summary>'
        f'<ul class="language-options" role="list">{"".join(links)}</ul></details>'
    )


NAV_KEYS = ("calendar", "chores", "shopping", "meals", "trips", "memories")


def store_buttons(locale: str, placement: str) -> str:
    download, web, _, apple, google = STORE_COPY[locale]
    badges = "".join(
        f'<a class="store-badge store-badge--{platform}" href="{STORE_URLS[platform]}" '
        f'data-store-platform="{platform}" data-analytics-location="{placement}">'
        f'<img src="/assets/stores/{asset}-{locale}.{extension}" alt="{esc(label)}" '
        f'width="{width}" height="{height}" /></a>'
        for platform, asset, extension, label, width, height in (
            ("ios", "apple", "svg", apple, "119.66407", 40),
            ("android", "google", "png", google, 646, 250),
        )
    )
    return (f'<div class="store-cta"><div class="store-buttons" role="group" aria-label="{esc(download)}">{badges}</div>'
            f'<a class="web-app-link" href="{APP_URL}" data-analytics-location="{placement}">{esc(web)}</a></div>')


def site_header(page_key: str, locale: str) -> str:
    cfg = LOCALES[locale]
    current = ' aria-current="page"'
    links = "".join(
        f'<a href="{PATHS[key][locale]}"{current if key == page_key else ""}>{esc(cfg["nav"][key])}</a>'
        for key in NAV_KEYS
    )
    if locale in FREE_TOOL_PATHS.get(ft.CATALOG_KEY, {}):
        state = current if page_key == ft.CATALOG_KEY else ""
        links += f'<a href="{PATHS[ft.CATALOG_KEY][locale]}"{state}>{esc(ft.CATALOG[locale]["nav"])}</a>'
    return f'''    <a class="skip-link" href="#main">{esc(cfg["skip"])}</a>
    <header class="site-header">
      <div class="site-header-inner">
        <a class="brand" href="{cfg["home_path"]}" aria-label="Rodinka, {esc(cfg["home"])}">{STATIC_MARK}<span>Rodinka</span></a>
        <button class="menu-button" type="button" aria-label="{esc(cfg["menu"])}" aria-expanded="false" aria-controls="main-navigation"><span></span><span></span></button>
        <nav class="nav" id="main-navigation" aria-label="{esc(cfg["primary_nav"])}">
          {links}
          <a class="nav-download" href="#download">{esc(STORE_COPY[locale][0])}</a><a class="nav-login" href="{APP_URL}" data-analytics-location="header">{esc(STORE_COPY[locale][2])}</a>
          <div class="nav-preferences">
            {language_switcher(page_key, locale)}
            <button class="theme-switcher" type="button" data-theme-switch data-light-label="{esc(cfg['theme_light_label'])}" data-dark-label="{esc(cfg['theme_dark_label'])}" aria-label="{esc(cfg['theme_dark_label'])}" aria-pressed="false"><svg class="theme-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.5 14.5A8.5 8.5 0 0 1 9.5 3.5 8.5 8.5 0 1 0 20.5 14.5Z"/></svg><svg class="theme-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42"/></svg></button>
          </div>
        </nav>
      </div>
    </header>'''


FOOTER_KEYS = ("planner", "calendar", "chores", "shopping", "meals", "trips", "memories", "documents", "baby", "circle")


def site_footer(locale: str) -> str:
    cfg = LOCALES[locale]
    founder_link = f'<li><a href="{PATHS["founder"][locale]}">{esc(founder.COPY[locale][0])}</a></li>'
    feature_links = "".join(f'<li><a href="{PATHS[key][locale]}">{esc(LLMS_LABELS[locale][key])}</a></li>' for key in FOOTER_KEYS)
    if locale in FREE_TOOL_PATHS.get(ft.CATALOG_KEY, {}):
        feature_links += f'<li><a href="{PATHS[ft.CATALOG_KEY][locale]}">{esc(ft.CATALOG[locale]["title"])}</a></li>'
    social_links = "".join(
        f'<li><a class="footer-social-link" href="{esc(url)}" target="_blank" rel="noopener noreferrer">'
        f'{icon(glyph)}<span>{esc(name)}</span><span class="visually-hidden"> ({esc(cfg["new_tab"])})</span></a></li>'
        for name, url, glyph in SOCIAL_PROFILES
    )
    footer_legal_links = "".join(
        f'<li><a href="{esc(info_link(key, locale)[0])}">{esc(INFO_COMMON[locale]["links"][key])}</a></li>'
        for key in ("pricing", "refunds", "terms", "privacy")
    )
    return f'''    <footer class="site-footer" id="download">
      <div class="footer-download"><h2>{esc(STORE_COPY[locale][0])}</h2>{store_buttons(locale, "footer")}</div>
      <div class="site-footer-inner">
        <div class="footer-brand">
          <a class="brand" href="{cfg["home_path"]}">{STATIC_MARK}<span>Rodinka</span></a><span class="serif">{esc(cfg["claim"])}</span><p>{esc(cfg["footer_text"])}</p>
          <div class="footer-social" role="group" aria-labelledby="footer-social-heading">
            <h2 id="footer-social-heading">{esc(cfg["social_heading"])}</h2>
            <ul role="list">{social_links}</ul>
          </div>
        </div>
        <nav class="footer-nav" aria-label="{esc(cfg["features"])}"><h2>{esc(cfg["features"])}</h2><ul>{feature_links}</ul></nav>
        <nav class="footer-nav" aria-label="{esc(cfg["about"])}"><h2>{esc(cfg["about"])}</h2><ul><li><a href="{PATHS["app"][locale]}">{esc(cfg["app_label"])}</a></li>{founder_link}<li><a href="{APP_URL}" data-analytics-location="footer">{esc(STORE_COPY[locale][2])}</a></li><li><a href="{cfg["home_path"]}#rodinka-pro">Rodinka Pro</a></li><li><a href="{PATHS["compare"][locale]}">{esc(LLMS_LABELS[locale]["compare"])}</a></li><li><button class="footer-link" type="button" data-cookie-settings>{esc(cfg["cookie_settings"])}</button></li></ul></nav>
        <nav class="footer-nav" aria-label="{esc(INFO_COMMON[locale]["legal_kicker"].capitalize())}"><h2>{esc(INFO_COMMON[locale]["legal_kicker"].capitalize())}</h2><ul>{footer_legal_links}</ul></nav>
      </div>
      <p class="copyright">{esc(cfg["copyright"])}</p>
    </footer>'''


def page_shell(page_key: str, locale: str, data: dict, main: str) -> str:
    tool_script = (
        f'    <script type="module" src="{ft.ASSETS}page.mjs?v={ASSET_VERSION}"></script>\n'
        if page_key in FREE_TOOL_PATHS else ""
    )
    blog_script = '    <script defer src="/assets/blog/archive.js?v=1"></script>\n' if page_key == blog.ARCHIVE else ""
    return f'''<!doctype html>
<html lang="{locale}">
{head(page_key, locale, data)}
  <body>
{analytics_body()}
{site_header(page_key, locale)}
    <main id="main">
{main}
    </main>
{site_footer(locale)}
{consent_panel(locale)}
    <script src="/script.js?v={ASSET_VERSION}" defer></script>
{tool_script}{blog_script}  </body>
</html>
'''


# ---------------------------------------------------------------------------
# Product proof: real screenshots where the repository has them, and drawings of
# the app's own components where it does not (always aria-hidden, with the same
# information in visible text next to them).

def product_figure(page_key: str, locale: str) -> str:
    proof = PRODUCT_PROOFS[page_key]
    src = localized_product_src(proof["src"], locale)
    return f'''<figure class="proof-figure">
          <img class="proof-image" src="{src}" width="{PRODUCT_IMAGE_WIDTH}" height="{PRODUCT_IMAGE_HEIGHT}" loading="lazy" decoding="async" alt="{esc(proof["alt"][locale])}" />
          <figcaption>{esc(proof["caption"][locale])}</figcaption>
        </figure>'''


def trip_mock(locale: str) -> str:
    mock = TRIP_MOCK[locale]
    tips = ""
    mine, pinned = ' class="is-mine"', ' class="is-pinned"'
    for index, (title, place, votes) in enumerate(mock["tips"]):
        selected = index == 0
        vote_pills = "".join(
            f'<span{mine if selected and slot == 0 else ""}>{symbol} {count}</span>'
            for slot, (symbol, count) in enumerate(zip(("👍", "😐", "👎"), votes))
        )
        badge = f'<span class="mock-tip-badge">{esc(mock["selected"])}</span>' if selected else ""
        tips += f'<div class="mock-tip{" is-selected" if selected else ""}"><div class="mock-tip-head"><div><strong>{esc(title)}</strong><small>{esc(place)}</small></div>{badge}</div><div class="mock-votes">{vote_pills}</div></div>'
    pills = "".join(f'<span{pinned if index == len(mock["pills"]) - 1 else ""}>{esc(pill)}</span>' for index, pill in enumerate(mock["pills"]))
    return f'''<figure class="app-mock">
          <div aria-hidden="true"><div class="mock-card"><p class="mock-kicker">{esc(mock["kicker"])}</p><p class="mock-title">{esc(mock["title"])}</p><div class="mock-pills">{pills}</div><p class="mock-note"><b>{esc(HOME_NOVAK[locale]["names"]["mama"])}:</b> {esc(mock["note"])}</p><div class="mock-tips">{tips}</div></div></div>
          <figcaption class="mock-caption">{esc(mock["caption"])}</figcaption>
        </figure>'''


def invite_mock(locale: str) -> str:
    """The companion invitation page and the confirmed session it leads to."""
    mock = INVITE_MOCK[locale]
    rows = "".join(f'<div><dt>{esc(label)}</dt><dd>{esc(value)}</dd></div>' for label, value in mock["rows"])
    time, title, meta, chip = mock["echo"]
    return f'''<figure class="app-mock invite-mock">
          <div aria-hidden="true"><div class="invite-card"><p class="invite-kicker">{esc(mock["kicker"])}</p><p class="invite-greeting">{esc(mock["greeting"])}</p><p class="invite-by">{esc(mock["invited_by"])}</p><p class="invite-title">{esc(mock["title"])}</p><dl class="invite-rows">{rows}</dl><div class="invite-actions"><span class="invite-button is-primary">{esc(mock["confirm"])}</span><span class="invite-button">{esc(mock["decline"])}</span></div><p class="invite-privacy">{esc(mock["privacy"])}</p></div><p class="invite-echo-label">{esc(mock["echo_label"])}</p><div class="invite-echo"><span class="invite-echo-time">{esc(time)}</span><span class="invite-echo-text"><strong>{esc(title)}</strong><small>{esc(meta)}</small></span><span class="invite-chip">{icon("confirm")}{esc(chip)}</span></div></div>
          <figcaption class="mock-caption">{esc(mock["caption"])}</figcaption>
        </figure>'''


def escort_mock(locale: str) -> str:
    """Grandma's own Today screen with an escort she was asked to do for another family."""
    mock = ESCORT_MOCK[locale]
    own_time, own_title, own_meta = mock["own"]
    time, title, meta = mock["escort"]
    next_time, next_title, next_meta, next_chip = mock["next"]
    return f'''<figure class="app-mock escort-mock">
          <div aria-hidden="true"><p class="escort-screen"><strong>{esc(mock["screen"])}</strong><span>{esc(mock["family"])}</span></p><div class="invite-echo"><span class="invite-echo-time">{esc(own_time)}</span><span class="invite-echo-text"><strong>{esc(own_title)}</strong><small>{esc(own_meta)}</small></span></div><p class="invite-echo-label">{esc(mock["section"])}</p><div class="escort-card"><div class="escort-head"><span class="invite-echo-time">{esc(time)}</span><span class="invite-echo-text"><strong>{esc(title)}</strong><small>{esc(meta)}</small></span></div><p class="escort-state">{esc(mock["state"])}</p><div class="invite-actions"><span class="invite-button is-primary">{esc(mock["yes"])}</span><span class="invite-button">{esc(mock["no"])}</span></div></div><div class="invite-echo escort-next"><span class="invite-echo-time">{esc(next_time)}</span><span class="invite-echo-text"><strong>{esc(next_title)}</strong><small>{esc(next_meta)}</small></span><span class="invite-chip">{icon("confirm")}{esc(next_chip)}</span></div><p class="invite-privacy">{esc(mock["privacy"])}</p></div>
          <figcaption class="mock-caption">{esc(mock["caption"])}</figcaption>
        </figure>'''


def render_direct_answer(page_key: str, locale: str) -> str:
    question, answer = DIRECT_ANSWERS[locale][page_key]
    if page_key in PRODUCT_PROOFS:
        figure = product_figure(page_key, locale)
    elif page_key == "trips":
        figure = trip_mock(locale)
    elif page_key == "circle":
        figure = escort_mock(locale)
    else:
        figure = ""
    modifier = "" if figure else " proof-section--text"
    figure_markup = f"\n        {figure}" if figure else ""
    return f'''      <section class="proof-section direct-answer{modifier}" aria-labelledby="direct-answer-{page_key}">
        <div class="proof-copy">
          <p class="section-kicker">{DIRECT_ANSWER_LABELS[locale]}</p>
          <h2 id="direct-answer-{page_key}">{esc(question)}</h2>
          <p>{esc(answer)}</p>
        </div>{figure_markup}
      </section>'''


def render_focus(locale: str) -> str:
    data = HOME_FOCUS[locale]
    cfg = LOCALES[locale]
    cards = ""
    for tone, glyph, title, text, chips, links in data["cards"]:
        chip_items = "".join(f"<li>{esc(chip)}</li>" for chip in chips)
        link_items = "".join(f'<a class="card-link" href="{PATHS[key][locale]}">{esc(label)} <span aria-hidden="true">→</span></a>' for key, label in links)
        cards += f'<article class="focus-card reveal" data-tone="{tone}">{tone_icon(tone, glyph)}<h3>{esc(title)}</h3><p>{esc(text)}</p><ul class="chips">{chip_items}</ul><div class="card-links">{link_items}</div></article>'
    cta_title, cta_text = data["cta"]
    cards += f'<article class="focus-card focus-card--cta reveal"><h3>{esc(cta_title)}</h3><p>{esc(cta_text)}</p><a class="button button-primary" href="#download">{esc(STORE_COPY[locale][0])} <span aria-hidden="true">→</span></a></article>'
    return f'''      <section class="section" id="funkce" aria-labelledby="focus-title">
        <div class="section-inner">
          <div class="section-head reveal"><p class="section-kicker">{esc(data["kicker"])}</p><h2 class="section-title" id="focus-title">{esc(data["title"])}</h2><p class="section-lead">{esc(data["lead"])}</p></div>
          <div class="focus-grid">{cards}</div>
        </div>
      </section>'''


def render_start(locale: str) -> str:
    data = HOME_START[locale]
    steps = "".join(f'<li class="start-step"><div><h3>{esc(title)}</h3><p>{esc(text)}</p></div></li>' for title, text in data["steps"])
    names = HOME_NOVAK[locale]["names"]
    members = "".join(f'<li><i class="petal" style="--c:{member[3]}"></i>{esc(names[key])}</li>' for member, key in zip(DEMO_FAMILY, ("tata", "mama", "ema", "kuba")))
    members += f'<li><i class="petal" style="--c:var(--text-muted);opacity:.55"></i>{esc(data["pet"])}</li>'
    kit_title, kit_text = data["kit"]
    return f'''      <section class="section band" id="jak-to-funguje" aria-labelledby="start-title">
        <div class="section-inner">
          <div class="section-head reveal"><p class="section-kicker">{esc(data["kicker"])}</p><h2 class="section-title" id="start-title">{esc(data["title"])}</h2><p class="section-lead">{esc(data["lead"])}</p></div>
          <div class="start-grid">
            <div class="reveal"><ol class="start-steps">{steps}</ol><aside class="kit-note">{tone_icon("family", "box")}<div><h3>{esc(kit_title)}</h3><p>{esc(kit_text)}</p></div></aside></div>
            <figure class="portrait reveal">{DEMO_PORTRAIT}<p class="portrait-name" aria-hidden="true">{esc(data["family"])}</p><ul class="portrait-members" aria-hidden="true">{members}</ul><figcaption>{esc(data["caption"])}</figcaption></figure>
          </div>
        </div>
      </section>'''


def render_family_layer(locale: str) -> str:
    data = HOME_FAMILY_LAYER[locale]
    cfg = LOCALES[locale]
    cards = "".join(
        f'<article class="layer-card reveal" data-tone="{tone}">{tone_icon(tone, glyph)}<div><h3>{esc(title)}</h3><p>{esc(text)}</p>'
        f'<a class="card-link" href="{PATHS[key][locale]}">{esc(cfg["learn_more"])} <span aria-hidden="true">→</span></a></div></article>'
        for tone, glyph, title, text, key in data["cards"]
    )
    return f'''      <section class="section" aria-labelledby="family-layer-title">
        <div class="section-inner">
          <div class="section-head reveal"><p class="section-kicker">{esc(data["kicker"])}</p><h2 class="section-title" id="family-layer-title">{esc(data["title"])}</h2><p class="section-lead">{esc(data["lead"])}</p></div>
          <div class="layer-grid">{cards}</div>
        </div>
      </section>'''


def render_circle(locale: str) -> str:
    data = HOME_CIRCLE[locale]
    cards = "".join(
        f'<article class="focus-card circle-card reveal" data-tone="{tone}">{tone_icon(tone, glyph)}<h3>{esc(title)}</h3><p>{esc(text)}</p></article>'
        for tone, glyph, title, text in data["cards"]
    )
    return f'''      <section class="section" id="sirsi-rodina" aria-labelledby="circle-title">
        <div class="section-inner">
          <div class="section-head reveal"><p class="section-kicker">{esc(data["kicker"])}</p><h2 class="section-title" id="circle-title">{esc(data["title"])}</h2><p class="section-lead">{esc(data["lead"])}</p></div>
          <div class="circle-layout">
            <div><div class="circle-cards">{cards}</div><p class="circle-more reveal"><a class="card-link" href="{PATHS["circle"][locale]}">{esc(data["link"])} <span aria-hidden="true">→</span></a></p></div>
            <div class="circle-visual reveal">{escort_mock(locale)}</div>
          </div>
        </div>
      </section>'''


def render_story(story_id: str, story: dict, figure: str, link_key: str, locale: str, reverse: bool = False) -> str:
    modifier = " proof-section--reverse" if reverse else ""
    points = ""
    if story.get("points"):
        points = '<ul class="story-points">' + "".join(f'<li style="--c:{color}">{esc(point)}</li>' for point, color in zip(story["points"], ("var(--brand-coral)", "var(--brand-honey)", "var(--brand-mint)", "var(--brand-blue)"))) + "</ul>"
    return f'''      <section class="proof-section product-story{modifier} reveal" aria-labelledby="{story_id}">
        <div class="proof-copy">
          <p class="section-kicker">{esc(story["kicker"])}</p>
          <h2 id="{story_id}">{esc(story["title"])}</h2>
          <p>{esc(story["text"])}</p>{points}
          <a class="card-link" href="{PATHS[link_key][locale]}">{esc(story["link"])} <span aria-hidden="true">→</span></a>
        </div>
        {figure}
      </section>'''


def story_figure(src: str, story: dict, locale: str) -> str:
    return f'''<figure class="proof-figure">
          <img class="proof-image" src="{localized_product_src(src, locale)}" width="{PRODUCT_IMAGE_WIDTH}" height="{PRODUCT_IMAGE_HEIGHT}" loading="lazy" decoding="async" alt="{esc(story["alt"])}" />
          <figcaption>{esc(story["caption"])}</figcaption>
        </figure>'''




def render_trust(locale: str) -> str:
    data = HOME_TRUST[locale]
    items = "".join(f'<li>{tone_icon("neutral", glyph)}<div><h3>{esc(title)}</h3><p>{esc(text)}</p></div></li>' for glyph, title, text in data["items"])
    return f'''      <section class="section band" aria-labelledby="trust-title">
        <div class="section-inner">
          <div class="section-head reveal"><p class="section-kicker">{esc(data["kicker"])}</p><h2 class="section-title" id="trust-title">{esc(data["title"])}</h2><p class="section-lead">{esc(data["lead"])}</p></div>
          <ul class="trust-grid reveal">{items}</ul>
        </div>
      </section>'''


def render_directory(locale: str) -> str:
    data = HOME[locale]
    items = "".join(
        f'<li><a href="{PATHS[key][locale]}"><strong>{esc(TOPICS[locale][key]["h1"])}</strong><span>{esc(TOPICS[locale][key]["card"])}</span></a></li>'
        for key in TOPIC_KEYS
    )
    return f'''      <section class="section" aria-labelledby="directory-title">
        <div class="section-inner">
          <div class="section-head reveal"><p class="section-kicker">{esc(data["directory_kicker"])}</p><h2 class="section-title" id="directory-title">{esc(data["directory_title"])}</h2><p class="section-lead">{esc(data["directory_lead"])}</p></div>
          <ul class="directory-list reveal">{items}</ul>
        </div>
      </section>'''


def render_home_spot(locale: str) -> str:
    spot = HOME_SPOT.get(locale)
    if not spot:
        return ""
    stem = spot["stem"]
    return f'''      <section class="spot-section" aria-labelledby="spot-title">
        <div class="section-head reveal"><p class="section-kicker">{esc(spot["kicker"])}</p><h2 class="section-title" id="spot-title">{esc(spot["title"])}</h2><p class="section-lead">{esc(spot["lead"])}</p></div>
        <div class="spot reveal">
          <div class="spot-frame">
            <video class="spot-video" controls playsinline preload="none" aria-labelledby="spot-title" data-src-tall="{stem}-9x16.mp4"><source src="{stem}-16x9.mp4" type="video/mp4" /></video>
            <a class="spot-cta" href="#download" data-from="{spot["cta_from"]}" data-width="{spot["cta_width"]}" hidden>{esc(spot["cta"])}</a>
            <button class="spot-cover" type="button" aria-label="{esc(spot["label"])}">
              <picture><source media="{SPOT_TALL_MEDIA}" srcset="{stem}-9x16.webp" width="720" height="1280" /><img src="{stem}-16x9.webp" width="1600" height="900" alt="" loading="lazy" decoding="async" /></picture>
              <span class="spot-play" aria-hidden="true"><span class="spot-play-icon"><svg viewBox="0 0 24 24"><path d="M8 5.5v13l10.5-6.5z" /></svg></span><span><strong>{esc(spot["play"])}</strong><small>{esc(spot["meta"])}</small></span></span>
            </button>
          </div>
        </div>
      </section>'''


def series_time(seconds: int) -> str:
    return f"{seconds // 60}:{seconds % 60:02d}"


def render_short(episode: dict, locale: str, tone: str, link: str = "", attrs: str = "") -> str:
    """One Každodenní Rodinka episode: a 9:16 frame whose poster is a play
    button until the first click (the video is fetched only then), with the
    episode's question and what happens in it underneath."""
    series = SERIES[locale]
    stem = f"/assets/video/{episode['stem']}"
    label = series["label"].format(title=episode["title"], seconds=episode["seconds"])
    meta = series["meta"].format(time=series_time(episode["seconds"]))
    return f'''<figure class="short" data-tone="{tone}"{attrs}>
          <div class="short-frame">
            <video class="short-video" controls playsinline preload="none" aria-label="{esc(episode["title"])}"><source src="{stem}.mp4" type="video/mp4" /></video>
            <button class="short-cover" type="button" aria-label="{esc(label)}">
              <img src="{stem}.webp" width="{SERIES_POSTER_WIDTH}" height="{SERIES_POSTER_HEIGHT}" alt="" loading="lazy" decoding="async" />
              <span class="short-play" aria-hidden="true"><span class="short-play-icon"><svg viewBox="0 0 24 24"><path d="M8 5.5v13l10.5-6.5z" /></svg></span><span><strong>{esc(series["play"])}</strong><small>{esc(meta)}</small></span></span>
            </button>
          </div>
          <figcaption><strong>{esc(episode["title"])}</strong> {esc(episode["text"])}{link}</figcaption>
        </figure>'''


def topic_short(page_key: str, locale: str) -> str:
    series = SERIES.get(locale)
    episode = next((item for item in series["episodes"] if item["page"] == page_key and not item.get("extra")), None) if series else None
    if not episode:
        return ""
    return render_short(episode, locale, TOPIC_TONES[page_key][0])


# Further episodes about a topic play below "how Rodinka helps", each with its
# question and a line on what happens in it.
MORE_SHORTS_COPY = {"cs": ("KAŽDODENNÍ RODINKA", "Další chvíle ze série")}


def render_more_shorts(page_key: str, locale: str) -> str:
    series = SERIES.get(locale)
    if not series:
        return ""
    extras = [item for item in series["episodes"] if item["page"] == page_key and item.get("extra")]
    if not extras:
        return ""
    kicker, title = MORE_SHORTS_COPY[locale]
    shorts = "".join(render_short(item, locale, TOPIC_TONES[page_key][0]) for item in extras)
    return f'''
        <section class="content-section more-shorts" aria-labelledby="more-shorts-title"><div class="section-copy"><p class="section-kicker">{esc(kicker)}</p><h2 id="more-shorts-title">{esc(title)}</h2></div><div class="more-shorts-grid">{shorts}</div></section>'''


def render_home_pro(locale: str) -> str:
    data = HOME_PRO[locale]
    planning_benefits = tuple(item[0] for item in PRO_PLANNING_COPY[locale])
    if news.RELEASE_NEWS_PUBLISHED and news.OUTBOUND_CALENDAR_PUBLISHED:
        planning_benefits += (news.COPY[locale]["feed_benefit"],)
    benefits = "".join(f'<li>{esc(benefit)}</li>' for benefit in (*planning_benefits, *data["benefits"]))
    return f'''      <section class="pro-section" id="rodinka-pro" aria-labelledby="pro-title">
        <div class="pro-card surface">
          <div class="pro-copy"><p class="section-kicker">Rodinka Pro</p><h2 id="pro-title">{esc(data["title"])}</h2><p>{esc(data["text"])}</p></div>
          <ul class="pro-benefits">{benefits}</ul>
          <div class="pro-footer"><p class="pro-support">{esc(data["summary"])}</p><div class="pro-action"><a class="card-link" href="{PATHS["pricing"][locale]}">{esc(data["cta"])} <span aria-hidden="true">→</span></a></div></div>
        </div>
      </section>'''


# --- The Nováks on the homepage ---------------------------------------------
# Hero (their questions on paper notes turn into the Today screen), the family
# itself, one day with them (each moment: the note, what Rodinka does, the
# series episode where one exists in the page's language, otherwise a drawn
# answer card), and a finale where their family mark settles into the Rodinka
# logo. Layout data is shared; words live in HOME_NOVAK per locale.

NOVAK_ASSETS = "/assets/novakovi/"
NOVAK_NOTE_HEIGHTS = {"kdo": 327, "krouzek": 341, "nakup": 329, "vikend": 340, "babicka": 329, "nezapomneli": 329, "resili": 332}
NOVAK_NOTE_TEXT = {
    "cs": {"kdo": "Kdo dnes vyzvedává?", "krouzek": "V kolik je ten kroužek?", "nakup": "Co máme koupit?", "vikend": "Kam o víkendu?", "babicka": "Babi, můžeš ve středu?", "nezapomneli": "Nezapomněli jsme na něco?", "resili": "Kde jsme to řešili?"},
    "sk": {"kdo": "Kto dnes vyzdvihuje?", "krouzek": "O koľkej je ten krúžok?", "nakup": "Čo máme kúpiť?", "vikend": "Kam cez víkend?", "babicka": "Babka, môžeš v stredu?", "nezapomneli": "Nezabudli sme na niečo?", "resili": "Kde sme to riešili?"},
    "en": {"kdo": "Who’s picking up today?", "krouzek": "What time is that club?", "nakup": "What do we need to buy?", "vikend": "Where to this weekend?", "babicka": "Grandma, free on Wednesday?", "nezapomneli": "Did we forget something?", "resili": "Where did we talk about it?"},
    "de": {"kdo": "Wer holt heute ab?", "krouzek": "Wann ist das Training?", "nakup": "Was müssen wir kaufen?", "vikend": "Wohin am Wochenende?", "babicka": "Oma, kannst du am Mittwoch?", "nezapomneli": "Haben wir was vergessen?", "resili": "Wo hatten wir das besprochen?"},
    "pl": {"kdo": "Kto dziś odbiera?", "krouzek": "O której są te zajęcia?", "nakup": "Co mamy kupić?", "vikend": "Dokąd na weekend?", "babicka": "Babciu, możesz w środę?", "nezapomneli": "Czy o czymś zapomnieliśmy?", "resili": "Gdzie my to ustalaliśmy?"},
}
# (person, image width, member colour); every figure is 640 px tall.
NOVAK_PEOPLE = (("tata", 349, "var(--member-blue)"), ("mama", 421, "var(--member-coral)"), ("ema", 464, "var(--member-honey)"), ("kuba", 541, "var(--member-mint)"))
NOVAK_FIGURE_WIDTHS = {key: width for key, width, _ in NOVAK_PEOPLE} | {"babicka": 396}
# Hero notes: (note, left %, top %, rotation, the Today row it lands in).
NOVAK_HERO_NOTES = (
    ("kdo", 2, 3, -8, "skolka"), ("krouzek", 50, 0, 6, "judo"), ("nakup", 27, 19, -3, "nakup"),
    ("vikend", 61, 23, 9, "vylet"), ("babicka", -2, 36, 5, "babicka"), ("nezapomneli", 38, 41, -7, "vecere"),
)
# Day stops: (key, note, series episode stem, topic link, figure, tone).
NOVAK_STOPS = (
    ("rano", "nezapomneli", "kazdodenni-rodinka-05-co-nas-dnes-ceka", "planner", "mama", "activities"),
    ("nakup", "nakup", "kazdodenni-rodinka-02-co-mame-koupit", "shopping", "tata", "family"),
    ("skolka", "kdo", "kazdodenni-rodinka-01-kdo-dnes-vyzvedava", "calendar", "kuba", "calendar"),
    ("judo", "krouzek", "kazdodenni-rodinka-03-v-kolik-ma-krouzek", "planner", "ema", "activities"),
    ("vecere", "resili", "kazdodenni-rodinka-06-kde-jsme-to-resili", "app", "babicka", "family"),
    ("babicka", "babicka", "kazdodenni-rodinka-17-babi-muzes-ve-stredu", "circle", "babicka", "calendar"),
    ("vylet", "vikend", "kazdodenni-rodinka-04-kam-jsme-chteli-jet", "trips", "ema", "travel"),
    ("vzpominka", None, "kazdodenni-rodinka-07-tohle-si-chceme-pamatovat", "memories", "kuba", "memories"),
)
# The finale's petals: Novák family mark → default Rodinka logo. The blue petal
# folds into the coral one. (x, rotation, half-width, half-height) in a 64 box.
NOVAK_LOGO_PETALS = (
    ("var(--member-blue)", (11.027, -13, 6.027, 12.623), (13.708, -14, 0.01, 0.01)),
    ("#e9785e", (25.009, -4.333, 6.027, 15.892), (13.708, -14, 7.452, 12.195)),
    ("#f2c85b", (38.991, 4.333, 6.027, 12.585), (32, 0, 8.13, 18.293)),
    ("#8bc6ad", (52.973, 13, 6.027, 10.932), (50.293, 12, 7.452, 14.227)),
)
_UNIT_PETAL = "M -1 0 A 1 1 0 0 1 1 0 L 1 0.1 A 0.9 0.9 0 0 1 0.1 1 L -0.1 1 A 0.9 0.9 0 0 1 -1 0.1 Z"


def novak_note_src(note: str, locale: str) -> str:
    suffix = "" if locale == "cs" else f"-{locale}"
    return f"{NOVAK_ASSETS}listek-{note}{suffix}.webp"


def novak_note_img(note: str, locale: str, lazy: bool = True) -> str:
    loading = ' loading="lazy"' if lazy else ""
    return f'<img src="{novak_note_src(note, locale)}" width="400" height="{NOVAK_NOTE_HEIGHTS[note]}" alt=""{loading} decoding="async" />'


def novak_figure_img(person: str, cls: str = "", lazy: bool = True) -> str:
    loading = ' loading="lazy"' if lazy else ""
    klass = f' class="{cls}"' if cls else ""
    return f'<img{klass} src="{NOVAK_ASSETS}{person}.webp" width="{NOVAK_FIGURE_WIDTHS[person]}" height="640" alt=""{loading} decoding="async" />'


def novak_family_imgs(lazy: bool) -> str:
    return "".join(novak_figure_img(key, f"nd-member nd-member--{key}", lazy) for key, _, _ in NOVAK_PEOPLE)


def _novak_row(row_id: str, time: str, avatars: str, title: str, meta: str, extra: str = "") -> str:
    return (f'<div class="app-row nd-row" id="nd-row-{row_id}"><span class="app-row-time">{esc(time)}</span><span class="avatars">{avatars}</span>'
            f'<span><strong>{esc(title)}</strong><small>{esc(meta)}</small></span>{extra}</div>')


def render_novak_phone(locale: str) -> str:
    data = HOME_NOVAK[locale]
    phone, names = data["phone"], data["names"]
    colour = {key: c for key, _, c in NOVAK_PEOPLE} | {"babicka": "var(--member-lavender)"}

    def face(person: str) -> str:
        return f'<i class="avatar" style="--c:{colour[person]}">{esc(names[person][:2].upper())}</i>'

    family_face = '<i class="avatar is-family"><i class="petal" style="--c:var(--member-blue)"></i><i class="petal" style="--c:var(--member-coral)"></i></i>'
    (t1, t2, t3), (l1, l2, l3) = phone["today"], phone["later"]
    today = (_novak_row("skolka", *t1[:1], face("kuba") + face("tata"), *t1[1:])
             + _novak_row("judo", *t2[:1], face("ema") + face("tata"), *t2[1:])
             + _novak_row("vecere", *t3[:1], family_face, *t3[1:]))
    chip = HOME_NOVAK[locale]["day"]["stops"]["babicka"][5][3]
    later = (_novak_row("babicka", *l1[:1], face("babicka") + face("kuba"), *l1[1:], f'<span class="nd-chip">{esc(chip)}</span>')
             + _novak_row("nakup", *l2[:1], f'<i class="avatar is-shop">{icon("shopping")}</i>', *l2[1:])
             + _novak_row("vylet", *l3[:1], f'<i class="avatar is-trip">{icon("trips")}</i>', *l3[1:]))
    nav_icons = ("today", "calendar", "memories", "planning")
    nav = "".join(f'<span{" class=\"is-active\"" if index == 0 else ""}>{icon(name)}{esc(label)}</span>' for index, (name, label) in enumerate(zip(nav_icons, phone["nav"])))
    nav += f'<span>{DEMO_MARK}{esc(phone["nav"][4])}</span>'
    return f'''<div class="phone">
                  <div class="phone-screen">
                    <div class="phone-status"><span>7:12</span><i><b></b></i></div>
                    <div class="app-header">{DEMO_MARK}<span class="app-title">Rodinka<span>{esc(data["family"])}</span></span><span class="app-header-actions"><span class="app-icon">{icon("chat")}</span><span class="app-icon">{icon("bell")}<b>1</b></span></span></div>
                    <div class="app-body">
                      <div class="today-card"><p class="today-greeting">{esc(phone["title"])}</p><p class="today-date">{esc(phone["date"])}</p><p class="today-summary">{esc(phone["summary"])}</p></div>
                      <p class="app-section-title">{esc(phone["program"])}</p>
                      <div class="app-list">{today}</div>
                      <p class="app-section-title">{esc(phone["week"])}</p>
                      <div class="app-list">{later}</div>
                    </div>
                    <div class="bottom-nav">{nav}</div>
                  </div>
                </div>'''


def render_novak_hero(locale: str) -> str:
    data = HOME[locale]
    novak = HOME_NOVAK[locale]
    cfg = LOCALES[locale]
    pickup_text, pickup_link = novak["pickup"]
    situations = "".join(f"<li>{esc(situation)}</li>" for situation in (*novak["situations"], pickup_text))
    family = "".join(
        f'<figure class="nd-hero-member">{novak_figure_img(key, f"nd-member nd-member--{key}", lazy=False)}'
        f'<figcaption>{esc(novak["names"][key])}</figcaption></figure>'
        for key in ("babicka", *(key for key, _, _ in NOVAK_PEOPLE))
    )
    proof = "".join(f"<li>{esc(item)}</li>" for item in data["proof"])
    notes = "".join(
        f'<li class="nd-note" style="--x:{x}%;--y:{y}%;--r:{r}deg;--i:{index}" data-target="nd-row-{target}">'
        f'{novak_note_img(note, locale, lazy=False)}<span class="visually-hidden">{esc(NOVAK_NOTE_TEXT[locale][note])}</span></li>'
        for index, (note, x, y, r, target) in enumerate(NOVAK_HERO_NOTES)
    )
    chaos, calm = novak["toggle"]
    return f'''      <div class="home-hero nd-hero">
        <section class="hero">
          <div class="hero-copy reveal">
            <p class="eyebrow">{STATIC_MARK}{esc(novak["eyebrow"])}</p>
            <h1>{esc(data["h1"])}</h1>
            <p class="brand-line">{esc(cfg["claim"])}</p>
            <div class="hero-lead">
              <ul class="nd-hero-situations">{situations}</ul>
              <p>{esc(novak["lead"])}</p>
            </div>
            <div class="hero-actions">{store_buttons(locale, "hero")} <a class="text-link" href="#jak-to-funguje">{esc(data["how_link"])} <span aria-hidden="true">↓</span></a> <a class="text-link" href="#den-babicka">{esc(pickup_link)} <span aria-hidden="true">↓</span></a></div>
            <ul class="hero-proof">{proof}</ul>
          </div>
          <div class="nd-stage-wrap">
            <div class="nd-stage" data-state="chaos">
              <ul class="nd-notes" aria-label="{esc(novak["notes_label"])}">{notes}</ul>
              <div class="nd-family">{family}</div>
              <div class="nd-phone" aria-hidden="true">
                {render_novak_phone(locale)}
              </div>
              <p class="nd-calm-line" aria-hidden="true">{esc(novak["calm"])}</p>
            </div>
            <button class="nd-toggle" type="button" aria-pressed="false" hidden><span class="nd-toggle-chaos">{esc(chaos)}</span><span class="nd-toggle-calm">{esc(calm)}</span></button>
          </div>
        </section>
      </div>'''


def render_novak_cast(locale: str) -> str:
    novak = HOME_NOVAK[locale]
    cast, names = novak["cast"], novak["names"]
    order = ("mama", "tata", "ema", "kuba")
    colour = {key: c for key, _, c in NOVAK_PEOPLE}
    people = "".join(
        f'<li class="nd-person reveal" style="--c:{colour[key]}"><div class="nd-person-figure">{novak_figure_img(key)}</div>'
        f'<h3>{esc(names[key])}</h3><p>{esc(line)}</p><p class="nd-accent">{esc(accent)}</p></li>'
        for key, (line, accent) in zip(order, cast["people"])
    )
    grandma_title, grandma_text = cast["babicka"]
    bady_title, bady_text = cast["bady"]
    cfg = LOCALES[locale]
    guests = (
        f'<figure>{novak_figure_img("babicka")}<figcaption><b>{esc(grandma_title)}</b> {esc(grandma_text)} '
        f'<a class="card-link" href="{PATHS["circle"][locale]}">{esc(LLMS_LABELS[locale]["circle"])} <span aria-hidden="true">→</span></a></figcaption></figure>'
        f'<figure><img src="{NOVAK_ASSETS}bady.webp" width="751" height="440" alt="" loading="lazy" decoding="async" /><figcaption><b>{esc(bady_title)}</b> {esc(bady_text)} '
        f'<a class="card-link" href="{PATHS["chores"][locale]}">{esc(LLMS_LABELS[locale]["chores"])} <span aria-hidden="true">→</span></a></figcaption></figure>'
    )
    return f'''      <section class="section nd-cast" aria-labelledby="cast-title">
        <div class="section-inner">
          <div class="section-head reveal"><p class="section-kicker">{esc(cast["kicker"])}</p><h2 class="section-title" id="cast-title">{esc(cast["title"])}</h2><p class="section-lead">{esc(cast["lead"])}</p></div>
          <ul class="nd-people">{people}</ul>
          <div class="nd-guests reveal">{guests}</div>
          <p class="nd-footnote">{esc(cast["footnote"])}</p>
        </div>
      </section>'''


def _novak_short(episode: dict, locale: str, tone: str) -> str:
    series = SERIES[locale]
    stem = f"/assets/video/{episode['stem']}"
    label = series["label"].format(title=episode["title"], seconds=episode["seconds"])
    meta = series["meta"].format(time=series_time(episode["seconds"]))
    return (f'<figure class="short" data-tone="{tone}"><div class="short-frame">'
            f'<video class="short-video" controls playsinline preload="none" aria-label="{esc(episode["title"])}"><source src="{stem}.mp4" type="video/mp4" /></video>'
            f'<button class="short-cover" type="button" aria-label="{esc(label)}"><img src="{stem}.webp" width="{SERIES_POSTER_WIDTH}" height="{SERIES_POSTER_HEIGHT}" alt="" loading="lazy" decoding="async" />'
            f'<span class="short-play" aria-hidden="true"><span class="short-play-icon"><svg viewBox="0 0 24 24"><path d="M8 5.5v13l10.5-6.5z" /></svg></span><span><strong>{esc(series["play"])}</strong><small>{esc(meta)}</small></span></span>'
            f'</button></div></figure>')


def _novak_card(person: str, card: tuple, tone: str) -> str:
    """A drawn answer: the person on paper and the line Rodinka shows them."""
    kicker, title, meta, chip = card
    chip_markup = f'<span class="nd-card-chip">{esc(chip)}</span>' if chip else ""
    return (f'<figure class="nd-answer" data-tone="{tone}" aria-hidden="true">{novak_figure_img(person)}'
            f'<figcaption class="nd-answer-card"><small>{esc(kicker)}</small><b>{esc(title)}</b><span>{esc(meta)}</span>{chip_markup}</figcaption></figure>')


def render_novak_day(locale: str) -> str:
    novak = HOME_NOVAK[locale]
    day = novak["day"]
    series = SERIES.get(locale)
    episodes = {item["stem"]: item for item in series["episodes"]} if series else {}
    rail, stops = "", []
    for index, (key, note, stem, link_key, person, tone) in enumerate(NOVAK_STOPS):
        clock, when, title, text, link_label, card = day["stops"][key]
        rail += f'<li><a href="#den-{key}" data-stop="{key}"><b>{esc(clock)}</b></a></li>'
        note_markup = (f'<figure class="nd-stop-note">{novak_note_img(note, locale)}<figcaption class="visually-hidden">{esc(NOVAK_NOTE_TEXT[locale][note])}</figcaption></figure>'
                       if note else "")
        episode = episodes.get(stem) if stem else None
        media = _novak_short(episode, locale, tone) if episode else _novak_card(person, card, tone)
        stops.append(
            f'<article class="nd-stop reveal" id="den-{key}" data-stop="{key}">'
            f'<div class="nd-stop-copy"><p class="nd-clock"><b>{esc(clock)}</b><span>{esc(when)}</span></p>{note_markup}'
            f'<h3>{esc(title)}</h3><p>{esc(text)}</p><a class="card-link" href="{PATHS[link_key][locale]}">{esc(link_label)} <span aria-hidden="true">→</span></a></div>'
            f'<div class="nd-stop-media">{media}</div></article>'
        )
    marker = "".join(f'<i class="petal{" is-child" if key in ("ema", "kuba") else ""}" style="--c:{c}"></i>' for key, _, c in NOVAK_PEOPLE)
    body = "\n          ".join(stops)
    return f'''      <section class="section nd-day" aria-labelledby="day-title">
        <div class="section-inner">
          <div class="section-head reveal"><p class="section-kicker">{esc(day["kicker"])}</p><h2 class="section-title" id="day-title">{esc(day["title"])}</h2><p class="section-lead">{esc(day["lead"])}</p></div>
          <nav class="nd-rail" aria-label="{esc(day["rail"])}"><ol>{rail}</ol><span class="nd-rail-marker" aria-hidden="true">{marker}</span></nav>
          <div class="nd-stops">
          {body}
          </div>{render_novak_tour(locale)}
        </div>
      </section>'''


def render_novak_tour(locale: str) -> str:
    tour = HOME_TOUR.get(locale)
    if not tour or not SERIES.get(locale):
        return ""
    episode = {"stem": tour["stem"], "title": tour["video_title"], "seconds": tour["seconds"]}
    return (f'\n          <div class="nd-tour reveal"><div class="nd-tour-copy"><p class="section-kicker">{esc(tour["kicker"])}</p>'
            f'<h3>{esc(tour["title"])}</h3><p>{esc(tour["text"])}</p></div>{_novak_short(episode, locale, "neutral")}</div>')


def render_novak_finale(locale: str) -> str:
    def place(prefix: str, values: tuple) -> str:
        x, r, w, h = values
        return f"--{prefix}x:{_num(x)}px;--{prefix}r:{_num(r)}deg;--{prefix}w:{_num(w)};--{prefix}h:{_num(h)};"

    petals = "".join(
        f'<g class="nd-petal" style="{place("f", family)}{place("l", logo)}--d:{index}"><path d="{_UNIT_PETAL}" fill="{fill}"/></g>'
        for index, (fill, family, logo) in enumerate(NOVAK_LOGO_PETALS)
    )
    return f'''      <div class="nd-finale" aria-hidden="true">
        <div class="nd-finale-family">{novak_family_imgs(lazy=True)}</div>
        <div class="nd-finale-logo"><svg class="nd-finale-mark" viewBox="0 0 64 64" focusable="false">{petals}</svg><span class="nd-finale-word">Rodinka</span></div>
        <p class="nd-finale-line">{esc(LOCALES[locale]["claim"])}</p>
      </div>'''


def render_news_teaser(locale: str) -> str:
    if not news.RELEASE_NEWS_PUBLISHED:
        return ""
    data = news.COPY[locale]
    return f'''
      <aside class="founder-teaser section-inner" aria-labelledby="release-news-teaser">
        <h2 id="release-news-teaser">{esc(data["short"])}</h2>
        <p>{esc(data["teaser"])}</p>
        <a class="text-link" href="{PATHS["news"][locale]}">{esc(data["heading"])} <span aria-hidden="true">→</span></a>
      </aside>'''


def format_news_date(day: str, locale: str) -> str:
    value = date.fromisoformat(day)
    if locale == "en":
        months = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
        return f"{value.day} {months[value.month - 1]} {value.year}"
    if locale in ("de", "pl"):
        return value.strftime("%d.%m.%Y")
    return f"{value.day}. {value.month}. {value.year}"


def render_release_news(locale: str) -> str:
    data, cfg = news.COPY[locale], LOCALES[locale]
    heading, manual, ai = PHOTO_SHARE_COPY[locale]
    smart_add, work_calendar = PRO_PLANNING_COPY[locale]
    entries = [
        ("photo-share", data["photo_badge"], heading, (data["photo_step"], manual.strip(), ai)),
        ("smart-quick-add", "Pro", smart_add[1], (smart_add[2],)),
        ("work-availability", data["work_badge"], work_calendar[1], (work_calendar[2],)),
    ]
    if news.OUTBOUND_CALENDAR_PUBLISHED:
        entries.append(("calendar-feed", data["feed_badge"], data["feed_heading"], (data["feed_step"], data["feed_text"], data["feed_safety"])))
    cards = []
    for key, badge, title, paragraphs in entries:
        body = "".join(f'<p>{esc(paragraph)}</p>' for paragraph in paragraphs)
        if key == "calendar-feed":
            privacy = canonical(PATHS["privacy"][locale]) + "#outbound-calendar-feed-privacy"
            body += f'<p><a class="text-link" href="{privacy}">{esc(data["feed_privacy"])}</a></p>'
        cards.append(f'''          <article class="answer" id="{key}">
            <div><p class="section-kicker">{esc(badge)}</p><h3>{esc(title)}</h3></div>
            <div class="answer-body">{body}</div>
          </article>''')
    archive = json.loads((ROOT / "data" / "whats-new-archive.json").read_text(encoding="utf-8"))
    history = []
    for entry in archive["items"]:
        title, summary = entry["copy"][locale]["title"], entry["copy"][locale]["shortDescription"]
        day = entry["date"]
        history.append(f'''          <article class="answer" id="{esc(entry["id"])}">
            <div><p class="section-kicker"><time datetime="{esc(day)}">{esc(format_news_date(day, locale))}</time></p><h3>{esc(title)}</h3></div>
            <p>{esc(summary)}</p>
          </article>''')
    meta = {
        "title": f'{data["heading"]} | Rodinka',
        "description": data["summary"],
        "og_title": data["heading"],
        "og_description": data["lead"],
        "og_alt": HOME[locale]["og_alt"],
    }
    main = f'''      <article class="topic-page info-page">
        <div class="topic-hero-wrap">
          <header class="topic-hero">
            <nav class="breadcrumbs" aria-label="{esc(cfg["breadcrumb"])}"><a href="{cfg["home_path"]}">{esc(cfg["home"])}</a><span aria-hidden="true">/</span><span aria-current="page">{esc(data["short"])}</span></nav>
            <h1>{esc(data["heading"])}</h1>
            <p class="topic-lead">{esc(data["lead"])}</p>
            <div class="hero-actions cta-actions">{store_buttons(locale, "hero")} <a class="text-link" href="{PATHS["pricing"][locale]}">{esc(data["pricing_link"])}</a></div>
          </header>
        </div>
        <section class="proof-section direct-answer proof-section--text" aria-labelledby="direct-answer-news">
          <div class="proof-copy"><p class="section-kicker">{DIRECT_ANSWER_LABELS[locale]}</p><h2 id="direct-answer-news">{esc(data["summary_heading"])}</h2><p>{esc(data["summary"])}</p></div>
        </section>
        <section class="content-section answers-section" aria-labelledby="release-news-title">
          <div class="section-copy"><h2 id="release-news-title">{esc(data["edition"])}</h2></div>
          <div class="answers-list">{"".join(cards)}</div>
        </section>
        <section class="content-section answers-section" aria-labelledby="release-archive-title">
          <div class="section-copy"><h2 id="release-archive-title">{esc(data["archive"])}</h2><p>{esc(data["archive_intro"])}</p></div>
          <div class="answers-list">{"".join(history)}</div>
        </section>
      </article>'''
    return page_shell("news", locale, meta, main)


def render_home(locale: str) -> str:
    data = HOME[locale]
    story_title, teaser_title, teaser_text = founder.COPY[locale][:3]
    founder_teaser = f'''
      <aside class="founder-teaser section-inner" aria-labelledby="founder-teaser-title">
        <h2 id="founder-teaser-title">{esc(teaser_title)}</h2>
        <p>{esc(teaser_text)}</p>
        <a class="text-link" href="{PATHS["founder"][locale]}">{esc(story_title)}</a>
      </aside>'''
    journey = "".join(f"<li><b>{esc(title)}</b><small>{esc(text)}</small></li>" for title, text in data["journey"])
    baby = render_story("baby-story-title", HOME_BABY_STORY[locale], story_figure(HOME_BABY_STORY["src"], HOME_BABY_STORY[locale], locale), "baby", locale, reverse=True)
    main = f'''{render_novak_hero(locale)}
{render_direct_answer("home", locale)}{render_news_teaser(locale)}
{render_novak_cast(locale)}
{render_novak_day(locale)}
{render_home_spot(locale)}
{render_focus(locale)}
{render_circle(locale)}
{render_start(locale)}
{render_family_layer(locale)}
      <div class="section stories">
{baby}
      </div>
{render_trust(locale)}
{render_directory(locale)}
{blog.home_teaser(locale)}
      <section class="section band"><figure class="family-quote reveal">{STATIC_MARK}<blockquote><p>{esc(data["quote"])}</p></blockquote><figcaption>{esc(data["quote_by"])}</figcaption></figure></section>
{render_home_pro(locale)}
{render_novak_finale(locale)}{founder_teaser}
      <section class="cta-section" id="vyzkouset"><div class="cta-card reveal"><p class="section-kicker">{esc(data["cta_kicker"])}</p><h2>{esc(data["cta_title"])}</h2><p>{esc(STORE_INTRO[locale][0])}</p><div class="cta-actions">{store_buttons(locale, "content")}</div><ol class="mini-journey">{journey}</ol><div class="install-options"><h3>{esc(data["install_title"])}</h3><p>{esc(STORE_INTRO[locale][1])}</p><a class="store-link" href="https://get.microsoft.com/installer/download/9nbxf0lqbmbj?referrer=appbadge">{esc(data["store"])} <span aria-hidden="true">→</span></a></div><small class="form-note">{esc(data["fine_print"])}</small></div></section>'''
    return page_shell("home", locale, data, main)


def render_topic(page_key: str, locale: str) -> str:
    data = TOPICS[locale][page_key]
    cfg = LOCALES[locale]
    tone, glyph = TOPIC_TONES[page_key]
    scenarios = "".join(f'<article class="scenario-card"><h3>{esc(title)}</h3><p>{esc(text)}</p></article>' for title, text in data["scenarios"])
    steps = "".join(f'<li><span>{i}</span><div><h3>{esc(title)}</h3><p>{esc(text)}</p></div></li>' for i, (title, text) in enumerate(data["steps"], 1))
    answers = "".join(f'<article class="answer"><h3>{esc(question)}</h3><p>{esc(answer)}</p></article>' for question, answer in data["answers"])
    related = "".join(related_card(key, locale) for key in RELATED[page_key])
    # The series episode about this topic tells the problem section's story, so
    # it plays right next to it.
    short = topic_short(page_key, locale)
    problem_class = "content-section problem-section" + (" problem-section--short" if short else "")
    # The circle page shows the account-free invitation next to the options;
    # its direct answer already shows the helper's own calendar.
    help_figure = f'<div class="help-figure">{invite_mock(locale)}</div>' if page_key == "circle" else ""
    whats_new = ""
    if page_key == "calendar" and news.RELEASE_NEWS_PUBLISHED:
        news_path = PATHS["news"][locale]
        label = news.COPY[locale]["calendar_link"]
        whats_new = f'<p><a class="text-link" href="{news_path}#work-availability">{esc(label)}</a></p>'
    main = f'''      <article class="topic-page">
        <div class="topic-hero-wrap">
          <header class="topic-hero"><nav class="breadcrumbs" aria-label="{esc(cfg["breadcrumb"])}"><a href="{cfg["home_path"]}">{esc(cfg["home"])}</a><span aria-hidden="true">/</span><span aria-current="page">{esc(LLMS_LABELS[locale][page_key])}</span></nav><p class="section-kicker">{tone_icon(tone, glyph)}{esc(data["eyebrow"])}</p><h1>{esc(data["h1"])}</h1><p class="topic-lead">{esc(data["lead"])}</p><div class="hero-actions">{store_buttons(locale, "hero")} <a class="text-link" href="#jak-pomaha">{esc(data["help_title"])} <span aria-hidden="true">↓</span></a></div></header>
        </div>
{render_direct_answer(page_key, locale)}
        <section class="{problem_class}"><div class="section-copy"><p class="section-kicker">{esc(data["eyebrow"])}</p><h2>{esc(data["problem_title"])}</h2>{"".join(f"<p>{esc(paragraph)}</p>" for paragraph in data["problem"])}</div>{short}<div class="scenario-grid">{scenarios}</div></section>
        <section class="help-section" id="jak-pomaha"><div class="section-copy"><p class="section-kicker">Rodinka</p><h2>{esc(data["help_title"])}</h2><p>{esc(data["help_intro"])}</p>{whats_new}{help_figure}</div><ol class="help-steps">{steps}</ol></section>{render_more_shorts(page_key, locale)}
        <section class="content-section answers-section"><div class="section-copy"><h2>{esc(data["answers_title"])}</h2></div><div class="answers-list">{answers}</div></section>
        <aside class="related-section" aria-labelledby="related-title"><p class="section-kicker">{esc(cfg["related_kicker"])}</p><h2 id="related-title">{esc(cfg["related"])}</h2><ul class="related-grid">{related}</ul></aside>
      </article>
      <section class="cta-section"><div class="cta-card"><p class="section-kicker">Rodinka</p><h2>{esc(data["cta_title"])}</h2><p>{esc(data["cta_text"])}</p><div class="cta-actions">{store_buttons(locale, "pricing" if page_key == "pricing" else "content")} </div><small class="form-note">{esc(cfg["cta_note"])}</small></div></section>'''
    return page_shell(page_key, locale, data, main)


# ---------------------------------------------------------------------------
# Comparison section. Facts and copy come from comparisons.py; these functions
# only lay them out with the topic pages' building blocks.



def compare_copy(page_key: str, locale: str) -> dict:
    """The localized copy of one page in the comparison section."""
    if page_key == "compare":
        return cmp.HUB[locale]
    if page_key == "best":
        return cmp.GUIDE[locale]
    return cmp.COMPARISON_PAGES[page_key.removeprefix("vs_")][locale]


def compare_card(page_key: str, locale: str) -> tuple[str, str]:
    """Heading and one-line teaser for a card that links to a comparison page."""
    common = cmp.COMMON[locale]
    if page_key == "compare":
        return cmp.HUB[locale]["h1"], common["hub_card"]
    if page_key == "best":
        return cmp.GUIDE[locale]["h1"], common["guide_card"]
    page = compare_copy(page_key, locale)
    return page["h1"], page["card"]


def related_card(key: str, locale: str) -> str:
    cfg = LOCALES[locale]
    if key in COMPARE_KEYS:
        heading, teaser = compare_card(key, locale)
    else:
        heading, teaser = TOPICS[locale][key]["h1"], TOPICS[locale][key]["card"]
    return f'<li><a href="{PATHS[key][locale]}"><strong>{esc(heading)}</strong><span>{esc(teaser)}</span><em>{esc(cfg["learn_more"])} →</em></a></li>'


def breadcrumb_trail(page_key: str, locale: str) -> list[tuple[str, str]]:
    trail = [(LOCALES[locale]["home"], PATHS["home"][locale]), (cmp.COMMON[locale]["section"], PATHS["compare"][locale])]
    if page_key != "compare":
        name = compare_copy(page_key, locale)["h1"] if page_key in VS_KEYS else LLMS_LABELS[locale][page_key]
        trail.append((name, PATHS[page_key][locale]))
    return trail


def render_breadcrumbs(page_key: str, locale: str) -> str:
    trail = breadcrumb_trail(page_key, locale)
    parts = [f'<a href="{path}">{esc(name)}</a>' for name, path in trail[:-1]]
    parts.append(f'<span aria-current="page">{esc(trail[-1][0])}</span>')
    separator = '<span aria-hidden="true">/</span>'
    return f'<nav class="breadcrumbs" aria-label="{esc(LOCALES[locale]["breadcrumb"])}">{separator.join(parts)}</nav>'


def comparison_schema_nodes(page_key: str, locale: str, name: str, description: str) -> list[dict]:
    url = canonical(PATHS[page_key][locale])
    rodinka = {"@type": "Organization", "@id": f"{SITE_URL}/#organization", "name": "Rodinka", "url": f"{SITE_URL}/"}
    nodes: list[dict] = [
        {
            "@type": "BreadcrumbList",
            "@id": f"{url}#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": index, "name": crumb, "item": canonical(path)}
                for index, (crumb, path) in enumerate(breadcrumb_trail(page_key, locale), 1)
            ],
        },
        rodinka,
    ]
    if page_key == "compare":
        nodes.append({
            "@type": "ItemList",
            "@id": f"{url}#comparisons",
            "name": cmp.HUB[locale]["list_title"],
            "itemListElement": [
                {"@type": "ListItem", "position": index, "name": compare_card(key, locale)[0], "url": canonical(PATHS[key][locale])}
                for index, key in enumerate((*VS_KEYS, "best"), 1)
            ],
        })
        return nodes
    competitors = [cmp.COMPETITORS[page_key.removeprefix("vs_")]] if page_key in VS_KEYS else [cmp.COMPETITORS[key] for key in cmp.COMPETITOR_ORDER]
    nodes.append({
        "@type": "Article",
        "@id": f"{url}#article",
        "headline": compare_copy(page_key, locale)["h1"],
        "name": name,
        "description": description,
        "inLanguage": LOCALES[locale]["lang"],
        "datePublished": cmp.VERIFIED_ON,
        "dateModified": cmp.VERIFIED_ON,
        "author": {"@id": rodinka["@id"]},
        "publisher": {"@id": rodinka["@id"]},
        "mainEntityOfPage": {"@id": f"{url}#webpage"},
        "image": {"@id": f"{og_image_url(locale)}#image"},
        "about": {"@id": f"{SITE_URL}/#webapp"},
        "mentions": [
            {"@type": "SoftwareApplication", "name": item["name"], "url": item["site"], "applicationCategory": "LifestyleApplication"}
            for item in competitors
        ],
    })
    return nodes


def compare_direct_answer(page_key: str, locale: str) -> str:
    question, answer = compare_copy(page_key, locale)["answer"]
    return f'''      <section class="proof-section direct-answer proof-section--text" aria-labelledby="direct-answer-{page_key}">
        <div class="proof-copy">
          <p class="section-kicker">{DIRECT_ANSWER_LABELS[locale]}</p>
          <h2 id="direct-answer-{page_key}">{esc(question)}</h2>
          <p>{esc(answer)}</p>
        </div>
      </section>'''


def compare_disclosure(locale: str) -> str:
    common = cmp.COMMON[locale]
    verified = common["verified"].format(date=cmp.VERIFIED_LABEL[locale])
    return f'''        <aside class="compare-disclosure" aria-labelledby="compare-disclosure-title"><h2 id="compare-disclosure-title">{esc(common["disclosure_title"])}</h2><p>{esc(common["disclosure"])} <time datetime="{cmp.VERIFIED_ON}">{esc(verified)}</time></p><a class="card-link" href="{SUPPORT_PAGE_URL}" target="_blank" rel="noopener">{esc(common["support"])} <span aria-hidden="true">↗</span><span class="visually-hidden"> ({esc(LOCALES[locale]["new_tab"])})</span></a></aside>'''


def compare_hero(page_key: str, locale: str, anchor: str, anchor_label: str) -> str:
    data = compare_copy(page_key, locale)
    cfg = LOCALES[locale]
    eyebrow = data.get("eyebrow") or cmp.COMMON[locale]["section"].upper()
    return f'''        <div class="topic-hero-wrap">
          <header class="topic-hero">{render_breadcrumbs(page_key, locale)}<p class="section-kicker">{tone_icon("calendar", "compare")}{esc(eyebrow)}</p><h1>{esc(data["h1"])}</h1><p class="topic-lead">{esc(data["lead"])}</p><div class="hero-actions">{store_buttons(locale, "hero")} <a class="text-link" href="#{anchor}">{esc(anchor_label)} <span aria-hidden="true">↓</span></a></div></header>
        </div>'''


def compare_cta(page_key: str, locale: str) -> str:
    data = compare_copy(page_key, locale)
    cfg = LOCALES[locale]
    return f'''      <section class="cta-section"><div class="cta-card"><p class="section-kicker">Rodinka</p><h2>{esc(data["cta_title"])}</h2><p>{esc(data["cta_text"])}</p><div class="cta-actions">{store_buttons(locale, "content")} </div><small class="form-note">{esc(cfg["cta_note"])}</small></div></section>'''


def status_badge(status: str, locale: str) -> str:
    if status == "info":
        return ""
    return f'<span class="status-badge" data-status="{status}">{esc(cmp.STATUS_LABELS[locale][status])}</span>'


def render_compare_table(competitor: str, locale: str, source_numbers: dict[str, int]) -> str:
    data = cmp.COMPETITORS[competitor]
    common = cmp.COMMON[locale]
    name = data["name"]
    body = []
    for area, status, note, sources in data["rows"]:
        own_status, own_note = cmp.RODINKA[area]
        refs = "".join(
            f'<a class="source-ref" href="#zdroj-{competitor}-{key}" aria-label="{esc(common["source_ref"])} {source_numbers[key]}">{source_numbers[key]}</a>'
            for key in sources
        )
        body.append(
            f'<tr><th scope="row">{esc(cmp.AREAS[area][locale])}</th>'
            f'<td data-label="Rodinka">{status_badge(own_status, locale)}<p>{esc(own_note[locale])}</p></td>'
            f'<td data-label="{esc(name)}">{status_badge(status, locale)}<p>{esc(note[locale])} <span class="source-refs">{refs}</span></p></td></tr>'
        )
    return f'''        <section class="content-section compare-table-section" id="tabulka" aria-labelledby="compare-table-title">
          <div class="section-copy"><h2 id="compare-table-title">{esc(common["table_title"])}</h2><p>{esc(common["legend"])}</p></div>
          <table class="compare-table">
            <caption class="visually-hidden">{esc(common["table_caption"].format(name=name))}</caption>
            <thead><tr><th scope="col">{esc(common["area"])}</th><th scope="col">Rodinka</th><th scope="col">{esc(name)}</th></tr></thead>
            <tbody>{"".join(body)}</tbody>
          </table>
        </section>'''


def compare_list(items: tuple[str, ...]) -> str:
    return "".join(f"<li>{esc(item)}</li>" for item in items)


def render_sources(competitor: str, locale: str, source_numbers: dict[str, int]) -> str:
    data = cmp.COMPETITORS[competitor]
    common = cmp.COMMON[locale]
    verified = common["verified"].format(date=cmp.VERIFIED_LABEL[locale])
    items = "".join(
        f'<li id="zdroj-{competitor}-{key}" value="{source_numbers[key]}"><a href="{esc(url)}" rel="noopener" lang="en">{esc(label)}</a></li>'
        for key, (url, label) in data["sources"].items()
        if key in source_numbers
    )
    return f'''        <section class="content-section compare-sources" aria-labelledby="sources-title">
          <div class="section-copy"><h2 id="sources-title">{esc(common["sources_title"])}</h2><p>{esc(common["sources_intro"].format(name=data["name"]))} <time datetime="{cmp.VERIFIED_ON}">{esc(verified)}</time></p></div>
          <ol class="source-list">{items}</ol>
        </section>'''


def render_comparison(competitor: str, locale: str) -> str:
    page_key = f"vs_{competitor}"
    data = cmp.COMPARISON_PAGES[competitor][locale]
    common = cmp.COMMON[locale]
    cfg = LOCALES[locale]
    name = cmp.COMPETITORS[competitor]["name"]
    # Number the sources in the order the table first cites them.
    source_numbers: dict[str, int] = {}
    for _, _, _, sources in cmp.COMPETITORS[competitor]["rows"]:
        for key in sources:
            source_numbers.setdefault(key, len(source_numbers) + 1)
    scenarios = "".join(f'<article class="scenario-card"><h3>{esc(title)}</h3><p>{esc(text)}</p></article>' for title, text in data["scenarios"])
    answers = "".join(f'<article class="answer"><h3>{esc(question)}</h3><p>{esc(answer)}</p></article>' for question, answer in data["faq"])
    verdict = "".join(f"<p>{esc(paragraph)}</p>" for paragraph in data["verdict"])
    own_pricing, other_pricing = data["pricing"]
    others = [key for key in (*VS_KEYS, "best", "compare") if key != page_key]
    related = "".join(related_card(key, locale) for key in others[:3])
    main = f'''      <article class="topic-page compare-page">
{compare_hero(page_key, locale, "tabulka", common["table_title"])}
{compare_direct_answer(page_key, locale)}
{compare_disclosure(locale)}
        <section class="content-section" aria-labelledby="fit-title">
          <div class="section-copy"><h2 id="fit-title">{esc(common["fit_title"])}</h2></div>
          <div class="compare-pair">
            <article class="compare-card surface is-rodinka"><h3>{esc(common["fit_rodinka"])}</h3><ul>{compare_list(data["fit_rodinka"])}</ul></article>
            <article class="compare-card surface"><h3>{esc(common["fit_comp"].format(name=name))}</h3><ul>{compare_list(data["fit_comp"])}</ul></article>
          </div>
        </section>
{render_compare_table(competitor, locale, source_numbers)}
        <section class="content-section" aria-labelledby="scenarios-title"><div class="section-copy"><h2 id="scenarios-title">{esc(common["scenarios_title"])}</h2></div><div class="scenario-grid">{scenarios}</div></section>
        <section class="content-section" aria-labelledby="pros-title">
          <div class="section-copy"><h2 id="pros-title">{esc(common["pros_title"])}</h2></div>
          <div class="compare-pair">
            <article class="compare-card surface is-rodinka"><h3>Rodinka</h3><h4>{esc(common["pros"])}</h4><ul class="is-pros">{compare_list(data["rodinka_pros"])}</ul><h4>{esc(common["cons"])}</h4><ul class="is-cons">{compare_list(data["rodinka_cons"])}</ul></article>
            <article class="compare-card surface"><h3>{esc(name)}</h3><h4>{esc(common["pros"])}</h4><ul class="is-pros">{compare_list(data["comp_pros"])}</ul><h4>{esc(common["cons"])}</h4><ul class="is-cons">{compare_list(data["comp_cons"])}</ul></article>
          </div>
        </section>
        <section class="content-section" aria-labelledby="pricing-title">
          <div class="section-copy"><h2 id="pricing-title">{esc(common["pricing_title"])}</h2></div>
          <div class="compare-pair">
            <article class="compare-card surface is-rodinka"><h3>Rodinka</h3><p>{esc(own_pricing)}</p><a class="card-link" href="{PATHS["pricing"][locale]}">{esc(INFO_COMMON[locale]["links"]["pricing"])} <span aria-hidden="true">→</span></a></article>
            <article class="compare-card surface"><h3>{esc(name)}</h3><p>{esc(other_pricing)}</p></article>
          </div>
        </section>
        <section class="content-section answers-section" aria-labelledby="faq-title"><div class="section-copy"><h2 id="faq-title">{esc(common["faq_title"])}</h2></div><div class="answers-list">{answers}</div></section>
        <section class="content-section compare-verdict" aria-labelledby="verdict-title"><div class="section-copy"><h2 id="verdict-title">{esc(common["verdict_title"])}</h2>{verdict}</div></section>
{render_sources(competitor, locale, source_numbers)}
        <aside class="related-section" aria-labelledby="related-title"><p class="section-kicker">{esc(cfg["related_kicker"])}</p><h2 id="related-title">{esc(common["more_title"])}</h2><ul class="related-grid">{related}</ul></aside>
      </article>
{compare_cta(page_key, locale)}'''
    return page_shell(page_key, locale, data, main)


def render_compare_hub(locale: str) -> str:
    data = cmp.HUB[locale]
    common = cmp.COMMON[locale]
    cards = "".join(
        f'<li><a href="{PATHS[key][locale]}"><strong>{esc(heading)}</strong><span>{esc(teaser)}</span></a></li>'
        for key in (*VS_KEYS, "best")
        for heading, teaser in (compare_card(key, locale),)
    )
    method = "".join(f'<article class="scenario-card"><h3>{esc(title)}</h3><p>{esc(text)}</p></article>' for title, text in data["method"])
    main = f'''      <article class="topic-page compare-page">
{compare_hero("compare", locale, "srovnani-seznam", data["list_title"])}
{compare_direct_answer("compare", locale)}
        <section class="content-section" id="srovnani-seznam" aria-labelledby="compare-list-title"><div class="section-copy"><h2 id="compare-list-title">{esc(data["list_title"])}</h2></div><ul class="directory-list compare-directory">{cards}</ul></section>
        <section class="content-section" aria-labelledby="method-title"><div class="section-copy"><h2 id="method-title">{esc(data["method_title"])}</h2></div><div class="scenario-grid compare-method">{method}</div></section>
{compare_disclosure(locale)}
      </article>
{compare_cta("compare", locale)}'''
    return page_shell("compare", locale, data, main)


def render_guide(locale: str) -> str:
    data = cmp.GUIDE[locale]
    cfg = LOCALES[locale]
    common = cmp.COMMON[locale]
    criteria = "".join(f'<li><span>{i}</span><div><h3>{esc(title)}</h3><p>{esc(text)}</p></div></li>' for i, (title, text) in enumerate(data["criteria"], 1))
    apps = []
    for key in ("rodinka", *cmp.COMPETITOR_ORDER):
        fit, watch = data["apps"][key]
        name = "Rodinka" if key == "rodinka" else cmp.COMPETITORS[key]["name"]
        if key == "rodinka":
            link = f'<a class="card-link" href="{PATHS["app"][locale]}">{esc(cfg["app_label"])} <span aria-hidden="true">→</span></a>'
        else:
            link = f'<a class="card-link" href="{PATHS[f"vs_{key}"][locale]}">{esc(common["read_compare"])}: Rodinka vs {esc(name)} <span aria-hidden="true">→</span></a>'
        classes = "compare-card surface" + (" is-rodinka" if key == "rodinka" else "")
        apps.append(f'<article class="{classes}"><h3>{esc(name)}</h3><p><strong>{esc(data["fit_label"])}</strong> {esc(fit)}</p><p><strong>{esc(data["watch_label"])}</strong> {esc(watch)}</p>{link}</article>')
    answers = "".join(f'<article class="answer"><h3>{esc(question)}</h3><p>{esc(answer)}</p></article>' for question, answer in data["faq"])
    related = "".join(related_card(key, locale) for key in ("compare", "planner", "calendar"))
    main = f'''      <article class="topic-page compare-page">
{compare_hero("best", locale, "jak-vybrat", data["criteria_title"])}
{compare_direct_answer("best", locale)}
        <section class="help-section" id="jak-vybrat"><div class="section-copy"><h2>{esc(data["criteria_title"])}</h2></div><ol class="help-steps">{criteria}</ol></section>
        <section class="content-section" aria-labelledby="apps-title"><div class="section-copy"><h2 id="apps-title">{esc(data["apps_title"])}</h2><p>{esc(data["apps_intro"])}</p></div><div class="compare-pair compare-apps">{"".join(apps)}</div></section>
{compare_disclosure(locale)}
        <section class="content-section answers-section" aria-labelledby="faq-title"><div class="section-copy"><h2 id="faq-title">{esc(common["faq_title"])}</h2></div><div class="answers-list">{answers}</div></section>
        <aside class="related-section" aria-labelledby="related-title"><p class="section-kicker">{esc(cfg["related_kicker"])}</p><h2 id="related-title">{esc(cfg["related"])}</h2><ul class="related-grid">{related}</ul></aside>
      </article>
{compare_cta("best", locale)}'''
    return page_shell("best", locale, data, main)


def write_page(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def render_founder(locale: str) -> str:
    title, _, _, description, sms, intro, sections, closing, contact = founder.COPY[locale]
    metadata = {
        "title": f"{title} | Lukáš Sitta",
        "description": description,
        "og_title": title,
        "og_description": description,
        "og_alt": HOME[locale]["og_alt"],
    }
    links = {key: esc(PATHS[key][locale]) for key in ("shopping", "documents", "memories")}
    section_markup = []
    for heading, *paragraphs in sections:
        # The story copy includes inline links to the localized feature pages.
        body = "\n".join(f"          <p>{paragraph.format(**links)}</p>" for paragraph in paragraphs)
        section_markup.append(f'''        <section>
          <h2>{esc(heading)}</h2>
{body}
        </section>''')
    story = "\n".join(section_markup)
    main = f'''      <article class="founder-story">
        <header class="founder-intro">
          <h1>{esc(title)}</h1>
          <blockquote><p>{esc(sms)}</p></blockquote>
          <p>{esc(intro)}</p>
        </header>
{story}
        <footer class="founder-signature">
          <p>{esc(closing)}</p>
          <p><strong>Lukáš Sitta</strong></p>
          <a class="text-link" href="mailto:social@mojerodinka.cz">{esc(contact)}</a>
        </footer>
      </article>'''
    return page_shell("founder", locale, metadata, main)


def render_sitemap() -> str:
    page_order = ("home", *TOPIC_KEYS, *COMPARE_KEYS, *INFO_KEYS, "founder", *blog.PATHS)
    if news.RELEASE_NEWS_PUBLISHED:
        page_order += ("news",)
    urls = "\n".join(
        f"  <url><loc>{canonical(PATHS[page_key][locale])}</loc></url>"
        for locale in LOCALE_CODES
        for page_key in (*page_order, *ft.page_keys(locale, FREE_TOOL_PATHS))
    )
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}
</urlset>
'''


# Short labels for llms.txt, breadcrumbs and the footer. Kept next to the paths so
# a new topic family cannot be added to PATHS and silently skipped here.
LLMS_LABELS = {
    "cs": {"home": "Rodinka", "planner": "Rodinný plánovač", "calendar": "Rodinný kalendář", "shopping": "Sdílený nákupní seznam", "chores": "Úkoly pro rodinu", "meals": "Plánování jídel", "trips": "Rodinné výlety", "memories": "Rodinné vzpomínky", "documents": "Hlídání platnosti dokladů", "baby": "Příprava na miminko", "app": "Aplikace pro rodinu", "circle": "Rodina napříč generacemi", "compare": "Srovnání rodinných plánovačů", "vs_familia": "Rodinka vs Familia", "vs_familywall": "Rodinka vs FamilyWall", "vs_cozi": "Rodinka vs Cozi", "best": "Jak vybrat rodinný plánovač", "pricing": "Ceník", "refunds": "Zásady refundací", "terms": "Podmínky používání", "privacy": "Zásady ochrany soukromí"},
    "sk": {"home": "Rodinka", "planner": "Rodinný plánovač", "calendar": "Rodinný kalendár", "shopping": "Zdieľaný nákupný zoznam", "chores": "Úlohy pre rodinu", "meals": "Plánovanie jedál", "trips": "Rodinné výlety", "memories": "Rodinné spomienky", "documents": "Stráženie platnosti dokladov", "baby": "Príprava na bábätko", "app": "Aplikácia pre rodinu", "circle": "Rodina naprieč generáciami", "compare": "Porovnanie rodinných plánovačov", "vs_familia": "Rodinka vs Familia", "vs_familywall": "Rodinka vs FamilyWall", "vs_cozi": "Rodinka vs Cozi", "best": "Ako vybrať rodinný plánovač", "pricing": "Cenník", "refunds": "Zásady refundácií", "terms": "Podmienky používania", "privacy": "Zásady ochrany súkromia"},
    "en": {"home": "Rodinka", "planner": "Family planner", "calendar": "Family calendar", "shopping": "Shared shopping list", "chores": "Family chores", "meals": "Meal planning", "trips": "Family trips", "memories": "Family memories", "documents": "Document expiry reminders", "baby": "Preparing for a baby", "app": "Family organizer app", "circle": "Family across generations", "compare": "Family planner comparison", "vs_familia": "Rodinka vs Familia", "vs_familywall": "Rodinka vs FamilyWall", "vs_cozi": "Rodinka vs Cozi", "best": "How to choose a family planner", "pricing": "Pricing", "refunds": "Refund policy", "terms": "Terms of use", "privacy": "Privacy policy"},
}

LLMS_SECTIONS = (("cs", "Czech (default)"), ("sk", "Slovak"), ("en", "English"), ("de", "German"), ("pl", "Polish"))


def render_llms_txt() -> str:
    sections = []
    for locale, heading in LLMS_SECTIONS:
        links = "\n".join(
            f'- [{LLMS_LABELS[locale][key]}]({canonical(PATHS[key][locale])})'
            for key in ("home", *TOPIC_KEYS, *COMPARE_KEYS, *INFO_KEYS, *LEGAL_KEYS)
        )
        links += f'\n- [{founder.COPY[locale][0]}]({canonical(PATHS["founder"][locale])})'
        links += f'\n- [{blog.L[locale].title}]({canonical(PATHS[blog.ARCHIVE][locale])})'
        if news.RELEASE_NEWS_PUBLISHED:
            links += f'\n- [{news.COPY[locale]["short"]}]({canonical(PATHS["news"][locale])})'
        if locale in FREE_TOOL_PATHS.get(ft.CATALOG_KEY, {}):
            links += f'\n- [{ft.CATALOG[locale]["title"]}]({canonical(PATHS[ft.CATALOG_KEY][locale])})'
            links += "".join(
                f'\n- [{tool.editions[locale].title}]({canonical(PATHS[ft.PREFIX + tool.id][locale])})'
                for tool in ft.TOOLS if locale in tool.editions
            )
        sections.append(f"## {heading}\n{links}")
    body = "\n\n".join(sections)
    return f"""# Rodinka

> Rodinka is a family organizer for a shared calendar, household chores, shopping lists, meal planning, family trips, family memories, document expiry reminders and practical preparation for a new family member. Grandparents and other helpers can confirm the sessions they accompany by link or sign in as helpers who see only those sessions; one account can belong to several families. The product name is Rodinka. The canonical website is {SITE_URL}/ and the web application is {APP_URL}.

{body}
"""


# ---------------------------------------------------------------------------
# Pricing and refund policy. Public, sign-in-free pages that Paddle reviews
# before it approves live payments. The facts come from the app repository:
# Pro benefits from Rodinka/docs/FAMILY_ENTITLEMENTS.md and the Paddle checkout
# copy, cancellation and refund behaviour from Rodinka/docs/PADDLE_BILLING.md,
# and the refund rules from the official Paddle Refund Policy (31 March 2026).
# Terms and Privacy already live in the app and are only linked, never copied.

INFO_KEYS = ("pricing", "refunds")
# Terms and Privacy are rendered from data/legal-content.json, a synced copy of
# the app's own legal pages (tools/sync_legal_content.mjs); never edit it here.
LEGAL_KEYS = ("terms", "privacy")
LEGAL_CONTENT_FILE = ROOT / "data" / "legal-content.json"
SUPPORT_PAGE_URL = f"{APP_URL}/support"
PADDLE_REFUND_POLICY_URL = "https://www.paddle.com/legal/refund-policy"
PADDLE_BUYER_URL = "https://paddle.net"


INFO_COMMON = {'cs': {'legal_kicker': 'PODMÍNKY A ZÁSADY',
        'legal_title': 'Všechny podmínky na jednom místě',
        'links': {'pricing': 'Ceník Rodinky',
                  'refunds': 'Zásady refundací',
                  'terms': 'Podmínky používání',
                  'privacy': 'Zásady ochrany soukromí',
                  'paddle_policy': 'Paddle Refund Policy',
                  'paddle_buyer': 'paddle.net – správa objednávek a refundace'},
        'updated': 'Poslední aktualizace: 5. 11. 2026'},
 'sk': {'legal_kicker': 'PODMIENKY A ZÁSADY',
        'legal_title': 'Všetky podmienky na jednom mieste',
        'links': {'pricing': 'Cenník Rodinky',
                  'refunds': 'Zásady refundácií',
                  'terms': 'Podmienky používania',
                  'privacy': 'Zásady ochrany súkromia',
                  'paddle_policy': 'Paddle Refund Policy',
                  'paddle_buyer': 'paddle.net – správa objednávok a refundácie'},
        'updated': 'Posledná aktualizácia: 5. 11. 2026'},
 'en': {'legal_kicker': 'TERMS AND POLICIES',
        'legal_title': 'Every policy in one place',
        'links': {'pricing': 'Rodinka pricing',
                  'refunds': 'Refund policy',
                  'terms': 'Terms of use',
                  'privacy': 'Privacy policy',
                  'paddle_policy': 'Paddle Refund Policy',
                  'paddle_buyer': 'paddle.net – manage orders and refunds'},
        'updated': 'Last updated: 5 November 2026'}}


INFO_PAGES = {'cs': {'pricing': {'title': 'Rodinka Free a Pro – srovnání funkcí | Rodinka',
                    'description': 'Rodinka Free je zdarma s 200 MiB úložiště. Pro přidává plánování, rodinnou ročenku a 5 GiB. '
                                   'Nové nákupy připravujeme; cenu uvidíte u dostupné nabídky.',
                    'og_title': 'Rodinka Free a Pro – srovnání funkcí',
                    'og_description': 'Rodinka Free je zdarma s 200 MiB úložiště. Pro přidává plánování, rodinnou ročenku a 5 '
                                      'GiB. Nové nákupy připravujeme; cenu uvidíte u dostupné nabídky.',
                    'og_alt': 'Rodinka – ceník verze Free a Rodinka Pro',
                    'eyebrow': 'CENÍK',
                    'h1': 'Ceník Rodinky',
                    'lead': 'Rodinku může celá rodina používat zdarma. Pro rozšiřuje plánování a úložiště. Nové nákupy '
                            'připravujeme a nemusí být dostupné pro každou platformu.',
                    'answer': ('Jak se liší Free a Pro?',
                               'Free je bezplatný rodinný organizér s 200 MiB. Pro přidává další funkce a 5 GiB pro konkrétní '
                               'rodinu. Nové nákupy se zavádějí postupně; dostupnost a konečnou cenu uvidíte až u skutečné '
                               'nabídky v aplikaci. Existující předplatné pokračuje podle svého prodejního kanálu.'),
                    'plans_title': 'Vyberte, co vaší rodině sedí',
                    'free': {'name': 'Rodinka Free',
                             'price': '0 Kč',
                             'period': 'zdarma',
                             'text': 'Pro každou rodinu, bez platební karty.',
                             'features': ('Sdílený kalendář, úkoly, nákupy, jídla, výlety, vzpomínky a hlídání dokladů',
                                          'Účty pro dospělé i děti a zapojení širší rodiny',
                                          '200 MiB pro rodinné fotografie'),
                             'cta': 'Začít zdarma'},
                    'pro': {'name': 'Rodinka Pro',
                            'text': 'Jedno předplatné pro celou rodinu.',
                            'features': ('Vše z Rodinky Free',
                                         'Rodinný týden a Rodinné scénáře s přípravami',
                                         'Navrhnout nákup a Navrhnout jídelníček',
                                         'Rodinná ročenka k tisku',
                                         '5 GiB pro rodinné fotografie',
                                         'Moment dne',
                                         'Vlastní barvy členů a rodinný accent',
                                         'Vlastní uspořádání hlavní navigace'),
                            'cta': 'Otevřít aplikaci',
                            'cta_note': 'Dospělý může objednat Pro jen tehdy, když aplikace zobrazí dostupnou nabídku s cenou a '
                                        'podmínkami.',
                            'price_status': 'Nové nákupy připravujeme'},
                    'price_note': 'Ceny zatím nezveřejňujeme. Před případným potvrzením nákupu uvidíte konečnou cenu včetně '
                                  'příslušných daní, období a pravidla obnovování v konkrétním kanálu.',
                    'sections': (('Rozdíl mezi Free a Pro',
                                  ('Kalendář, úkoly, nákupy, jídla, výlety, vzpomínky, doklady i zapojení širší rodiny máte ve '
                                   'verzi Free a Rodinka Pro je nijak neomezuje. Pro k nim přidává pomocníky pro dospělé: '
                                   'Rodinný týden s přehledem toho, co je v týdnu potřeba dořešit, Rodinné scénáře a z nich '
                                   'přípravy na cesty a akce, návrh nákupu podle vašich posledních nákupů, návrh jídelníčku z '
                                   'vaší knihovny jídel a Rodinnou ročenku jako PDF k tisku. Navíc 5 GiB místa na fotografie '
                                   'místo 200 MiB, Moment dne a možnost přizpůsobit si barvy a hlavní navigaci.',
                                   'Návrhy nákupu a jídelníčku vznikají jen z dat vaší rodiny a nic se neuloží, dokud je '
                                   'nepotvrdíte. Totéž můžete ve verzi Free přidat ručně.',
                                   'Rodinka Pro patří celé rodině. Stačí, když ji sjedná jeden dospělý, a výhody mají všichni '
                                   'členové této rodiny.',
                                   'Když Rodinka Pro skončí, nic se nemaže. Fotografie i uložené Momenty dne zůstanou a jdou dál '
                                   'prohlížet i mazat. Jen nové fotografie nad limit 200 MiB a nové Momenty dne už přidat nepůjde '
                                   'a vlastní barvy se přestanou používat.',
                                   'Rozpracované přípravy můžete po skončení Pro dál odškrtávat, upravovat a dokončit a už '
                                   'uložené PDF ročenky zůstávají vaše. Nové přípravy, úpravy scénářů, Rodinný týden, návrhy '
                                   'nákupu a jídelníčku i nový export ročenky vyžadují Rodinku Pro.')),
                                 ('Dostupnost a prodejní kanály',
                                  ('Pokud je nákup spuštěný, web používá Paddle jako prodejce (Merchant of Record), Android '
                                   'Google Play a iOS Apple App Store. BMC zůstává pouze pro existující předplatitele. '
                                   'Podrobnosti, smluvní role a postupy pro každý kanál jsou v podmínkách používání.',)),
                                 ('Obnovování a zrušení',
                                  ('Existující předplatné spravujte v kanálu a účtu původního nákupu. Vypnutí obnovy běžně '
                                   'ponechává Pro do konce zaplaceného období; smazání účtu ani odinstalování platby nezruší. '
                                   'Odstoupení, reklamace a refundace jsou samostatná práva.',))),
                    'cta_title': 'Začněte zdarma, nové nákupy Pro připravujeme',
                    'cta_text': 'Rodinku stáhnete z App Storu a Google Play, na počítači funguje v prohlížeči. Bez platební karty.'},
        'refunds': {'title': 'Zásady refundací předplatného Rodinka Pro | Rodinka',
                    'description': 'Zrušení, odstoupení, reklamace a vrácení peněz za Pro podle původního kanálu: Paddle, Google '
                                   'Play, App Store nebo dřívější BMC.',
                    'og_title': 'Zásady refundací Rodinky Pro',
                    'og_description': 'Zrušení, odstoupení, reklamace a vrácení peněz za Pro podle původního kanálu: Paddle, '
                                      'Google Play, App Store nebo dřívější BMC.',
                    'og_alt': 'Rodinka – zásady refundací předplatného Rodinka Pro',
                    'eyebrow': 'REFUNDACE',
                    'h1': 'Zásady refundací',
                    'lead': 'Zrušení, odstoupení, reklamace a vrácení peněz za Pro podle původního kanálu: Paddle, Google Play, '
                            'App Store nebo dřívější BMC.',
                    'answer': ('Kde požádat o zrušení nebo vrácení peněz?',
                               'Použijte původní kanál nákupu: Paddle, Google Play, Apple App Store nebo existující členství '
                               'BMC. S reklamací služby a zákonným odstoupením pomůže i provozovatel Rodinky. Pravidla níže '
                               'přebíráme ze společných podmínek; komerční refundace neomezují zákonná práva.'),
                    'sections': (),
                    'cta_title': 'Rodinka zůstává zdarma',
                    'cta_text': 'Bez předplatného můžete Rodinku dál používat ve verzi Free.'}},
 'sk': {'pricing': {'title': 'Rodinka Free a Pro – porovnanie funkcií | Rodinka',
                    'description': 'Rodinka Free je zadarmo s 200 MiB úložiska. Pro pridáva plánovanie, rodinnú ročenku a 5 GiB. '
                                   'Nové nákupy pripravujeme; cenu uvidíte pri dostupnej ponuke.',
                    'og_title': 'Rodinka Free a Pro – porovnanie funkcií',
                    'og_description': 'Rodinka Free je zadarmo s 200 MiB úložiska. Pro pridáva plánovanie, rodinnú ročenku a 5 '
                                      'GiB. Nové nákupy pripravujeme; cenu uvidíte pri dostupnej ponuke.',
                    'og_alt': 'Rodinka – cenník verzie Free a Rodinka Pro',
                    'eyebrow': 'CENNÍK',
                    'h1': 'Cenník Rodinky',
                    'lead': 'Rodinku môže celá rodina používať zadarmo. Pro rozširuje plánovanie a úložisko. Nové nákupy '
                            'pripravujeme a nemusia byť dostupné pre každú platformu.',
                    'answer': ('Ako sa líšia Free a Pro?',
                               'Free je bezplatný rodinný organizér s 200 MiB. Pro pridáva ďalšie funkcie a 5 GiB pre konkrétnu '
                               'rodinu. Nové nákupy sa zavádzajú postupne; dostupnosť a konečnú cenu uvidíte až pri skutočnej '
                               'ponuke v aplikácii. Existujúce predplatné pokračuje podľa svojho predajného kanála.'),
                    'plans_title': 'Vyberte, čo vašej rodine sedí',
                    'free': {'name': 'Rodinka Free',
                             'price': '0 Kč',
                             'period': 'zadarmo',
                             'text': 'Pre každú rodinu, bez platobnej karty.',
                             'features': ('Zdieľaný kalendár, úlohy, nákupy, jedlá, výlety, spomienky a stráženie dokladov',
                                          'Účty pre dospelých aj deti a zapojenie širšej rodiny',
                                          '200 MiB na rodinné fotografie'),
                             'cta': 'Začať zadarmo'},
                    'pro': {'name': 'Rodinka Pro',
                            'text': 'Jedno predplatné pre celú rodinu.',
                            'features': ('Všetko z Rodinky Free',
                                         'Rodinný týždeň a Rodinné scenáre s prípravami',
                                         'Navrhnúť nákup a Navrhnúť jedálniček',
                                         'Rodinná ročenka na tlač',
                                         '5 GiB na rodinné fotografie',
                                         'Moment dňa',
                                         'Vlastné farby členov a rodinný accent',
                                         'Vlastné usporiadanie hlavnej navigácie'),
                            'cta': 'Otvoriť aplikáciu',
                            'cta_note': 'Dospelý môže objednať Pro len vtedy, keď aplikácia zobrazí dostupnú ponuku s cenou a '
                                        'podmienkami.',
                            'price_status': 'Nové nákupy pripravujeme'},
                    'price_note': 'Ceny zatiaľ nezverejňujeme. Pred prípadným potvrdením nákupu uvidíte konečnú cenu vrátane '
                                  'príslušných daní, obdobie a pravidlá obnovovania v konkrétnom kanáli.',
                    'sections': (('Rozdiel medzi Free a Pro',
                                  ('Kalendár, úlohy, nákupy, jedlá, výlety, spomienky, doklady aj zapojenie širšej rodiny máte '
                                   'vo verzii Free a Rodinka Pro ich nijako neobmedzuje. Pro k nim pridáva pomocníkov pre '
                                   'dospelých: Rodinný týždeň s prehľadom toho, čo treba v týždni doriešiť, Rodinné scenáre a z '
                                   'nich prípravy na cesty a akcie, návrh nákupu podľa vašich posledných nákupov, návrh '
                                   'jedálnička z vašej knižnice jedál a Rodinnú ročenku ako PDF na tlač. Navyše 5 GiB miesta na '
                                   'fotografie namiesto 200 MiB, Moment dňa a možnosť prispôsobiť si farby a hlavnú navigáciu.',
                                   'Návrhy nákupu a jedálnička vznikajú len z údajov vašej rodiny a nič sa neuloží, kým ich '
                                   'nepotvrdíte. To isté môžete vo verzii Free pridať ručne.',
                                   'Rodinka Pro patrí celej rodine. Stačí, keď ju uzatvorí jeden dospelý, a výhody majú všetci '
                                   'členovia tejto rodiny.',
                                   'Keď Rodinka Pro skončí, nič sa nemaže. Fotografie aj uložené Momenty dňa zostanú a dajú sa '
                                   'ďalej prezerať aj mazať. Iba nové fotografie nad limit 200 MiB a nové Momenty dňa už pridať '
                                   'nepôjde a vlastné farby sa prestanú používať.',
                                   'Rozpracované prípravy môžete po skončení Pro ďalej odškrtávať, upravovať a dokončiť a už '
                                   'uložené PDF ročenky zostávajú vaše. Nové prípravy, úpravy scenárov, Rodinný týždeň, návrhy '
                                   'nákupu a jedálnička aj nový export ročenky vyžadujú Rodinku Pro.')),
                                 ('Dostupnosť a predajné kanály',
                                  ('Ak je nákup spustený, web používa Paddle ako predajcu (Merchant of Record), Android Google '
                                   'Play a iOS Apple App Store. BMC zostáva iba pre existujúcich predplatiteľov. Podrobnosti, '
                                   'zmluvné roly a postupy pre každý kanál sú v podmienkach používania.',)),
                                 ('Obnovovanie a zrušenie',
                                  ('Existujúce predplatné spravujte v kanáli a účte pôvodného nákupu. Vypnutie obnovy bežne '
                                   'ponecháva Pro do konca zaplateného obdobia; zmazanie účtu ani odinštalovanie platby nezruší. '
                                   'Odstúpenie, reklamácia a refundácia sú samostatné práva.',))),
                    'cta_title': 'Začnite zadarmo, nové nákupy Pro pripravujeme',
                    'cta_text': 'Rodinku stiahnete z App Store a Google Play, na počítači funguje v prehliadači. Bez platobnej karty.'},
        'refunds': {'title': 'Zásady refundácií predplatného Rodinka Pro | Rodinka',
                    'description': 'Zrušenie, odstúpenie, reklamácia a vrátenie peňazí za Pro podľa pôvodného kanála: Paddle, '
                                   'Google Play, App Store alebo predchádzajúce BMC.',
                    'og_title': 'Zásady refundácií Rodinky Pro',
                    'og_description': 'Zrušenie, odstúpenie, reklamácia a vrátenie peňazí za Pro podľa pôvodného kanála: Paddle, '
                                      'Google Play, App Store alebo predchádzajúce BMC.',
                    'og_alt': 'Rodinka – zásady refundácií predplatného Rodinka Pro',
                    'eyebrow': 'REFUNDÁCIE',
                    'h1': 'Zásady refundácií',
                    'lead': 'Zrušenie, odstúpenie, reklamácia a vrátenie peňazí za Pro podľa pôvodného kanála: Paddle, Google '
                            'Play, App Store alebo predchádzajúce BMC.',
                    'answer': ('Kde požiadať o zrušenie alebo vrátenie peňazí?',
                               'Použite pôvodný kanál nákupu: Paddle, Google Play, Apple App Store alebo existujúce členstvo '
                               'BMC. S reklamáciou služby a zákonným odstúpením pomôže aj prevádzkovateľ Rodinky. Pravidlá '
                               'nižšie preberáme zo spoločných podmienok; komerčné refundácie neobmedzujú zákonné práva.'),
                    'sections': (),
                    'cta_title': 'Rodinka zostáva zadarmo',
                    'cta_text': 'Bez predplatného môžete Rodinku ďalej používať vo verzii Free.'}},
 'en': {'pricing': {'title': 'Rodinka Free and Pro – feature comparison | Rodinka',
                    'description': 'Rodinka Free costs nothing and includes 200 MiB. Pro adds planning, a family yearbook and 5 '
                                   'GiB. New purchases are being prepared; prices appear with available offers.',
                    'og_title': 'Rodinka Free and Pro – feature comparison',
                    'og_description': 'Rodinka Free costs nothing and includes 200 MiB. Pro adds planning, a family yearbook and '
                                      '5 GiB. New purchases are being prepared; prices appear with available offers.',
                    'og_alt': 'Rodinka – Free and Rodinka Pro pricing',
                    'eyebrow': 'PRICING',
                    'h1': 'Rodinka pricing',
                    'lead': 'The whole family can use Rodinka for free. Pro extends planning and storage. New purchases are '
                            'being prepared and may not be available on every platform.',
                    'answer': ('How do Free and Pro differ?',
                               'Free is a family organiser at no charge with 200 MiB. Pro adds features and 5 GiB for a specific '
                               'family. New purchases are being introduced gradually; availability and the final price appear '
                               'only with an actual in-app offer. Existing subscriptions continue through their original sales '
                               'channel.'),
                    'plans_title': 'Choose what suits your family',
                    'free': {'name': 'Rodinka Free',
                             'price': 'CZK 0',
                             'period': 'free',
                             'text': 'For every family, no payment card needed.',
                             'features': ('Shared calendar, chores, shopping, meals, trips, memories and document reminders',
                                          'Accounts for adults and children, and room for the extended family',
                                          '200 MiB for family photos'),
                             'cta': 'Start for free'},
                    'pro': {'name': 'Rodinka Pro',
                            'text': 'One subscription for the whole family.',
                            'features': ('Everything in Rodinka Free',
                                         'Family week and Family scenarios with preparations',
                                         'Suggest items and Suggest a meal plan',
                                         'Family yearbook ready to print',
                                         '5 GiB for family photos',
                                         'Moment of the Day',
                                         'Custom member colours and family accent',
                                         'Your own main navigation layout'),
                            'cta': 'Open the app',
                            'cta_note': 'An adult can order Pro only when the app displays an available offer with its price and '
                                        'terms.',
                            'price_status': 'New purchases are being prepared'},
                    'price_note': 'Prices are not published yet. Before confirming any purchase, the relevant channel will show '
                                  'the final price including applicable taxes, the period and renewal rules.',
                    'sections': (('Free and Pro compared',
                                  ('Calendar, chores, shopping, meals, trips, memories, documents and the extended family are '
                                   'all in Rodinka Free, and Rodinka Pro does not limit them. Pro adds helpers for the adults: '
                                   'the Family week, an overview of what still needs sorting that week; Family scenarios and the '
                                   'preparations you make from them for trips and events; suggested items based on your recent '
                                   'shopping; a suggested meal plan from your own meal library; and the Family yearbook as a '
                                   'print-ready PDF. On top of that come 5 GiB for photos instead of 200 MiB, Moment of the Day, '
                                   'and the option to personalise colours and the main navigation.',
                                   'Shopping and meal suggestions come only from your own family data, and nothing is saved '
                                   'until you confirm it. In Rodinka Free you can add the same things by hand.',
                                   'Rodinka Pro belongs to the whole family. One adult subscribes and every member of that '
                                   'family gets the benefits.',
                                   'When Rodinka Pro ends, nothing is deleted. Photos and saved Moments of the Day stay, and you '
                                   'can still view and delete them. You just cannot add new photos beyond the 200 MiB limit or '
                                   'new Moments of the Day, and custom colours stop being applied.',
                                   'Preparations already in progress can still be ticked off, edited and closed after Pro ends, '
                                   'and yearbook PDFs you have saved stay yours. New preparations, scenario edits, the Family '
                                   'week, shopping and meal suggestions and new yearbook exports need Rodinka Pro.')),
                                 ('Availability and sales channels',
                                  ('If purchases are enabled, the web uses Paddle as seller (Merchant of Record), Android uses '
                                   'Google Play and iOS uses Apple’s App Store. BMC is for existing subscribers only. The Terms '
                                   'of Use explain each channel’s contractual roles and procedures.',)),
                                 ('Renewal and cancellation',
                                  ('Manage an existing subscription through the original purchasing channel and account. Turning '
                                   'off renewal ordinarily preserves Pro until the end of the paid period; deleting the account '
                                   'or uninstalling the app does not stop payments. Withdrawal, defect claims and refunds are '
                                   'separate rights.',))),
                    'cta_title': 'Start for free; new Pro purchases are being prepared',
                    'cta_text': 'Get Rodinka from the App Store or Google Play, or use it in a browser on a computer. No payment card needed.'},
        'refunds': {'title': 'Rodinka Pro subscription refund policy | Rodinka',
                    'description': 'Pro cancellation, withdrawal, defect claims and refunds through the original channel: '
                                   'Paddle, Google Play, App Store or previous BMC memberships.',
                    'og_title': 'Rodinka Pro refund policy',
                    'og_description': 'Pro cancellation, withdrawal, defect claims and refunds through the original channel: '
                                      'Paddle, Google Play, App Store or previous BMC memberships.',
                    'og_alt': 'Rodinka – Rodinka Pro subscription refund policy',
                    'eyebrow': 'REFUNDS',
                    'h1': 'Refund policy',
                    'lead': 'Pro cancellation, withdrawal, defect claims and refunds through the original channel: Paddle, '
                            'Google Play, App Store or previous BMC memberships.',
                    'answer': ('Where do I request cancellation or a refund?',
                               'Use the original purchase channel: Paddle, Google Play, Apple’s App Store or an existing BMC '
                               'membership. Rodinka’s operator can also help with service defects and statutory withdrawal. The '
                               'rules below come from the shared Terms of Use; commercial refunds do not restrict statutory '
                               'rights.'),
                    'sections': (),
                    'cta_title': 'Rodinka stays free',
                    'cta_text': 'Without a subscription you can keep using Rodinka Free.'}}}


def info_link(key: str, locale: str) -> tuple[str, bool]:
    """Where a policy link points, and whether it leaves this website."""
    targets = {
        "paddle_policy": (PADDLE_REFUND_POLICY_URL, True),
        "paddle_buyer": (PADDLE_BUYER_URL, True),
    }
    if key in LEGAL_KEYS:
        return canonical(PATHS[key][locale]), False
    if key in INFO_KEYS:
        return PATHS[key][locale], False
    return targets[key]


def render_info_links(page_key: str, locale: str) -> str:
    common = INFO_COMMON[locale]
    cfg = LOCALES[locale]
    items = []
    for key, label in common["links"].items():
        if key == page_key:
            continue
        href, external = info_link(key, locale)
        attrs = ' target="_blank" rel="noopener"' if external else ""
        hidden = f'<span class="visually-hidden"> ({esc(cfg["new_tab"])})</span>' if external else ""
        arrow = "↗" if external else "→"
        items.append(f'<li><a href="{esc(href)}"{attrs}>{esc(label)}{hidden} <span aria-hidden="true">{arrow}</span></a></li>')
    return f'''        <aside class="related-section legal-links-section" aria-labelledby="legal-links-title"><p class="section-kicker">{esc(common["legal_kicker"])}</p><h2 id="legal-links-title">{esc(common["legal_title"])}</h2><ul class="legal-links">{"".join(items)}</ul><p class="legal-updated">{esc(common["updated"])}</p></aside>'''


def render_plans(locale: str) -> str:
    data = INFO_PAGES[locale]["pricing"]
    cfg = LOCALES[locale]
    free, pro = data["free"], data["pro"]
    free_benefits = tuple(free["features"])
    if news.RELEASE_NEWS_PUBLISHED:
        free_benefits += (news.COPY[locale]["free_benefit"],)
    free_features = "".join(f"<li>{esc(item)}</li>" for item in free_benefits)
    planning_features = tuple(item[0] for item in PRO_PLANNING_COPY[locale])
    if news.RELEASE_NEWS_PUBLISHED and news.OUTBOUND_CALENDAR_PUBLISHED:
        planning_features += (news.COPY[locale]["feed_benefit"],)
    features = (pro["features"][0], *planning_features, *pro["features"][1:])
    pro_features = "".join(f"<li>{esc(item)}</li>" for item in features)
    return f'''        <section class="content-section plans-section" id="plany" aria-labelledby="plans-title">
          <div class="section-copy"><h2 id="plans-title">{esc(data["plans_title"])}</h2></div>
          <div class="plan-grid">
            <article class="plan-card surface" aria-labelledby="plan-free"><h3 id="plan-free">{esc(free["name"])}</h3><p class="plan-price"><strong>{esc(free["price"])}</strong> <span>{esc(free["period"])}</span></p><p class="plan-text">{esc(free["text"])}</p><ul class="plan-features">{free_features}</ul><div class="plan-action">{store_buttons(locale, "pricing")}</div></article>
            <article class="plan-card plan-card--pro surface" aria-labelledby="plan-pro"><h3 id="plan-pro">{esc(pro["name"])}</h3><p class="plan-price"><strong>{esc(pro["price_status"])}</strong></p><p class="plan-text">{esc(pro["text"])}</p><ul class="plan-features">{pro_features}</ul><div class="plan-action"><a class="text-link" href="{APP_URL}" data-analytics-location="pricing">{esc(pro["cta"])} <span aria-hidden="true">→</span></a><small>{esc(pro["cta_note"])}</small></div></article>
          </div>
          <p class="plan-note">{esc(data["price_note"])}</p>
        </section>'''


def render_info(page_key: str, locale: str) -> str:
    data = INFO_PAGES[locale][page_key]
    cfg = LOCALES[locale]
    question, answer = data["answer"]
    section_copy = data["sections"]
    if page_key == "pricing":
        planning_sections = tuple((heading, (paragraph,)) for _, heading, paragraph in PRO_PLANNING_COPY[locale])
        if news.RELEASE_NEWS_PUBLISHED:
            heading, manual, ai = PHOTO_SHARE_COPY[locale]
            planning_sections += ((heading, (manual + ai,)),)
            if news.OUTBOUND_CALENDAR_PUBLISHED:
                release = news.COPY[locale]
                planning_sections += ((release["feed_heading"], (release["feed_text"], release["feed_safety"])),)
        section_copy = (section_copy[0], *planning_sections, *section_copy[1:])
    sections = "".join(
        f'<article class="answer"><h3>{esc(heading)}</h3><div class="answer-body">{"".join(f"<p>{esc(paragraph)}</p>" for paragraph in paragraphs)}</div></article>'
        for heading, paragraphs in section_copy
    )
    if page_key == "pricing":
        actions = f'{store_buttons(locale, "pricing")} <a class="text-link" href="#plany">{esc(data["plans_title"])} <span aria-hidden="true">↓</span></a>'
        if news.RELEASE_NEWS_PUBLISHED:
            actions += f' <a class="text-link" href="{PATHS["news"][locale]}">{esc(news.COPY[locale]["short"])}</a>'
        plans = render_plans(locale)
    else:
        terms_url, _ = info_link("terms", locale)
        actions = f'<a class="button button-primary button-lg" href="{terms_url}">{esc(INFO_COMMON[locale]["links"]["terms"])}</a>'
        refund_ids = {"availability", "paddle", "google-play", "app-store", "legacy-bmc", "withdrawal", "withdrawal-model", "defects", "complaints", "adr"}
        shared = load_legal_content()["languages"][locale]["terms"]["sections"]
        sections = render_legal_sections([section for section in shared if section.get("id") in refund_ids], locale)
        plans = ""
    support = ""
    if page_key == "refunds":
        support_label = SUPPORT_LABELS[locale]
        support = f'<p class="info-support"><a class="card-link" href="{SUPPORT_PAGE_URL}" target="_blank" rel="noopener">{esc(support_label)} <span aria-hidden="true">↗</span><span class="visually-hidden"> ({esc(cfg["new_tab"])})</span></a></p>'
    main = f'''      <article class="topic-page info-page">
        <div class="topic-hero-wrap">
          <header class="topic-hero"><nav class="breadcrumbs" aria-label="{esc(cfg["breadcrumb"])}"><a href="{cfg["home_path"]}">{esc(cfg["home"])}</a><span aria-hidden="true">/</span><span aria-current="page">{esc(LLMS_LABELS[locale][page_key])}</span></nav><p class="section-kicker">{esc(data["eyebrow"])}</p><h1>{esc(data["h1"])}</h1><p class="topic-lead">{esc(data["lead"])}</p><div class="hero-actions">{actions}</div></header>
        </div>
      <section class="proof-section direct-answer proof-section--text" aria-labelledby="direct-answer-{page_key}">
        <div class="proof-copy">
          <p class="section-kicker">{DIRECT_ANSWER_LABELS[locale]}</p>
          <h2 id="direct-answer-{page_key}">{esc(question)}</h2>
          <p>{esc(answer)}</p>
        </div>
      </section>
{plans}
        <section class="content-section answers-section"><div class="answers-list">{sections}</div>{support}</section>
{render_info_links(page_key, locale)}
      </article>
      <section class="cta-section"><div class="cta-card"><p class="section-kicker">Rodinka</p><h2>{esc(data["cta_title"])}</h2><p>{esc(data["cta_text"])}</p><div class="cta-actions">{store_buttons(locale, "pricing" if page_key == "pricing" else "content")} </div><small class="form-note">{esc(cfg["cta_note"])}</small></div></section>'''
    return page_shell(page_key, locale, data, main)


LEGAL_META = {'cs': {'terms': {'title': 'Podmínky používání Rodinky a pravidla obsahu | Rodinka',
                  'description': 'Provozovatel, Free a Pro, podmíněná dostupnost platebních kanálů, odstoupení, reklamace a '
                                 'spotřebitelská práva. Autoritativní znění je v aplikaci Rodinka.',
                  'og_alt': 'Rodinka – podmínky používání a pravidla obsahu',
                  'eyebrow': 'PODMÍNKY',
                  'answer': ('Co upravují podmínky Rodinky?',
                             'Provozovatel, Free a Pro, podmíněná dostupnost platebních kanálů, odstoupení, reklamace a '
                             'spotřebitelská práva. Autoritativní znění je v aplikaci Rodinka.')},
        'privacy': {'title': 'Zásady ochrany osobních údajů Rodinky | Rodinka',
                    'description': 'Jaké údaje Rodinka ukládá, proč a kdo k nim má přístup: rodinný prostor, zdravotní údaje, '
                                   'analytika, zpracovatelé včetně Paddle, uchování údajů a vaše práva.',
                    'og_alt': 'Rodinka – zásady ochrany osobních údajů',
                    'eyebrow': 'SOUKROMÍ',
                    'answer': ('Jak Rodinka zachází s osobními údaji?',
                               'Rodinka ukládá jen údaje, které do ní rodina zadá, a technické údaje nutné k provozu. Analytika '
                               'je ve výchozím stavu vypnutá, platební údaje zadáváte přímo Paddle a účet můžete kdykoli sami '
                               'smazat v aplikaci.')}},
 'sk': {'terms': {'title': 'Podmienky používania Rodinky a pravidlá obsahu | Rodinka',
                  'description': 'Prevádzkovateľ, Free a Pro, podmienená dostupnosť platobných kanálov, odstúpenie, reklamácie a '
                                 'spotrebiteľské práva. Autoritatívne znenie je v aplikácii Rodinka.',
                  'og_alt': 'Rodinka – podmienky používania a pravidlá obsahu',
                  'eyebrow': 'PODMIENKY',
                  'answer': ('Čo upravujú podmienky Rodinky?',
                             'Prevádzkovateľ, Free a Pro, podmienená dostupnosť platobných kanálov, odstúpenie, reklamácie a '
                             'spotrebiteľské práva. Autoritatívne znenie je v aplikácii Rodinka.')},
        'privacy': {'title': 'Zásady ochrany osobných údajov Rodinky | Rodinka',
                    'description': 'Aké údaje Rodinka ukladá, prečo a kto k nim má prístup: rodinný priestor, zdravotné údaje, '
                                   'analytika, sprostredkovatelia vrátane Paddle, uchovávanie údajov a vaše práva.',
                    'og_alt': 'Rodinka – zásady ochrany osobných údajov',
                    'eyebrow': 'SÚKROMIE',
                    'answer': ('Ako Rodinka zaobchádza s osobnými údajmi?',
                               'Rodinka ukladá iba údaje, ktoré do nej rodina zadá, a technické údaje nutné na prevádzku. '
                               'Analytika je v predvolenom stave vypnutá, platobné údaje zadávate priamo Paddle a účet môžete '
                               'kedykoľvek sami zmazať v aplikácii.')}},
 'en': {'terms': {'title': 'Rodinka terms of use and content guidelines | Rodinka',
                  'description': 'The operator, Free and Pro, conditional channel availability, withdrawal, defect claims and '
                                 'consumer rights. The authoritative text is in the Rodinka app.',
                  'og_alt': 'Rodinka – terms of use and content guidelines',
                  'eyebrow': 'TERMS',
                  'answer': ('What do Rodinka’s terms cover?',
                             'The operator, Free and Pro, conditional channel availability, withdrawal, defect claims and '
                             'consumer rights. The authoritative text is in the Rodinka app.')},
        'privacy': {'title': 'Rodinka privacy policy | Rodinka',
                    'description': 'What Rodinka stores, why and who can see it: the shared family space, health data, '
                                   'analytics, processors including Paddle, retention and your rights.',
                    'og_alt': 'Rodinka – privacy policy',
                    'eyebrow': 'PRIVACY',
                    'answer': ('How does Rodinka handle personal data?',
                               'Rodinka stores only what the family enters and the technical data needed to run the service. '
                               'Analytics is off by default, you enter payment details directly with Paddle, and you can delete '
                               'your account yourself in the app at any time.')}}}


# Czech proper names inside Slovak legal text (the Czech data-protection
# authority) are marked lang="cs" so screen readers and validators know.
CZECH_NAMES = ("Úřad pro ochranu osobních údajů (ÚOOÚ)", "Úřad pro ochranu osobních údajů", "Magistrát města Zlína")


def legal_text(value: str, locale: str) -> str:
    text = esc(value)
    if locale != "cs":
        for name in CZECH_NAMES:
            if name in text:
                return text.replace(name, f'<span lang="cs">{name}</span>', 1)
    return text


def load_legal_content() -> dict:
    return json.loads(LEGAL_CONTENT_FILE.read_text(encoding="utf-8"))


def render_legal_sections(sections: list[dict], locale: str) -> str:
    result = ""
    for section in sections:
        paragraphs = "".join(f"<p>{legal_text(paragraph, locale)}</p>" for paragraph in section["paragraphs"])
        items = "".join(f"<li>{legal_text(item, locale)}</li>" for item in section["items"])
        links = "".join(f'<li><a href="{esc(link["href"])}">{esc(link["label"])}</a></li>' for link in section.get("links", []))
        items_markup = f'<ul class="legal-list">{items}</ul>' if items else ""
        links_markup = f'<ul class="legal-links">{links}</ul>' if links else ""
        result += f'<article class="answer"><h3>{legal_text(section["heading"], locale)}</h3><div class="answer-body">{paragraphs}{items_markup}{links_markup}</div></article>'
    return result


def render_legal(page_key: str, locale: str, legal: dict) -> str:
    content = legal["languages"][locale]
    page = content[page_key]
    meta = LEGAL_META[locale][page_key]
    operator = legal["operator"]
    cfg = LOCALES[locale]
    data = {
        "title": meta["title"],
        "description": meta["description"],
        "og_title": page["title"],
        "og_description": meta["description"],
        "og_alt": meta["og_alt"],
    }
    question, answer = meta["answer"]
    sections = render_legal_sections(page["sections"], locale)
    operator_lines = [f"<p>{esc(operator['legalName'])}</p>"]
    if operator["address"]:
        operator_lines.append(f"<p>{esc(operator['address'])}</p>")
    if operator["registrationNumber"]:
        operator_lines.append(f"<p>{esc(content['registrationLabel'])}: {esc(operator['registrationNumber'])}</p>")
    if operator.get("businessRegister"):
        operator_lines.append(f'<p>{esc(content["businessRegisterLabel"])}: {legal_text(operator["businessRegister"], locale)}</p>')
    if operator.get("vatRegistered") is False:
        operator_lines.append(f'<p>{esc(content["notVatRegistered"])}</p>')
    if operator.get("contactPhone"):
        operator_lines.append(f'<p>{esc(content["phoneLabel"])}: {esc(operator["contactPhone"])}</p>')
    operator_lines.append(f'<p><a href="mailto:{esc(operator["contactEmail"])}">{esc(operator["contactEmail"])}</a></p>')
    sections += f'<article class="answer" id="provozovatel"><h3>{esc(content["operatorHeading"])}</h3><div class="answer-body">{"".join(operator_lines)}</div></article>'
    canonical_label = CANONICAL_LABELS[locale]
    intro = f'<p class="topic-lead">{legal_text(page["intro"], locale)}</p>' if page["intro"] else ""
    intro += f'<p><a href="{canonical(PATHS[page_key][locale])}">{esc(canonical_label)}</a></p>'
    main = f'''      <article class="topic-page info-page legal-page">
        <div class="topic-hero-wrap">
          <header class="topic-hero"><nav class="breadcrumbs" aria-label="{esc(cfg["breadcrumb"])}"><a href="{cfg["home_path"]}">{esc(cfg["home"])}</a><span aria-hidden="true">/</span><span aria-current="page">{esc(LLMS_LABELS[locale][page_key])}</span></nav><p class="section-kicker">{esc(meta["eyebrow"])}</p><h1>{esc(page["title"])}</h1>{intro}<p class="legal-updated">{esc(content["lastUpdated"])}</p></header>
        </div>
      <section class="proof-section direct-answer proof-section--text" aria-labelledby="direct-answer-{page_key}">
        <div class="proof-copy">
          <p class="section-kicker">{DIRECT_ANSWER_LABELS[locale]}</p>
          <h2 id="direct-answer-{page_key}">{esc(question)}</h2>
          <p>{esc(answer)}</p>
        </div>
      </section>
        <section class="content-section answers-section"><div class="answers-list">{sections}</div></section>
{render_info_links(page_key, locale)}
      </article>'''
    return page_shell(page_key, locale, data, main)


# ---------------------------------------------------------------------------
# German and Polish. Their copy lives in locale_de.py and locale_pl.py with the
# same shapes as the English entries above; install_locale() merges it into the
# shared structures so every template renders five languages the same way.

def install_locale(code: str, module) -> None:
    LOCALES[code] = module.LOCALE
    for key, path in module.PATHS.items():
        PATHS[key][code] = path
    OG_IMAGES[code] = f"/og-image-{code}.png"
    DIRECT_ANSWER_LABELS[code] = module.DIRECT_ANSWER_LABEL
    SUPPORT_LABELS[code] = module.SUPPORT_LABEL
    CANONICAL_LABELS[code] = module.CANONICAL_LABEL
    LANGUAGE_SWITCH[code] = module.LANGUAGE_SWITCH
    for name in (
        "DIRECT_ANSWERS", "HOME", "HOME_FOCUS", "HOME_START", "HOME_FAMILY_LAYER", "TRIP_MOCK",
        "HOME_BABY_STORY", "HOME_CIRCLE", "ESCORT_MOCK", "INVITE_MOCK", "HOME_TRUST",
        "HOME_PRO", "HOME_NOVAK", "HOME_SPOT", "TOPICS", "LLMS_LABELS", "INFO_COMMON", "INFO_PAGES", "LEGAL_META",
    ):
        globals()[name][code] = getattr(module, name)
    for key, (alt, caption) in module.PRODUCT_PROOFS.items():
        PRODUCT_PROOFS[key]["alt"][code] = alt
        PRODUCT_PROOFS[key]["caption"][code] = caption


install_locale("de", locale_de)
install_locale("pl", locale_pl)

FREE_TOOL_PATHS = ft.tool_paths()
PATHS.update(FREE_TOOL_PATHS)
PATHS["news"] = news.PATHS
PATHS.update(blog.PATHS)


def write_free_tool_pages(locale: str) -> None:
    if locale not in FREE_TOOL_PATHS.get(ft.CATALOG_KEY, {}):
        return
    meta, content = ft.render_catalog(locale, FREE_TOOL_PATHS, store_buttons)
    write_page(output_path(PATHS[ft.CATALOG_KEY][locale]), page_shell(ft.CATALOG_KEY, locale, meta, content))
    for tool in ft.TOOLS:
        if locale not in tool.editions:
            continue
        key = ft.PREFIX + tool.id
        feature = tool.editions[locale].feature
        feature_link = (PATHS[feature][locale], LLMS_LABELS[locale][feature])
        meta, content = ft.render_tool(tool, locale, FREE_TOOL_PATHS, feature_link, store_buttons)
        write_page(output_path(PATHS[key][locale]), page_shell(key, locale, meta, content))
        write_page(output_path(ft.editor_url(tool.id, locale)), ft.editor_document(tool.id, locale, tool.editions[locale].title))


def main() -> None:
    legal = load_legal_content()
    for locale in LOCALE_CODES:
        write_page(output_path(PATHS["home"][locale]), render_home(locale))
        write_page(output_path(PATHS["founder"][locale]), render_founder(locale))
        news_path = output_path(PATHS["news"][locale])
        if news.RELEASE_NEWS_PUBLISHED:
            write_page(news_path, render_release_news(locale))
        else:
            news_path.unlink(missing_ok=True)  # Only the five generated news outputs.
        for page_key in TOPIC_KEYS:
            write_page(output_path(PATHS[page_key][locale]), render_topic(page_key, locale))
        write_page(output_path(PATHS["compare"][locale]), render_compare_hub(locale))
        for competitor in cmp.COMPETITOR_ORDER:
            write_page(output_path(PATHS[f"vs_{competitor}"][locale]), render_comparison(competitor, locale))
        write_page(output_path(PATHS["best"][locale]), render_guide(locale))
        for page_key in INFO_KEYS:
            write_page(output_path(PATHS[page_key][locale]), render_info(page_key, locale))
        for page_key in LEGAL_KEYS:
            write_page(output_path(PATHS[page_key][locale]), render_legal(page_key, locale, legal))
        for key in blog.PATHS:
            content = blog.render(key, locale, PATHS, LOCALES[locale]["home"], LOCALES[locale]["breadcrumb"])
            write_page(output_path(PATHS[key][locale]), page_shell(key, locale, blog.metadata(key, locale), content))
        write_free_tool_pages(locale)
    write_page(ROOT / "sitemap.xml", render_sitemap())
    write_page(ROOT / "llms.txt", render_llms_txt())
    print(f"Generated {sum(len(locales) for key, locales in PATHS.items() if key != "news" or news.RELEASE_NEWS_PUBLISHED)} HTML pages, sitemap.xml and llms.txt.")


if __name__ == "__main__":
    main()
