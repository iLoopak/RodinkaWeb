# Rodinná časová osa: český náhled

Cesta: `/nastroje/rodinna-casova-osa/`. Nástroj je v revizním náhledu
mimo katalog a sitemapu. `noindex` není přístupová ochrana; náhled může
mít další ochranu nasazení. Bez účtu, ceny, plateb a datového serveru.

- Klikněte do formuláře a přepište vzorový nadpis, členy a milníky.
  Platí rok `2015`, české datum `20. 6. 2015` i ISO `2015-06-20`.
  Aktuálně maximálně deset milníků a šest členů.
- Členu vyberte připravenou, vlastní nebo HEX barvu. V nabídce „Na ose
  od“ patří od začátku nebo k jednomu milníku. Jedna osoba má jedno
  nepřerušované vlákno vlastní barvy. Nové vlákno začíná přesně v uzlu
  příslušného vstupu; typ ikony ani běžný milník vlákno nepřidávají.
- Ve skutečném náhledu táhněte uzly do stran, nahoru a dolů. Datum se
  nemění a sousedé se nepřekříží. Tab a šipky posouvají, se Shiftem
  po větších krocích. Lze obnovit vybraný uzel nebo celé **aktuální**
  rozložení. Výška a šířka si drží polohy odděleně.
- Připravte a stáhněte vektorové PDF, jeden skutečný A4/A3 list.
  Portrétní osa běží mezi střídavými popisky shora dolů, krajinná zleva
  doprava. Při domácím tisku zvolte skutečnou velikost a správný formát.

Osa i PDF kreslí stejné prvky a vlastní vektorové symboly. Sacramento
a Manrope jsou zabalené lokálně pod licenci SIL OFL, oba v PDF vložené.
Obrázek na webu představuje stejný výchozí případ s fiktivními daty.

## Soukromí

Vstupy a ruční pozice jsou v paměti neprůhledného iframe. Formulář nemá
cíl odeslání ani měřicí skripty. Politika `connect-src 'none'` blokuje
spojení a neprůhledný původ zakazuje přístup ke storage.
Načtou se jen statické soubory webu; osobní vstup se do požadavků,
URL ani stránky nad iframe nepřenáší. Výstup ke stažení je místní Blob.
I po otevření dalšího formátu se data neukládají, po obnově znovu uvidíte
ukázkovou rodinu.

## Ověření

```sh
python3 tools/serve_site.py
node --test tools/test_timeline_model.mjs
# Playwright v NODE_PATH; případně nastavit RODINKA_BROWSER:
node tools/test_timeline_browser.cjs
```

Skutečnou domácí tiskárnu a Safari na iPhonu ještě ověřte před zveřejněním.
