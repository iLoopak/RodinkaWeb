"""Publication registry for the static family tools section."""

from dataclasses import dataclass, replace
from html import escape

from free_family_tools_copy import CATALOG_COPY, TOOL_COPY


@dataclass(frozen=True)
class Edition:
    slug: str
    title: str
    description: str
    category: str
    sample: str
    sample_alt: str
    instructions: tuple[str, ...]
    cta: str
    feature: str
    templates: tuple[str, ...]
    faq: tuple[tuple[str, str], ...] = ()
    related: tuple[str, ...] = ()
    localized_sample: bool = True


@dataclass(frozen=True)
class Tool:
    id: str
    months: tuple[int, ...]
    editions: dict[str, Edition]


# Add an edition only once its editor, exports, sample and copy ship together.
TOOLS = (
    Tool("painting", (), {"cs": Edition(
        slug="malovani",
        title="Malování online pro děti zdarma",
        description="Maluj prstem, myší nebo perem. Vodové barvy se vpíjejí do papíru a míchají jako akvarel. Obrázek si můžeš stáhnout.",
        category="Tvoření",
        sample="/assets/free-tools/examples/malovani.webp",
        sample_alt="Akvarelová krajina s horami, modrým jezerem a žlutým sluncem",
        instructions=(
            "Vyber barvu a maluj přímo na papír. Velikost štětce a množství vody si můžeš upravit.",
            "Překryj dva mokré tahy a sleduj míchání barev. Čistou vodou barvu rozpiješ, houbičkou ji zesvětlíš.",
            "Hotový obrázek si ulož jako PNG.",
        ),
        cta="Ukládejte si dětské obrázky a další vzpomínky do společného rodinného alba.",
        feature="memories",
        templates=(),
        faq=(
            ("Jak se barvy míchají?", "Mokré tahy se po překrytí prolínají a barva se postupně vpíjí. Když přidáš čistou vodu, pigment se znovu začne rozpíjet."),
            ("Dá se malovat na telefonu?", "Ano. Kresli prstem přímo na papír. Na počítači funguje myš a na podporovaném zařízení i pero s přítlakem."),
            ("Kam se obrázek ukládá?", "Malování běží v zařízení. Hotový obrázek si stáhni jako PNG před zavřením nebo obnovením stránky."),
        ),
        related=("greeting", "invitation"),
        localized_sample=False,
    )}),
    Tool("letter", (11, 12), {"cs": Edition(
        slug="dopis-od-jeziska",
        title="Dopis od Ježíška zdarma k vytištění",
        description="Vytvořte osobní dopis od Ježíška se jménem dítěte, vlastním textem a jedním ze šesti vánočních motivů. Stáhněte si PDF na A4 zdarma a bez účtu.",
        category="Vánoce",
        sample="/assets/free-tools/examples/dopis-od-jeziska.webp",
        sample_alt="Ukázka dopisu od Ježíška s betlémskou hvězdou nad zasněženým lesem",
        instructions=(
            "Vyberte motiv a textovou předlohu. Doplňte jméno a oslovení, například Milá Eliško. Horní ilustraci můžete nahradit vlastní fotkou.",
            "Připište pochvalu, přání nebo společný zážitek. Výsledný text i podpis můžete přepsat.",
            "Připravte PDF a stáhněte ho. Na tiskárně vyberte papír A4 a skutečnou velikost 100 %.",
        ),
        cta="Uchovávejte kouzelné okamžiky dětství v rodinných vzpomínkách.",
        feature="memories",
        templates=("magic", "nativity", "snow", "storybook", "elegant", "ink"),
        faq=(
            ("Jak vytisknout dopis doma?", "Otevřete stažené PDF a vyberte A4 na výšku. Pro černobílý tisk je připravený úsporný motiv se světlým pozadím."),
            ("Mohu napsat úplně vlastní dopis?", "Ano. Text předlohy i podpis můžete smazat nebo přepsat. Pokud se chcete vrátit k předloze, stiskněte Sestavit text z údajů."),
        ),
    )}),
    Tool("postcard", (11, 12), {"cs": Edition(
        slug="pohled-od-jeziska",
        title="Pohled od Ježíška zdarma k vytištění",
        description="Vyberte vánoční ilustraci a přidejte osobní vzkaz. Stáhněte pohled od Ježíška jako PDF A6 nebo A5 k tisku či obě strany jako PNG.",
        category="Vánoce",
        sample="/assets/free-tools/examples/pohled-od-jeziska.webp",
        sample_alt="Přední a zadní strana vánočního pohledu s betlémem a osobním vzkazem",
        instructions=(
            "Vyberte ilustraci nebo přidejte vlastní fotku a zvolte formát A6 nebo A5. Přední strana může být čistě obrázková.",
            "Na zadní stranu napište vzkaz nebo upravte text předlohy. Podpis Ježíška můžete vypnout.",
            "Pro domácí tisk stáhněte dvoustránkové PDF. Pokud máte jen papír A4, použijte variantu s ořezovými značkami.",
        ),
        cta="Uchovávejte kouzelné okamžiky dětství v rodinných vzpomínkách.",
        feature="memories",
        templates=("magic", "nativity", "snow", "storybook", "elegant", "ink"),
        faq=(
            ("Jak vytisknout přední a zadní stranu na jeden list?",
             "V tiskovém dialogu zvolte velikost papíru podle PDF, orientaci na šířku, skutečnou velikost 100 % a oboustranný tisk s otočením po kratší hraně. Při ručním tisku nejprve vytiskněte první stranu a druhou zkuste na obyčejném papíru. Směr vložení se liší podle tiskárny."),
            ("Jak pohled vystřihnout z A4?", "Připravte PDF na A4 s ořezovými značkami. Po oboustranném tisku ve skutečné velikosti 100 % veďte řez mezi protilehlými značkami v každém rohu."),
            ("Mohu poslat pohled jako obrázek?", "Ano. Přední a zadní stranu lze připravit a stáhnout samostatně jako PNG přímo z editoru."),
        ),
    )}),
    Tool("calendar", (10, 11, 12, 1), {"cs": Edition(
        slug="fotokalendar",
        title="Fotokalendář zdarma z vlastních fotek k vytištění",
        description="Vytvořte rodinný fotokalendář s vlastními fotkami, narozeninami a výročím. Vyberte rok a orientaci a stáhněte tiskové PDF A4 zdarma a bez účtu.",
        category="Kalendáře",
        sample="/assets/free-tools/examples/fotokalendar.webp",
        sample_alt="Ukázka ledna ve fotokalendáři A4 s rodinnou fotkou ze zimní procházky",
        instructions=(
            "Vyberte rok, vzhled a orientaci. Přidejte až 12 fotek pro měsíce a volitelně třináctou na titulní stranu.",
            "Fotky můžete přetáhnout na jiný měsíc nebo je jednotlivě vyměnit. U vybraného měsíce upravte přiblížení a polohu.",
            "Doplňte narozeniny, výročí nebo svátky. Projděte náhledy stran a stáhněte PDF A4.",
        ),
        cta="Rodinný kalendář nemusí viset jen na zdi. Plánujte společně v Rodince.",
        feature="calendar",
        templates=("minimal", "family", "play", "notes", "ink", "hero"),
        faq=(
            ("Kolik stran má fotokalendář?", "Každý měsíc má vlastní stranu A4. S titulní stranou má PDF 13 stran, bez ní 12. Můžete tisknout na výšku i na šířku."),
            ("Musím mít fotku pro každý měsíc?", "Nemusíte. Na stránce bez fotografie zůstane ilustrační výplň z vybrané šablony."),
            ("Jak správně vytisknout kalendář?", "V tiskovém dialogu vyberte papír A4, orientaci podle PDF a skutečnou velikost 100 %. Pro vazbu nebo zavěšení si můžete nechat širší horní okraj."),
            ("Kdy jsou k dispozici svátky?", "Pro Česko jsou dostupné roky 2026 a 2027. Pro rok 2027 lze zvolit také Slovensko, celostátní svátky Německa, Polsko nebo Anglii a Wales."),
        ),
    )}),
    Tool("vouchers", (12, 1, 2, 5, 6), {"cs": Edition(
        slug="rodinne-poukazky",
        title="Rodinné dárkové poukázky zdarma k vytištění",
        description="Vytvořte rodinné poukázky na společný čas, výlet nebo malé radosti. Upravte text, přidejte fotku a stáhněte sadu v PDF A4 nebo jednotlivé poukázky jako PNG.",
        category="Dárky",
        sample="/assets/free-tools/examples/rodinne-poukazky.webp",
        sample_alt="Tiskový arch s rodinnými poukázkami na velké objetí a společný výlet",
        instructions=(
            "Vyberte předlohu a vzhled. Poukázku můžete přepsat a doplnit jména, datum platnosti, podmínky nebo vlastní fotku.",
            "Přidejte další poukázky. Na každou tiskovou stranu A4 se vejdou až tři.",
            "Stáhněte PDF a vytiskněte ho ve skutečné velikosti 100 %. Jednotlivé poukázky můžete stáhnout také jako PNG.",
        ),
        cta="Darujte společný čas i digitálně. Rodinka má vlastní rodinné poukázky.",
        feature="app",
        templates=("botanical", "confetti", "classic", "ink"),
        faq=(
            ("Jak poukázky vystřihnout?", "Zapněte ořezové značky a v nastavení tisku vyberte papír A4 ve skutečné velikosti. Stříhejte v linii, kterou určují značky u rohů."),
            ("Mohu vytvořit poukázku bez data platnosti?", "Ano. Když necháte datum prázdné, na poukázce se datum nezobrazí."),
            ("Kolik poukázek mohu připravit najednou?", "Jedna sada obsahuje až 12 poukázek. Na každý list A4 se vejdou až tři."),
        ),
    )}),
    Tool("greeting", (11, 12, 1), {"cs": Edition(
        slug="vanocni-prani",
        title="Vánoční přání a PF zdarma s vlastní fotkou",
        description="Vytvořte vánoční přání, novoroční PF nebo obojí v jednom. Přidejte fotografii či koláž, upravte text a stáhněte PNG ke sdílení nebo PDF k tisku.",
        category="Vánoce a Nový rok",
        sample="/assets/free-tools/examples/vanocni-prani.webp",
        sample_alt="Ukázka vánočního přání s ilustrací zimní krajiny",
        instructions=(
            "Vyberte typ, motiv a formát přání. U PF si můžete změnit nabízený rok.",
            "Napište vlastní text a podpis. Místo ilustrace můžete přidat jednu fotku nebo koláž až ze tří obrázků.",
            "Stáhněte PNG pro sdílení nebo PDF pro domácí tisk. Pro skládací variantu vyberte A4 na šířku, tisk 100 % a list přeložte podle značek.",
        ),
        cta="Uložte společné sváteční chvíle do rodinných vzpomínek v Rodince.",
        feature="memories",
        templates=("magic", "snow", "storybook", "elegant", "ink"),
        faq=(
            ("Jak vytvořit PF bez vánočního textu?", "Vyberte Novoroční PF. Nabídnutý rok i text můžete libovolně změnit."),
            ("Mohu přání připravit bez fotky?", "Ano. Stačí si vybrat jeden z ilustrativních motivů. Vlastní fotka nebo koláž je volitelná."),
        ),
    )}),
    Tool("invitation", (), {"cs": Edition(
        slug="narozeninove-pozvanky",
        title="Narozeninové pozvánky zdarma s vlastní fotkou",
        description="Vytvořte pozvánku na dětskou nebo rodinnou oslavu. Vyberte jeden z devíti motivů, doplňte datum, místo, vlastní text a stáhněte PDF nebo PNG.",
        category="Oslavy",
        sample="/assets/free-tools/examples/narozeninove-pozvanky.webp",
        sample_alt="Ukázka narozeninové pozvánky s balónky, datem a místem oslavy",
        instructions=(
            "Vyberte motiv a formát A6 nebo A5. Ilustraci můžete nahradit vlastní fotkou.",
            "Doplňte jméno oslavence, datum, čas a místo. Podle potřeby přidejte vlastní text a kontakt pro potvrzení účasti.",
            "Stáhněte PDF k tisku nebo PNG, které můžete poslat hostům.",
        ),
        cta="Narozeniny, oslavy i rodinné výlety v jednom společném kalendáři.",
        feature="calendar",
        templates=("space", "dinos", "racing", "animals", "forest", "sports", "adventure", "balloons", "elegant"),
        faq=(
            ("Jak pozvánku vytisknout?", "V tiskovém dialogu vyberte rozměr podle PDF a skutečnou velikost 100 %. Pro delší text se lépe hodí A5."),
            ("Musím přidat fotku nebo uvést kontakt?", "Obě položky jsou volitelné. Pokud fotku nepřidáte, pozvánka použije ilustraci vybraného motivu."),
        ),
        related=("vouchers", "calendar", "greeting"),
    )}),
    Tool("schedule", (8, 9), {"cs": Edition(
        slug="rozvrh-hodin",
        title="Školní rozvrh hodin zdarma k vytištění",
        description="Sestavte barevný školní rozvrh s předměty, časy a kroužky. Stáhněte vyplněný nebo prázdný rozvrh A4 či A5 v PDF nebo PNG.",
        category="Škola",
        sample="/assets/free-tools/examples/rozvrh-hodin.webp",
        sample_alt="Ukázka školního rozvrhu A4 s barevnými předměty a poznámkami",
        instructions=(
            "Vyberte formát a vzhled, počet hodin a doplňte jméno, třídu a školní rok.",
            "Zapište předměty a časy. Stejnému předmětu můžete přiřadit barvu nebo ho zkopírovat do jiné hodiny. Volitelně přidejte kroužky a poznámky.",
            "Stáhněte PDF nebo PNG. Pokud chcete rozvrh vyplnit ručně, zapněte prázdnou variantu.",
        ),
        cta="Mějte školu, kroužky a vyzvedávání dětí na jednom místě.",
        feature="planner",
        templates=("notebook", "pastel", "ink"),
        faq=(
            ("Jak vytisknout rozvrh bez předmětů?", "Zapněte prázdný rozvrh k ručnímu vyplnění, vyberte počet hodin a stáhněte soubor. Při vypnutí se vyplněné údaje znovu zobrazí."),
            ("Jaký formát vybrat?", "A4 dává víc místa dlouhým názvům a poznámkám. A5 se hodí do sešitu nebo na menší nástěnku."),
        ),
        related=("calendar", "invitation"),
    )}),
)

# Only editions with complete interface, document and SEO copy are published.
CATALOG = {
    "cs": {
        "root": "/nastroje/",
        "nav": "Nástroje",
        "title": "Rodinné nástroje zdarma",
        "description": "Vytvořte si rodinné dokumenty k vytištění nebo nechte děti malovat. Zdarma, přímo v prohlížeči a bez účtu.",
        "privacy": "Vaše fotografie i osobní údaje zůstávají ve vašem zařízení. Nikam je neodesíláme.",
        "seasonal": "Právě se hodí",
        "related": "Další rodinné nástroje zdarma",
        "instructions": "Jak na to",
        "faq": "Časté otázky",
        "app": "Vyzkoušejte Rodinku pro každodenní plánování s rodinou.",
        "app_benefit": "Mějte rodinný život na jednom místě. V Rodince s ostatními členy rodiny sdílíte kalendář, úkoly i nákupní seznam.",
        "no_script": "Pro úpravy a stažení zapněte JavaScript v prohlížeči.",
        "share_catalog": "Znáte někoho, komu by se naše nástroje hodily?",
        "share_tool": "Líbí se vám tento nástroj? Podělte se o něj.",
        "share": "Sdílet odkaz",
        "copy": "Zkopírovat odkaz",
        "copied": "Odkaz byl zkopírován.",
        "copy_manually": "Odkaz můžete zkopírovat z tohoto pole.",
    },
}

for _locale, _copy in CATALOG_COPY.items():
    CATALOG[_locale] = dict(zip(CATALOG["cs"], _copy, strict=True))

for _tool in TOOLS:
    _base = _tool.editions["cs"]
    for _locale, _tools in TOOL_COPY.items():
        _slug, _title, _description, _category, _alt, _instructions, _cta, _faq = _tools[_tool.id]
        _tool.editions[_locale] = replace(
            _base, slug=_slug, title=_title, description=_description, category=_category,
            sample=(_base.sample.removesuffix(".webp") + f"-{_locale}.webp" if _base.localized_sample else _base.sample),
            sample_alt=_alt, instructions=_instructions, cta=_cta, faq=_faq,
        )

CATALOG_KEY = "free_tools"
PREFIX = "free_tool_"
ASSETS = "/assets/free-tools/"


def tool_paths():
    paths = {}
    for locale, cfg in CATALOG.items():
        published = [tool for tool in TOOLS if locale in tool.editions]
        if published:
            paths.setdefault(CATALOG_KEY, {})[locale] = cfg["root"]
        for tool in published:
            path = f'{cfg["root"]}{tool.editions[locale].slug}/'
            paths.setdefault(PREFIX + tool.id, {})[locale] = path
    return paths


def page_keys(locale, paths):
    return tuple(key for key, variants in paths.items() if locale in variants)


def editor_url(tool_id, locale):
    return f"{ASSETS}editors/{tool_id}/{locale}/"


def editor_paths():
    return {
        editor_url(tool.id, locale) + "index.html"
        for tool in TOOLS for locale in tool.editions
    }


def editor_document(tool_id, locale, title=None):
    painting_styles = f'\n    <link rel="stylesheet" href="{ASSETS}painting.css">' if tool_id == "painting" else ""
    return f'''<!doctype html>
<html lang="{escape(locale)}">
  <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="robots" content="noindex, nofollow">
    <meta name="referrer" content="no-referrer">
    <meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src blob: data:; connect-src 'none'; form-action 'none'; base-uri 'none'">
    <link rel="stylesheet" href="/styles.css">
    <link rel="stylesheet" href="{ASSETS}tools.css">{painting_styles}
    <title>{escape(title or tool_id)}</title>
  </head>
  <body class="free-tool-frame">
    <main id="editor"></main>
    <script type="module" src="{ASSETS}theme.mjs"></script>
    <script type="module" src="{ASSETS}editors/{tool_id}.mjs"></script>
  </body>
</html>
'''


def metadata(title, description):
    return {
        "title": f"{title} | Rodinka", "description": description,
        "og_title": title, "og_description": description, "og_alt": "Rodinka",
    }


def tool_edition(page_key, locale):
    return next(
        (tool.editions.get(locale) for tool in TOOLS if PREFIX + tool.id == page_key), None,
    )


def schema_nodes(page_key, locale, webpage, canonical):
    edition = tool_edition(page_key, locale)
    if page_key == CATALOG_KEY:
        list_id = webpage["url"] + "#tools"
        webpage["mainEntity"] = {"@id": list_id}
        return [{
            "@type": "ItemList", "@id": list_id, "name": CATALOG[locale]["title"],
            "itemListElement": [
                {"@type": "ListItem", "position": position, "name": item.title,
                 "url": canonical(CATALOG[locale]["root"] + item.slug + "/")}
                for position, item in enumerate(
                    (tool.editions[locale] for tool in TOOLS if locale in tool.editions), 1,
                )
            ],
        }]
    if not edition:
        return []
    tool_id = webpage["url"] + "#tool"
    webpage["mainEntity"] = {"@id": tool_id}
    webpage["about"] = {"@id": tool_id}
    return [{
        "@type": "WebApplication", "@id": tool_id, "url": webpage["url"],
        "name": edition.title, "description": edition.description, "inLanguage": locale,
        "applicationCategory": "LifestyleApplication", "operatingSystem": "Any",
        "isAccessibleForFree": True, "browserRequirements": "Requires JavaScript",
        "image": canonical(edition.sample),
    }]


def share_panel(cfg, *, catalog=False):
    prompt = cfg["share_catalog" if catalog else "share_tool"]
    return f'''<section class="free-tool-share surface" data-free-share hidden>
          <h2>{escape(prompt)}</h2>
          <div class="free-tool-share-actions">
            <button type="button" class="button button-secondary" data-share-native hidden>{escape(cfg["share"])}</button>
            <button type="button" class="button button-secondary" data-share-copy>{escape(cfg["copy"])}</button>
          </div>
          <p role="status" data-share-status data-copied="{escape(cfg["copied"])}" data-manual="{escape(cfg["copy_manually"])}"></p>
          <input type="url" aria-label="{escape(cfg["share"])}" data-share-url readonly hidden>
        </section>'''


def render_cards(locale, paths, *, exclude=None, preferred=()):
    cards = []
    heading = "h3" if exclude else "h2"
    candidates = sorted((tool for tool in TOOLS if tool.id in preferred), key=lambda tool: preferred.index(tool.id)) if preferred else TOOLS
    for tool in candidates:
        if tool.id == exclude or locale not in tool.editions:
            continue
        edition = tool.editions[locale]
        path = paths[PREFIX + tool.id][locale]
        months = ",".join(map(str, tool.months))
        cards.append(f'''<li class="free-tool-card" data-season="{months}">
          <a data-free-related="{escape(tool.id)}" href="{escape(path)}">
            <img src="{escape(edition.sample)}" width="640" height="480" loading="lazy" decoding="async" alt="{escape(edition.sample_alt)}">
            <span class="free-tool-category">{escape(edition.category)}</span>
            <{heading}>{escape(edition.title)}</{heading}>
          </a>
          <p>{escape(edition.description)}</p>
        </li>''')
    return "".join(cards)


def render_catalog(locale, paths, store_buttons):
    cfg = CATALOG[locale]
    return metadata(cfg["title"], cfg["description"]), f'''
      <section class="free-tools-layout" data-free-seasonal="{escape(cfg["seasonal"])}">
        <h1>{escape(cfg["title"])}</h1>
        <section class="direct-answer free-tools-intro" aria-label="{escape(cfg["title"])}"><p>{escape(cfg["description"])}</p></section>
        <p class="free-tool-privacy">{escape(cfg["privacy"])}</p>
        <ul class="free-tools-grid" role="list">{render_cards(locale, paths)}</ul>
        {share_panel(cfg, catalog=True)}
        <div class="free-tools-app"><h2>{escape(cfg["app"])}</h2>{store_buttons(locale, "content")}</div>
      </section>'''


def render_tool(tool, locale, paths, feature_link, store_buttons):
    edition, cfg = tool.editions[locale], CATALOG[locale]
    cards = render_cards(locale, paths, exclude=tool.id, preferred=edition.related)
    related = (f'<section><h2>{escape(cfg["related"])}</h2><ul class="free-tools-grid" role="list">{cards}</ul></section>'
               if cards else "")
    instructions = "".join(f"<li>{escape(step)}</li>" for step in edition.instructions)
    questions = "".join(
        f'<details class="free-tool-faq"><summary>{escape(question)}</summary><p>{escape(answer)}</p></details>'
        for question, answer in edition.faq
    )
    faq = f'<section><h2>{escape(cfg["faq"])}</h2>{questions}</section>' if questions else ""
    catalog_path = paths[CATALOG_KEY][locale]
    feature_path, feature_label = feature_link
    privacy = "" if tool.id == "painting" else f'\n        <p class="free-tool-privacy">{escape(cfg["privacy"])}</p>'
    page = f'''
      <article class="free-tools-layout" data-free-tool="{escape(tool.id)}" data-free-templates="{escape(" ".join(edition.templates))}">
        <a href="{escape(catalog_path)}">{escape(cfg["title"])}</a>
        <h1>{escape(edition.title)}</h1>
        <section class="direct-answer free-tools-intro" aria-label="{escape(edition.title)}"><p>{escape(edition.description)}</p></section>{privacy}
        <noscript><p>{escape(cfg["no_script"])}</p></noscript>
        <iframe class="free-tool-editor" title="{escape(edition.title)}" sandbox="allow-scripts allow-downloads"
          loading="lazy" referrerpolicy="no-referrer" src="{escape(editor_url(tool.id, locale))}"></iframe>
        <section class="free-tools-app" data-free-tool-app hidden>
          <h2>{escape(edition.cta)}</h2>
          <p>{escape(cfg["app_benefit"])}</p>
          {store_buttons(locale, "content")}
          <a href="{escape(feature_path)}">{escape(feature_label)}</a>
        </section>
        <section>
          <h2>{escape(cfg["instructions"])}</h2>
          <ol>{instructions}</ol>
          <img class="free-tool-sample" src="{escape(edition.sample)}" width="640" height="480"
            loading="lazy" decoding="async" alt="{escape(edition.sample_alt)}">
        </section>
{faq}
        {share_panel(cfg)}
{related}
      </article>'''
    return metadata(edition.title, edition.description), page
