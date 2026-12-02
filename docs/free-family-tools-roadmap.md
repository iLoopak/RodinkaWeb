# Rodinné nástroje zdarma

## Audit marketingového webu

- `generate_site.py` skládá statické HTML, sitemapu a `llms.txt`. Výstup se verzuje a Vercel jej servíruje bez produkčního buildu. Aplikace běží na vlastní doméně a exporty její služby nepotřebují.
- `page_shell` sdílí hlavičku, patičku, metadata, přepínač jazyka a souhlas. CS má URL v kořeni, SK, EN, DE a PL vlastní prefix. Plné existující jazykové rodiny mají reciproční `hreflang`.
- `styles.css` obsahuje sémantické tokeny Rodinky, Manrope je lokální variabilní WOFF2 a stránky sdílejí světlý a tmavý motiv. Katalog přebírá typografii, tokeny, navigaci i lokální tlačítka obchodů. Ukázky tiskovin mají vlastní vizuální styl.
- `script.js` řídí Consent Mode a měří kliky na obchody a webovou aplikaci. GTM je jediná integrace analytiky v šabloně. V repozitáři není SDK pro session replay ani automatický error reporting. Publikovaná konfigurace GTM se spravuje mimo repozitář.
- Kontroly v `tools/` hlídají metadata, odkazy, sitemapu, právní stránky a souhlas. CI navíc kontroluje reprodukovatelnost generovaných souborů.

## Registry, publikace a SEO

`free_family_tools.py` definuje stabilní ID nástrojů, sezónní měsíce a vydané jazykové edice. Edice spojuje slug, popis, kategorii, skutečnou ukázku, návod, přípustná ID šablon a související obsah aplikace. Katalog, navigace a patička se aktivují pro daný jazyk při vydání první edice. W1 dodává tento tok a ověřuje jej na syntetické edici v testech. W2 přidává český dopis a pohled od Ježíška.

| ID | Česká evergreen URL | Vlna |
| --- | --- | --- |
| `letter` | `/nastroje/dopis-od-jeziska/` | W2 |
| `postcard` | `/nastroje/pohled-od-jeziska/` | W2 |
| `vouchers` | `/nastroje/rodinne-poukazky/` | W3 |
| `greeting` | `/nastroje/vanocni-prani/` | W3 |
| `calendar` | `/nastroje/fotokalendar/` | W4 |
| `invitation` | `/nastroje/narozeninove-pozvanky/` | W5 |
| `schedule` | `/nastroje/rozvrh-hodin/` | W5 |

HTML stránky mají vlastní titulek, popis, H1, canonical, OG/Twitter metadata a existující identitu `WebSite` a `WebPage` v JSON-LD. Katalog má obrázkové karty, kategorie a skutečné odkazy v HTML. Sezónní označení počítá prohlížeč podle aktuálního měsíce. Hreflang a sitemap pokrývají jen vydané edice. `x-default` vede na českou edici, pokud existuje. Přepínač jazyka vede na lokální homepage tam, kde daný nástroj ještě chybí.

Jakmile je soubor připravený, editor nabídne stažení a návrat k úpravám. Hned pod editorem se zobrazí kontextové pozvání do Rodinky a krátká informace o společném rodinném plánování. Oficiální tlačítka App Store a Google Play vedou přímo do obchodů. Textový odkaz na webovou verzi zůstává vedlejší volbou.

Při vydání přiložte optimalizovanou ukázku skutečného exportu s lokalizovaným alt textem. U jednotlivých nástrojů přidejte FAQ, pokud odpovídá na otázky kolem tisku, použití nebo soukromí, a doplňte strukturovaná data pouze k viditelnému obsahu. Po prvním vydání ověřte indexaci reprezentativních URL v Search Console. Sezónní texty mohou používat aktuální rok, URL zůstávají evergreen.

## Editor a šablony

Každý nástroj má vlastní vstupní ES modul v `assets/free-tools/editors/`. Veřejná stránka načte iframe líně. Modul konkrétního nástroje sestaví formulář a předá náhledu či exportu stránky ve tvaru `{width, height, label, draw(graphics, context)}`. Rozměry jsou v milimetrech. Grafické rozhraní podporuje text, čáry, výplně a fotografie. PDF export zpracovává stránky po jedné, hlásí postup a přijímá `AbortSignal`. PNG export používá stejnou definici stránky přes Canvas. Náhled má samostatné rozlišení.

Vánoční editory přijímají jeden volitelný místní obrázek. Obrázek může vyplnit plochu nebo se do ní vejít celý. Náhled znovu používá poslední zmenšenou verzi. Export vytvoří tiskovou verzi obrázku a po vykreslení ji uvolní. U pohlednice se obrázek používá pouze na přední straně.

W3 používá stejný editor pro rodinné poukázky a přání. Jedna sada může mít až 12 poukázek, na list A4 se skládají po třech. Přání přijímá až tři fotky. Volitelný skládací export umístí titulní stranu na pravou polovinu A4 na šířku, takže po přeložení zbývá čistý vnitřek pro vzkaz. Výchozí rok PF odpovídá aktuálnímu roku v první polovině roku a následujícímu roku od července. Výpočet používá české časové pásmo a uživatel může rok přepsat.

W4 přidává fotokalendář pro roky 1900–2199 se šesti motivy a PDF A4 s 12 nebo 13 stranami. Lokální model drží originály jako objekty File. Náhled zobrazuje jednu stranu a uchovává nejvýše jednu zmenšenou zdrojovou fotku. Náhled a export sdílejí frontu dekódování, plná fotka se uvolní po vytvoření výřezu. PDF zachovává vektorovou mřížku a text, fotografie používají tiskové výřezy do 300 DPI. Export ukazuje postup po stranách a lze jej zrušit mezi kroky.

W5 přidává narozeninové pozvánky v A6 a A5 a školní rozvrh na šířku v A4 a A5. Pozvánka používá devět původních vektorových ilustrací a volitelnou vlastní fotografii. Rozvrh má jeden až deset řádků, volbu zobrazeného dne v editoru a celý týden v exportu. Barva patří názvu předmětu, takže se po zkopírování použije i v další hodině. Zapnutí prázdné varianty zachová rozložení a počet hodin a při návratu obnoví vyplněné údaje. Oba nástroje mají PDF a PNG a prolinkování podle účelu.

Svátky jsou dostupné pro Česko v letech 2026 a 2027 a pro Slovensko, Polsko, Německo a Anglii s Walesem v roce 2027. Německá sada obsahuje celostátní svátky, slovenská dny pracovního pokoje. U Anglie a Walesu se použijí i náhradní dny. Termíny jsou verzované v `calendar-holidays.mjs` a země se vybírá samostatně v každé jazykové verzi. Vlastní události lze opakovat každý rok. Významný den 29. února se zobrazí v přestupných letech. [ČNB](https://www.cnb.cz/cs/verejnost/servis-pro-media/harmonogramy-a-dalsi-informace/svatky-v-ceske-republice/index.html) · [Slov-Lex](https://static.slov-lex.sk/static/SK/ZZ/1993/241/20261029.print.html) · [Deutsche Bundesbank](https://www.bundesbank.de/de/aufgaben/unbarer-zahlungsverkehr/target/feiertagskalender-2027-749314) · [Polský zákon o dnech pracovního klidu](https://isap.sejm.gov.pl/isap.nsf/download.xsp/WDU20250000296/O/D20250296.pdf) · [GOV.UK](https://www.gov.uk/bank-holidays)

W6 publikuje sedm nástrojů v češtině, slovenštině, angličtině, němčině a polštině. Text veřejných stránek je v `free_family_tools_copy.py`. Sandbox při otevření načte pouze slovník svého jazyka. Výstupy vánočních nástrojů používají podle vydání Ježíška, Ježiška, Santa Clause, Weihnachtsmanna nebo Świętego Mikołaja. Formát data, začátek týdne a časové pásmo vycházejí z jazykového vydání. Každé vydání má statickou ukázku vytvořenou přímo editorem.

Rozcestník a detail nástroje mají tlačítka pro systémové sdílení a kopírování. Obě akce používají veřejný lokalizovaný canonical z hlavičky stránky. Pokud prohlížeč schránku nepovolí, zobrazí se pole s vybraným odkazem.

Šablona verze 1 má stabilní `id`, `version: 1` a lokalizované `name`. Další pole ukládá nástroj jako datové definice podle své potřeby. Připravovaný dopis použije paletu, typografii, tiskové okraje, oblasti textu, výchozí text a klíč originálního dekoru. Fotokalendář přidá oblasti fotografie, mřížky a poznámek. Formulář přizpůsobte úloze a použijte společný výběr šablon, fotografií, náhled a stažení. Stav následujících stránek náhledu lze ve W4 virtualizovat. Pro text, barvu, font a polohu použijte nativní přístupné ovládací prvky s překlady v edici.

## Volba exportní knihovny

jsPDF 4.2.1 je připnutý lokální browser bundle s licencí MIT. Poskytuje stránky s fyzickými rozměry, vektorový text a čáry, JPEG obrázky a vlastní TTF. Použitá UMD distribuce má 420 165 B před kompresí a načte se při prvním PDF exportu. Volitelné HTML a SVG konvertory se nepoužívají. PNG export obstará nativní Canvas. Statický řez Manrope 500 vznikl z verzovaného WOFF2 přes fontTools `instantiateVariableFont(font, {"wght": 500})`, uložením ve formátu TTF a zakódováním v modulu. Platí stávající [OFL licence Manrope](../assets/fonts/OFL-Manrope.txt). Pokrytí zahrnuje cílové jazyky. U chybějících znaků PDF adaptér vrací `unsupported_text`, aby editor mohl nabídnout srozumitelnou opravu nebo PNG.

Ověření probíhá přes browser build a syntetický vícestránkový výstup s fotografií, vlastním fontem a měřením A4/A6. Pro každý hotový nástroj přidejte ruční vizuální kontrolu skutečného výstupu, vzorový tisk v měřítku 100 % a mobilní test stažení. Pokud typografické potřeby motivu vyžádají další font, uložte jej lokálně s licencí a testem středoevropských znaků. Dokumentace a licence [jsPDF 4.2.1](https://github.com/parallax/jsPDF/tree/v4.2.1).

## Soukromí a analytika

- Editor běží v iframe s neprůhledným originem a sandbox oprávněními `allow-scripts allow-downloads`. Uvnitř běží jen lokální kód. CSP zakazuje síťová API a odesílání formulářů a dovoluje fotky z `blob:` a `data:`. Vercel povoluje načítání veřejných exportních assetů z izolovaného editoru pomocí CORS. Odkaz na stažení vzniká uvnitř editoru.
- Osobní text, `File`, náhledy a výstupní `Blob` zůstávají v paměti editoru. Stavy a názvy uživatelských souborů se nepřidávají do URL, storage, formulářových akcí ani do zpráv rodiči. Zrušení, výměna souboru a navigace uvolňují dočasné prostředky.
- Editor posílá výšku a povolené technické události přes `postMessage`. Nadřazená stránka kontroluje zdroj i origin zprávy a znovu vybírá povolené hodnoty. Parametry pocházejí z konečných seznamů a z ID konkrétních zveřejněných šablon. Stav souhlasu se ověřuje při každé analytické události.
- GTM konfigurujte přes Custom Event triggery pro `free_tool_*`, s dodatečnou kontrolou `analytics_storage` a explicitními proměnnými. Kromě ID nástroje, šablony, jazyka, formátu, rozměru, orientace a technického kódu jsou pro klik povoleny platforma nebo ID souvisejícího nástroje. Obecné `store_cta_click` a `web_app_cta_click` stále obsluhují stávající reporty. Eventy se při odmítnutí neukládají ani zpětně neposílají.
- Před W2 zkontrolujte publikovaný kontejner v GTM Preview a GA4 DebugView včetně vlastního HTML, automatického zachytávání formulářů, kliků a integrací třetích stran. Změny publikované konfigurace GTM řešte samostatně. Kód editoru žádnou analytickou, chybovou ani replay integraci nenačítá.

## Samostatně nasaditelné vlny

| Vlna | Implementace | Podmínka dokončení |
| --- | --- | --- |
| W1 Foundation | Registry, statický katalog a stránka nástroje, lazy editor, izolace, consent bridge, exportní adaptéry, společné ovladače a testovací fixture. | Testovací edice projde generováním. Existující produkční stránky zůstávají beze změny. Chromium ověří skutečný PDF/PNG export, stažení a soukromí se syntetickými daty. |
| W2 Christmas Magic | Nejprve dopis s laskavými lokálními textovými variantami a šesti motivy. Pohled s přední ilustrací a volitelným textem, editovatelným rubem, A6/A5, jednotlivými PNG a A4 PDF s volitelnými ořezy. | Obě české edice mají vlastní obsah, skutečné ukázky, kontextový odkaz na vzpomínky a ověřené exporty. U pohledu je ověřen domácí oboustranný tisk podle návodu. Hotový dopis lze vydat samostatně, pokud pohled potřebuje více času. |
| W3 Gifts & Greetings | Sada rodinných poukázek s více položkami na A4 a samostatnými PNG. Vánoční, novoroční a kombinované přání, až tři formáty, fotografie či koláž a volitelná skládací verze. | Více poukázek i další strana mají správné okraje a ořezy. Přání fungují s fotkou i bez ní a editovatelný rok funguje po přelomu roku. |
| W4 Photo Calendar | Čistý kalendářní engine s UTC daty, ISO týdny a explicitní zemí pro svátky. Lokální přiřazení a přesun až 13 fotografií, náhledy po částech, šest šablon. Významné dny drží editor v paměti. | PDF má 12 nebo 13 A4 stran v obou orientacích. Testy pokryjí kalendářní okraje, svátky, EXIF, soukromí, časy a paměť při opakovaném exportu a zrušení. Svátky jsou dostupné pouze pro doložené kombinace let a zemí. Jmeniny vyžadují licenčně použitelný dataset. |
| W5 Evergreen Tools | Pozvánky s devíti originálními motivy, volitelnou fotkou a kontaktem. Rozvrh s editovatelnými předměty, časy, barvami a prázdnou variantou pro ruční vyplnění. | Čitelné A4/A5 výstupy rozvrhu, funkční PDF/PNG pozvánky, klávesnicí ovladatelná tabulka a prolinkování podle účelu. |
| W6 Internationalization & Polish | Úplné edice CS, SK, EN, DE a PL, kulturní adaptace vánočních postav, lokalizované datumy a zvyky. SEO, výkon, přístupnost, síťové soukromí a kontrola výstupů. | Každá nová edice má hotový UI text, motivy, export, metadata a reciproční odkazy. Produkční zařízení a reálné série výstupů projdou auditem. |

## Ověřování a rizika

Před každým PR spusťte `python generate_site.py`, SEO, analytics a legal validátory, `python -m unittest discover -s tools -p "test_*.py"` a browser test `node tools/test_free_tools_browser.cjs` s Playwright 1.58.2 dostupným v `NODE_PATH`. CI instaluje Playwright mimo produkční web. Lokálně lze nastavit `RODINKA_BROWSER` na cestu k nainstalovanému Chromium nebo Edge.

`node tools/test_family_tools_pages.cjs` ověřuje produkční stránky vydaných nástrojů včetně stažení a fyzických rozměrů souborů. S přepínačem `--write-examples` vytvoří katalogové ukázky ze skutečného vykreslení pomocí syntetických údajů.

`node --test tools/test_calendar_engine.mjs` ověřuje přestupné roky, lokalizaci, ISO týdny, svátky, vlastní data a rozměry všech motivů. Prohlížečový test přidává EXIF, přesun fotek, kontrolu uvolnění zdrojových Object URL a opakovaný export s 13 syntetickými snímky v rozlišení 4032 × 3024. Pro nové vykreslení katalogové ukázky nastavte `CALENDAR_SAMPLE_PHOTO` na lokální ilustrační fotku a použijte `--write-examples`.

`node --test tools/test_school_tools.mjs` ověřuje motivy pozvánek, české formáty data, změnu školního roku, okraje rozvrhu a tisk prázdné šablony. Proměnná `RODINKA_REVIEW_DIR` uloží do zadané lokální složky souhrnný náhled ilustrací pro vizuální kontrolu.

`node --test tools/test_tool_locales.mjs` hlídá překlady a jejich parametry. Prohlížečový test `node tools/test_tool_locales_browser.cjs` ověřuje všech 35 editorů, stažení PDF, rozměry ukázek a sdílení i kopírování v úzkém zobrazení. Přepínač `--write-examples` přegeneruje nečeské ukázky. Pro fotokalendář použijte `CALENDAR_SAMPLE_PHOTO`.

### Kontrola SEO a GEO před vydáním

Validátor ověřuje canonical, reciproční jazykové odkazy, sitemapu a jedinečné titulky a popisy pro všech 40 veřejných stránek sekce. Rozcestníky mají `ItemList` s odkazy viditelnými v HTML a detaily vlastní entitu bezplatné webové aplikace. Na stránce jsou přímo v HTML stručný popis výsledku, praktický návod, FAQ a informace o zpracování dat. Open Graph obrázek detailu odpovídá konkrétnímu jazyku i nástroji. Skutečné zařazení do indexu a zobrazování v AI odpovědích lze posoudit až po nasazení. [Google Search Central k AI ve vyhledávání](https://developers.google.com/search/docs/appearance/ai-features) · [Google Search Central k jazykovým verzím](https://developers.google.com/search/docs/specialty/international/localized-versions)

Ilustrační fotka v [katalogové ukázce fotokalendáře](../assets/free-tools/examples/fotokalendar.webp) vznikla vestavěným ImageGenem mimo editor. Zadání snímku je níže.

> Create one realistic landscape family snapshot for a Czech family photo calendar example, 3:2 landscape. A candid, from-behind view of two adults and two children in warm winter coats, strolling away together along a lightly snowy track through a spruce forest in the Czech countryside. Copper, olive and oatmeal coats, soft low afternoon sun through the trees, natural documentary photography and believable proportions. Place the family near the center with generous landscape around them to allow a wide calendar crop. No type, design, frame, brand marks, or watermarks. Subjects are entirely fictional.

Pro nové editory rozšiřte fixture o běžné vstupy, dlouhé texty, prázdné hodnoty, chybu dekódování, poměr stran fotografie, EXIF a odmítnutí či odvolání consentu. Zaznamenávejte všechny požadavky při práci s nástrojem včetně chyby exportu. U dlouhých dokumentů ověřte počet stran a jejich fyzické rozměry, čitelnost po tisku a uvolnění zdrojů po opakovaném exportu.

| Riziko | Ošetření |
| --- | --- |
| Mobilní stropy paměti a velké telefonní fotografie | Originály uchovávat jako File, dekódovat postupně, snížit náhledové rozlišení a průběžně uvolnit dekódovaný obrázek i crop canvas. Měřit špičku na iOS Safari a Android Chrome s 13 velkými soubory. |
| Odlišný výklad rozměrů a duplexu tiskárnou | PDF v mm, bezpečné tiskové okraje, návod pro měřítko 100 %, vizuální kontrola a ruční zkouška podle orientace. |
| Dlouhý text a nepokryté písmo | Rozdělovat text podle skutečně měřené šířky, v nástroji řešit dostupnou výšku, otestovat diakritiku a oznámit nepokryté znaky před stažením. |
| Předčasné zveřejnění nástroje nebo překladů | Edici registrovat se skutečnou ukázkou a funkčním editorem, kontrolovat sitemapu a interní odkazy při každém vydání. |
| Změna GTM nebo externího zpracování | Zachovat izolaci iframe, dvojitou validaci zpráv a síťový test v CI i na Vercel preview před veřejným vydáním. |
