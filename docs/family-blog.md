# Rodinka: praktický rodinný blog

Statický blog je vygenerovaný stejně jako zbytek webu. Český rozcestník je na `/blog/`, ostatní na `/{sk,en,de,pl}/blog/`. Adresy článků mají v každém jazyce vlastní slug; přepínač otevírá tentýž článek, nikoli jazykovou homepage.

## Redakční řada 2026

Každý článek odpovídá na jednu praktickou otázku. Jde o výběr podle potřeb rodičů, nikoli o odhad objemu hledání. Texty nepřebírají cizí články. Věty v uvozovkách jsou vzory rodinné domluvy, ne svědectví zákazníků.

| Redakční datum | Klíč | Co si čtenář odnese |
|---|---|---|
| 25. 8. | school | Co připravit před prvním školním dnem a které nákupy odložit |
| 3. 9. | morning | Jak spočítat ranní odchod odzadu a přestat hledat oblečení |
| 14. 9. | pickup | Vzor zprávy pro potvrzené vyzvednutí dítěte ze školky |
| 25. 9. | clubs | Jak zjistit skrytou kolizi kroužků a rozdělit jen jednu jízdu |
| 6. 10. | meals | Ukázka pěti večeří v týdnu se dvěma pozdními návraty |
| 17. 10. | shopping | Jak se při společném nákupu vyhnout duplicitám |
| 28. 10. | outing | Jak naplánovat bod obratu na výletě při nejistém počasí |
| 8. 11. | load | Převzetí odpovědnosti za malou oblast bez dalšího připomínání |
| 18. 11. | sleepover | Seznam na jednu noc u prarodičů a krátká večerní domluva |
| 28. 11. | gifts | Jak odlišit tip, rezervaci a koupený dárek |
| 9. 12. | visits | Jak rozdělit vánoční návštěvy mezi dvě rodiny, včetně času na cestu |
| 19. 12. | holiday | Jak překrýt směny rodičů s hlídáním a najít chybějící hodinu |

Redakční data určují pořadí archivu. Nejde o tvrzení, že v těch dnech byly stránky na webu. V článku se zobrazuje jen redakční datum v archivu. Den přípravy zůstává samostatně ve strukturovaných datech, nikoli jako popisek pro čtenáře. Do `datePublished` patří až ověřené datum prvního veřejného vydání; před nasazením jej záměrně negenerujeme. Datum přípravy v `dateCreated` není datum indexace ani publikace. Po vydání nastavte u příslušného tématu jeho skutečné `first_published`. Pro později připravené články nastavte vlastní `created`; starší data neměňte.

## Údržba

- Lidsky čitelné zdroje: `data/blog/<jazyk>/<klíč>.md`. Metadata obsahují lokální slug, H1, kratší SEO title a vlastní popisek. První odstavec je přímá odpověď. Tělo podporuje nadpisy `##`, odstavce, odrážky a blokové citace; prostý text se escapuje, raw HTML není podporováno.
- `family_blog.py` spojuje pět edic přes stabilní klíč, datum, rubriku a dvě související témata. Při změně publikovaného slugu zachovejte starou adresu trvalým přesměrováním.
- Tři z dvanácti textů mají na konci nenápadný věcný odkaz na odpovídající funkci. Zbylých devět návodů funguje bez produktového doporučení. Základní navigace a zápatí webu zůstávají stejné.
- Rozcestníky a texty jsou plně dostupné bez JavaScriptu. Filtr rubrik jen zužuje existující HTML seznam a nezakládá sady duplicitních indexovatelných URL.
- Discovery: odkaz z každé lokální homepage, indexovatelný rozcestník, související články, mapa webu a lokální odkazy v llms.txt. llms.txt není záruka citace. V HTML je jeden H1, vlastní title/description, canonical, reciproční hreflang, x-default a strukturovaná data Blog nebo BlogPosting s vydavatelem Rodinka, jazykem a drobečkovou navigací.
- Po skutečném vydání ověřte dostupnost HTTP 200 na veřejných cestách, správný canonical a načtení sitemap v Search Console. Sledujte imprese, kliknutí, dotazy a cílové stránky pro cestu obsahující `/blog/` podle jazyka. Před nasazením nelze potvrdit indexaci, návštěvnost ani citace.

Původ, licence a webové velikosti tří volitelných redakčních fotografií: [fotografie blogu](blog-photography.md).

## Reprodukce

Spouštějte s Pythonem 3.13 stejně jako CI. Vygenerované HTML patří do stejného commitu jako zdroj příslušné změny.

```sh
python3.13 generate_site.py
python3.13 tools/validate_seo.py
python3.13 tools/validate_analytics.py
python3.13 tools/validate_legal.py
python3.13 -m unittest discover -s tools -p 'test_*.py'
# V prostředí s Playwrightem a Chromem:
RODINKA_BROWSER=/cesta/k/chrome node tools/test_blog_browser.cjs
```

Odchozí produktové odkazy nevyžadují přihlášení. Oficiální doporučení pro kontrolu technického provedení: [Google Search Central: Article](https://developers.google.com/search/docs/appearance/structured-data/article) a [jazykové varianty](https://developers.google.com/search/docs/specialty/international/localized-versions).
