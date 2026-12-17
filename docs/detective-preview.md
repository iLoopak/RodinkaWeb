# Dětská detektivka — český náhled

Cesta: `/nastroje/detska-detektivka/`. První případ „Peřina v šesti bačkorách“.
Náhled se nezobrazuje v katalogu ani sitemapě; má `noindex, nofollow`. To není
ochrana přístupem. Neobsahuje účet, platbu ani tlačítko nákupu.

## Pět listů, šest odlišných stop

1. **Start pro děti**: úvod k přečtení, tým a celé prázdné okno pro čtyři nalezené dílky.
2. **Stopy 1 a 2**: dojít po inkoustových šlápotách ke schovce a poznat stín na stěně v kuželu malované baterky.
3. **Stopy 3 a 4**: projít bludiště se šesti slepými konci a průchodem 9,2 mm a vybarvováním tlapek odhalit tvar.
4. **Stopy 5 a 6**: vystřihnout papírový klíč a vyzkoušet zámek, potom sesadit obě poloviny adresy bez nůžek. Plné linky se potkají, pásek se ohne pod kartu.
5. **Tajný rodičovský list**: šest skutečných schovek v pořadí, čtyři samostatné dílky,
   krátké rozuzlení a odtrhávací doručenka.

Dospělý rozstřihne tři páry karet napůl, pak vystřihne čtyři čtverce z poslední
strany. Děti dostanou první kartu, schovají se karty 2–6. Dílky A/B/C/D se přidají
k nálezům 1/3/5/6. Při ukrytí se zakryje obrázek, venku smí zůstat jen
pruhované ouško (17 × 13 mm). Děti ho před složením ohnou dozadu, nestříhá se. Poslední schovka obsahuje jen poslední dílek; děti se s ním
vrátí k listu s oknem. Nůžky má na starosti dospělý. U páté úlohy vystřihne klíč.

Šest míst má okamžitě hratelné předvolby. Když už zvolený předmět znovu
vyberete, vzájemně se prohodí. Hádanky používají stejný výběr předmětů jako
klíč dospělého. Význam nesmí záviset na barvě ani čtení; volitelný text
doplňuje stejnou trasu. Nastavení tisku: A4, jednostranně, měřítko 100 %,
bez vlastního záhlaví. Papírové dílky obkreslují rámeček 2 × 43,5 mm na
každou stranu v okně; barevný obraz má přesně čtyři čtvrtiny.

Před vydáním ověřte fyzický tisk, skládání a skutečnou hru s dítětem.
Emulovaný telefon v Chromium není skutečný iOS Safari.

## Ilustrace, soukromí a ověření

Originální ImageGen ilustrace noční chodby, baterky v tlapce, deseti běžných předmětů a
rozuzlení jsou oříznuté a optimalizované jako WebP. Shodný průhledný výřez
předmětu se používá pro plnou malbu i pro přesný stín. Bludiště, střihové
tvary, mřížka a sestavení zůstávají deterministické. V exportu se malby
zpracují po kartách při 254 DPI, text a střihové značky zůstávají vektory.
Černobílá varianta dynamicky odbarví a zesvětlí ilustrace. Úplný obraz
rozuzlení se stáhne až při výrobě vlastního PDF, ne v úvodu či ukázce.

Podstránka má Rodinka tokeny a písmo, bez marketingových integračních
skriptů. Editor je neprůhledný iframe s `allow-scripts allow-downloads`
a zákazem spojení i odesílání formuláře. Načítá pouze lokální statické
asset URL. Výšku hlásí jako samotné číslo. Jména, schovky a volitelné fotky nejdou do URL, storage, telemetrie ani
rodičovské stránky. Výstup je lokální Blob. Každé dítě může mít jednu JPEG,
PNG nebo WebP fotku (nejvýše 15 MiB a 48 Mpx). Bitmapa se ořízne a zmenší
pouze v paměti na 192 × 192 px; informace z původního souboru se do PDF
nepřenášejí. Do PDF se portréty vkládají jen na první herní list, pro
černobílý režim odbarvené. Při odebrání nebo obnově stránky nezůstanou.

```sh
python tools/serve_site.py
node tools/build_detective_art.mjs --check
node --test tools/test_detective.mjs
# Playwright v NODE_PATH, Chromium volitelně přes RODINKA_BROWSER
node tools/test_detective_browser.cjs
node tools/test_detective_portraits_browser.cjs
# Pouze po změně kresby první stopy:
node tools/build_detective_art.mjs --write-sample
```

`RODINKA_DETECTIVE_REVIEW` může při browser testu uložit zkušební PDF a snímky
s fiktivními daty mimo checkout.
