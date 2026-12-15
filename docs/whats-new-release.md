# Co je nového — marketingový release checklist

Stav: připravený draft, neveřejné. RodinkaWeb servíruje vygenerované statické HTML přímo z hlavní větve; bez runtime přepínače nebo automatického zveřejnění. Tato změna nepublikuje nic v aplikaci.

## Po dostupnosti aktualizací

1. Ověřit veřejnou dostupnost správných sestavení v obou storech (schválení samo nestačí), funkční ruční návrh z fotky ve Free a skutečné chování Pro. Zkontrolovat zveřejněné zásady a store deklarace.
2. Nastavit `RELEASE_NEWS_PUBLISHED = True` v `release_news_copy.py`, vygenerovat a commitnout všechny výstupy. Tím se zveřejní pět variant stránky „Co je nového“, odkaz na homepage a v ceníku i v kalendáři, srovnání Free/Pro a položky v sitemapě. Zapnutí zatím nepromuje odchozí odběr.
3. Pouze po odděleném ověření soukromí, review a reálné dostupnosti odchozího odběru pro Pro nastavit i `OUTBOUND_CALENDAR_PUBLISHED = True`. Model je oddělený read-only odběr osobního odkazu; není to obousměrná synchronizace. Poznámky k review iOS 1.0.6 (10) odchozí odběr výslovně vylučují. Samotné schválení tohoto kandidáta tedy druhou bránu nesplní.
4. V čistém checkoutu spustit:
   ```sh
   python3 generate_site.py
   python3 tools/validate_seo.py
   python3 tools/validate_analytics.py
   python3 tools/validate_legal.py
   python3 -m unittest discover -s tools -p 'test_*.py'
   git diff --check
   ```
   Ověřit náhled na desktopu i telefonu a všech pět vzájemných jazykových odkazů. Po zeleném CI a produkčním nasazení zkontrolovat veřejné odkazy, Free/Pro, ceník a kanonickou stránku zásad.
5. Zveřejnění v aplikaci je samostatný krok podle aplikačního runbooku `docs/WHATS_NEW_PUBLISHING.md`. Použít skutečné datum a čas nasazení; neplést s časem schválení store review.

Česká cesta je `/co-je-noveho/`; ostatní varianty jsou v `release_news_copy.PATHS`. Pro stažení odchozího odběru z marketingu vypnout pouze jeho bránu, přegenerovat a znovu nasadit. Vypnutí celé aktualizace odstraní také nové statické stránky a jejich odkazy.

## Historické záznamy

`data/whats-new-archive.json` je kurátorovaný výběr skutečně publikovaných zpráv z aplikačního katalogu, nikoli roadmapa ani seznam všech aktualizací. Udržujte ho od nejnovějších a přidávejte jen ověřené publikované položky, pět překladů a datum původního oznámení v zóně Europe/Prague. Tato data nejsou datem schválení ani vydání v každém storu. Zdroj a konkrétní commit jsou uvedeny v JSON. Nevkládejte uživatelská data, drafty ani stažené zprávy.
