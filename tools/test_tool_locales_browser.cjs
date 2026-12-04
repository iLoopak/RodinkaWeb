const assert = require('node:assert/strict');
const {execFileSync, spawn} = require('node:child_process');
const {once} = require('node:events');
const {readFile, writeFile} = require('node:fs/promises');
const path = require('node:path');
const readline = require('node:readline');
const {chromium} = require('playwright');

const root = path.join(__dirname, '..');
const python = process.env.PYTHON || 'python';
const writeExamples = process.argv.includes('--write-examples');
const routes = JSON.parse(execFileSync(python, ['-X', 'utf8', '-c', [
  'import json, free_family_tools as ft',
  'print(json.dumps({locale: {"catalog": cfg["root"], "tools": {tool.id: {"path": cfg["root"] + tool.editions[locale].slug + "/", "sample": tool.editions[locale].sample} for tool in ft.TOOLS if locale in tool.editions}} for locale, cfg in ft.CATALOG.items()}))',
].join('\n')], {cwd: root, encoding: 'utf8'}));
const exportsByTool = {
  letter: ['Dopis od Ježíška', 'Připravit PDF A4', 'dopis-od-jeziska.pdf', 1],
  postcard: ['Pozdrav od Ježíška', 'Připravit PDF k tisku', 'pohled-od-jeziska.pdf', 2],
  calendar: ['Titulní strana', 'Připravit fotokalendář v PDF', 'rodinny-fotokalendar.pdf', 12],
  vouchers: ['Rodinná poukázka', 'Připravit sadu v PDF A4', 'rodinne-poukazky.pdf', 1],
  greeting: ['Krásné Vánoce', 'Připravit PDF k tisku', 'vanocni-prani-pf.pdf', 1],
  invitation: ['Pozvánka na narozeniny', 'Připravit pozvánku v PDF', 'narozeninova-pozvanka.pdf', 1],
  schedule: ['Rozvrh hodin', 'Připravit rozvrh v PDF', 'rozvrh-hodin.pdf', 1],
};
const cover = {cs: 'Leden', sk: 'Január', en: 'January', de: 'Januar', pl: 'Styczeń'};

async function saveSample(frame, sample) {
  const blob = await frame.locator('.free-tool-preview').evaluate((preview) => {
    const sources = [...preview.querySelectorAll('canvas')];
    const card = document.createElement('canvas');
    card.width = 640;
    card.height = 480;
    const g = card.getContext('2d');
    g.fillStyle = '#ece0cf';
    g.fillRect(0, 0, 640, 480);
    g.shadowColor = '#4d302744';
    g.shadowBlur = 20;
    g.shadowOffsetY = 9;
    for (const [index, source] of sources.entries()) {
      const ratio = Math.min(544 / source.width, (sources.length === 1 ? 418 : 208) / source.height);
      const width = source.width * ratio;
      const height = source.height * ratio;
      g.drawImage(source, (640 - width) / 2, sources.length === 1 ? (480 - height) / 2 : 19 + 229 * index, width, height);
    }
    return card.toDataURL('image/webp', 0.94).split(',')[1];
  });
  await writeFile(path.join(root, sample.slice(1)), Buffer.from(blob, 'base64'));
}

async function checkShare(page, publicPath) {
  const canonical = `https://mojerodinka.cz${publicPath}`;
  const panel = page.locator('[data-free-share]');
  assert.equal(await panel.locator('[data-share-url]').inputValue(), canonical);
  await panel.locator('[data-share-native]').press('Enter');
  await page.waitForFunction(() => window.shared);
  assert.equal(await page.evaluate(() => window.shared.url), canonical);
  await panel.locator('[data-share-copy]').press('Enter');
  await page.waitForFunction(() => window.copied);
  assert.equal(await page.evaluate(() => window.copied), canonical);
  await page.evaluate(() => { window.rejectCopy = true; });
  await panel.locator('[data-share-copy]').press('Enter');
  assert.equal(await panel.locator('[data-share-url]').inputValue(), canonical);
  await panel.locator('[data-share-url]').waitFor();
}

async function checkTheme(page, url) {
  await page.setViewportSize({width: 1440, height: 900});
  await page.emulateMedia({colorScheme: 'dark'});
  await page.goto(new URL(routes.cs.tools.calendar.path, url).href);
  const editor = page.frameLocator('iframe[title]');
  const canvas = editor.locator('.free-tool-preview canvas');
  await canvas.waitFor();
  const checkColors = async (theme) => {
    await editor.locator(`html[data-theme="${theme}"]`).waitFor({state: 'attached'});
    const parentBackground = await page.locator('body').evaluate((body) => getComputedStyle(body).backgroundColor);
    assert.deepEqual(await editor.locator('body').evaluate((body) => [
      getComputedStyle(document.documentElement).colorScheme, getComputedStyle(body).backgroundColor,
    ]), [theme, parentBackground]);
  };
  await checkColors('dark');
  const output = await canvas.evaluate((element) => element.toDataURL());
  const toggle = page.locator('[data-theme-switch]');
  await toggle.press('Enter');
  await checkColors('light');
  assert.equal(await canvas.evaluate((element) => element.toDataURL()), output);
  await page.reload();
  await checkColors('light');
  await toggle.press('Enter');
  await checkColors('dark');
  await page.evaluate(() => localStorage.removeItem('rodinka_theme'));
  await page.emulateMedia({colorScheme: 'light'});
  await page.setViewportSize({width: 390, height: 844});
}

async function checkPainting(page, frame, lang, translated) {
  const control = (label) => frame.getByRole('button', {name: translated(label), exact: true});
  const canvas = frame.getByLabel(translated('Papír na malování'));
  const image = () => canvas.evaluate((element) => element.toDataURL());
  const blank = await image();
  await page.locator('iframe[title]').evaluate((iframe) => iframe.scrollIntoView({block: 'center', behavior: 'instant'}));
  await canvas.scrollIntoViewIfNeeded();

  if (lang === 'cs') {
    const bounds = await canvas.boundingBox();
    const x = Math.round(bounds.x + bounds.width * 0.3);
    const y = Math.round(bounds.y + bounds.height * 0.5);
    const touch = await page.context().newCDPSession(page);
    await touch.send('Input.dispatchTouchEvent', {type: 'touchStart', touchPoints: [{x, y}]});
    await touch.send('Input.dispatchTouchEvent', {type: 'touchMove', touchPoints: [{x: x + 80, y: y + 20}]});
    await touch.send('Input.dispatchTouchEvent', {type: 'touchEnd', touchPoints: []});
    await touch.detach();
  } else {
    await canvas.press('Space');
    await canvas.press('Shift+ArrowRight');
    await canvas.press('Escape');
  }
  assert.notEqual(await image(), blank, `${lang}: a stroke should appear on the paper`);
  await control('Zpět').press('Enter');
  assert.equal(await image(), blank);
  await control('Znovu').press('Enter');
  assert.notEqual(await image(), blank);
  await control('Čistý papír').press('Enter');
  assert.equal(await image(), blank);
  await control('Zpět').press('Enter');
  await control('Čistá voda').press('Enter');
  assert.equal(await frame.getByLabel(translated('Voda ve štětci')).isDisabled(), true);
  await control('Žlutá').press('Enter');
  assert.equal(await frame.getByLabel(translated('Voda ve štětci')).isEnabled(), true);
  if (lang === 'cs') {
    await page.emulateMedia({colorScheme: 'dark'});
    await frame.locator('html[data-theme="dark"]').waitFor({state: 'attached'});
    assert.notEqual(await image(), blank);
    await page.emulateMedia({colorScheme: 'light'});
  }
  await control('Uložit obrázek').press('Enter');
  const link = frame.getByRole('link', {name: translated('Stáhnout soubor'), exact: true});
  const [download] = await Promise.all([page.waitForEvent('download'), link.press('Enter')]);
  assert.equal(download.suggestedFilename(), translated('moje-malovani.png'));
  const png = await readFile(await download.path());
  assert.equal(png.subarray(1, 4).toString(), 'PNG');
  assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20)], [768, 576]);
  assert.notEqual(`data:image/png;base64,${png.toString('base64')}`, blank);
  const app = page.locator('[data-free-tool-app]');
  assert.equal(await app.isVisible(), true);
  assert.equal(await app.locator('[data-store-platform]').count(), 2);
  assert.equal(await frame.locator('body').evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
}

async function main() {
  const server = spawn(python, ['tools/serve_site.py', '--port', '0'], {cwd: root, stdio: ['ignore', 'pipe', 'ignore']});
  const lines = readline.createInterface({input: server.stdout});
  let browser;
  try {
    const [line] = await once(lines, 'line');
    const url = new URL(line.split(' ')[1]);
    browser = await chromium.launch({executablePath: process.env.RODINKA_BROWSER});
    const page = await browser.newPage({viewport: {width: 390, height: 844}, acceptDownloads: true, reducedMotion: 'reduce'});
    const errors = [];
    page.on('pageerror', (error) => errors.push(error.message));
    await page.route('**/*', (route) => new URL(route.request().url()).origin === url.origin ? route.continue() : route.abort());
    await page.addInitScript(() => {
      if (window === window.top) {
        Object.defineProperty(navigator, 'share', {value: async (data) => { window.shared = data; }});
        Object.defineProperty(navigator, 'canShare', {value: () => true});
        Object.defineProperty(navigator, 'clipboard', {value: {async writeText(text) {
          if (window.rejectCopy) throw new Error('test');
          window.copied = text;
        }}});
        return;
      }
      window.previewStrings = [];
      const fillText = CanvasRenderingContext2D.prototype.fillText;
      CanvasRenderingContext2D.prototype.fillText = function (text, ...params) {
        window.previewStrings.push(String(text));
        return fillText.call(this, text, ...params);
      };
    });

    await checkTheme(page, url);
    await page.locator('[data-consent-choice="denied"]').click();
    for (const [lang, {catalog, tools}] of Object.entries(routes)) {
      const copy = lang === 'cs' ? {} : (await import(`../assets/free-tools/editors/tool-copy-${lang}.mjs`)).default;
      const translated = (source) => copy[source] ?? source;
      assert.equal(Object.keys(tools).length, 8);
      await page.goto(new URL(catalog + '?preview=ignored#share', url).href);
      assert.equal(await page.locator('[data-free-seasonal] [data-free-related]').count(), 8);
      await checkShare(page, catalog);

      for (const [id, {path: pathname, sample}] of Object.entries(tools)) {
        await page.goto(new URL(pathname + '?preview=ignored#share', url).href);
        assert.equal(await page.locator('html').getAttribute('lang'), lang);
        const frame = page.frameLocator('iframe[title]');
        if (id === 'painting') {
          if (!writeExamples) {
            const image = page.locator('.free-tool-sample');
            await image.scrollIntoViewIfNeeded();
            await image.evaluate((img) => img.decode());
            assert.deepEqual(await image.evaluate((img) => [img.naturalWidth, img.naturalHeight]), [640, 480]);
            await checkShare(page, pathname);
            await checkPainting(page, frame, lang, translated);
          }
          continue;
        }
        const [heading, button, filename, count] = exportsByTool[id];
        const canvases = frame.locator('.free-tool-preview canvas');
        await canvases.last().waitFor();
        const editorFrame = page.frames().find((candidate) => candidate.url().endsWith(`/editors/${id}/${lang}/`));
        assert.equal(await frame.locator('html').getAttribute('lang'), lang);
        const expected = id === 'calendar' ? cover[lang] : translated(heading);
        if (id === 'greeting') {
          await frame.getByLabel(translated('Typ přání')).selectOption('christmas');
        }
        await editorFrame.waitForFunction((text) => window.previewStrings.includes(text), expected);
        if (writeExamples && lang !== 'cs') {
          if (id === 'calendar' && process.env.CALENDAR_SAMPLE_PHOTO) {
            const previous = await canvases.first().evaluate((canvas) => canvas.toDataURL());
            await frame.getByLabel(translated('Vybrat nebo nahradit fotku pro tuto stranu')).setInputFiles(process.env.CALENDAR_SAMPLE_PHOTO);
            await editorFrame.waitForFunction((old) => document.querySelector('.free-tool-preview canvas').toDataURL() !== old, previous);
          }
          if (id === 'invitation') {
            await frame.getByLabel(translated('Jméno oslavence')).fill('Emma');
            await frame.getByLabel(translated('Datum oslavy')).fill('2027-05-04');
            await frame.getByLabel(translated('Čas oslavy')).fill('15:30');
            await editorFrame.waitForFunction(() => window.previewStrings.includes('Emma'));
          }
          if (id === 'schedule') {
            const first = translated('{0}, {1}. hodina').replace('{0}', translated('Pondělí')).replace('{1}', '1');
            const subject = {en: 'Maths', sk: 'Matematika', de: 'Mathematik', pl: 'Matematyka'}[lang];
            await frame.getByLabel(first, {exact: true}).fill(subject);
            await frame.getByText(translated('Barvy předmětů'), {exact: true}).press('Enter');
            await frame.getByLabel(translated('Předmět k obarvení')).selectOption(subject.toLocaleLowerCase(lang));
            const previous = await canvases.first().evaluate((canvas) => canvas.toDataURL());
            await frame.getByLabel(translated('Barva předmětu')).selectOption('green');
            await editorFrame.waitForFunction((old) => document.querySelector('.free-tool-preview canvas').toDataURL() !== old, previous);
          }
          await saveSample(frame, sample);
        }
        if (!writeExamples) {
          const image = page.locator('.free-tool-sample');
          await image.scrollIntoViewIfNeeded();
          await image.evaluate((img) => img.decode());
          assert.deepEqual(await image.evaluate((img) => [img.naturalWidth, img.naturalHeight]), [640, 480]);
        }
        assert.equal(await frame.locator('body').evaluate(() => document.documentElement.scrollWidth <= innerWidth), true, `${lang}/${id} overflow`);
        await checkShare(page, pathname);
        await frame.getByRole('button', {name: translated(button), exact: true}).press('Enter');
        const link = frame.getByRole('link', {name: translated('Stáhnout soubor'), exact: true});
        await link.waitFor({timeout: 10000});
        const [download] = await Promise.all([page.waitForEvent('download', {timeout: 10000}), link.press('Enter')]);
        assert.equal(download.suggestedFilename(), translated(filename));
        const pdf = (await readFile(await download.path())).toString('latin1');
        assert.match(pdf, new RegExp(`/Count ${count}\\b`), `${lang}/${id}`);
      }
      console.log(`Tool locale ${lang}: previews, PDF and PNG exports, and sharing passed.`);
    }
    assert.deepEqual(errors, []);
  } finally {
    await browser?.close();
    lines.close();
    server.kill();
  }
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
