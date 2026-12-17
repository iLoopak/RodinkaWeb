# Dětská detektivka — český náhled

Cesta: `/nastroje/detska-detektivka/`. První případ „Peřina v šesti bačkorách“.
Náhled se nezobrazuje v katalogu, sitemapě ani místních odkazech; má
`noindex, nofollow`. To není ochrana přístupem, náhled není určen k šíření před
přejímkou. Neobsahuje účet, platbu ani tlačítko nákupu.

## Materiály

- PDF má pět jednostranných A4 listů na výšku. První je pro dospělého, s úvodem,
  mapou umístění a vystřihovací doručenkou. První dětskou kartu dospělý předá,
  další tři schová na zvolená odlišná místa. Děti sbírají všechny čtyři listy.
- Obrázkové úlohy používají tvar a kontrast, ne barvu nebo čtení. Volitelná
  čtenářská varianta přidá krátké slovní hádanky na stejné trase. Nejméně jeden
  dospělý přečte úvod a nakonec pomůže vystřihnout čtyři dílky.
- Úsporná varianta přímo používá šedou paletu. Barevnou lze také tisknout
  černobíle. Nastavení: A4, jednostranně, měřítko 100 %, bez vlastního záhlaví.
- Před uveřejněním doporučujeme ověřit tisk na domácí tiskárně, složení se
  skutečným nečtenářem a stažení na skutečném iPhonu; emulace viewportu není
  Safari. Současný preview neměří délku hry ani dobu instalace fyzických stop.

## Architektura a ověření

Ručně udržovaná podstránka má stávající Rodinka tokeny a písmo, ale je
záměrně bez integračních skriptů marketingu. Editor je neprůhledný iframe
s `allow-scripts allow-downloads` a zákazem spojení i odesílání formuláře.
Výšku hlásí jako samotné číslo. Osobní text se nepřenáší do URL, storage,
telemetrie ani rodičovské stránky. Výstup je lokální Blob z existujícího
vektorového PDF modulu; objektová URL se ruší při editaci nebo opuštění stránky.

```sh
python tools/serve_site.py
node tools/build_detective_art.mjs --check
node --test tools/test_detective.mjs
# Playwright v NODE_PATH, Chromium volitelně přes RODINKA_BROWSER
node tools/test_detective_browser.cjs
```

`RODINKA_DETECTIVE_REVIEW` může při browser testu uložit zkušební PDF a snímky
s fiktivními daty mimo checkout. Ilustrace jsou vektorové a verzované:
`node tools/build_detective_art.mjs` obnoví náhled a spoiler-free ukázku.
