const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const {once} = require('node:events');
const {mkdir, readFile, writeFile} = require('node:fs/promises');
const path = require('node:path');
const readline = require('node:readline');
const {chromium} = require('playwright');

const root = path.join(__dirname, '..');
const examples = path.join(root, 'assets', 'free-tools', 'examples');
const writeExamples = process.argv.includes('--write-examples');
const personalData = ['Žofie Žitná', 'soukromý syntetický vzkaz'];

async function openTool(page, url, slug) {
  await page.goto(new URL(`/nastroje/${slug}/`, url).href);
  return page.frameLocator('iframe[title]');
}

async function prepareAndDownload(page, editor, action, filename) {
  await editor.getByRole('button', {name: action, exact: true}).click();
  const link = editor.getByRole('link', {name: 'Stáhnout soubor'});
  await link.waitFor({state: 'visible', timeout: 8000});
  const [download] = await Promise.all([page.waitForEvent('download'), link.click()]);
  assert.equal(download.suggestedFilename(), filename);
  return readFile(await download.path());
}

function assertPdf(bytes, sizes) {
  const content = bytes.toString('latin1');
  assert.match(content, new RegExp(`/Count ${sizes.length}\\b`));
  const boxes = [...content.matchAll(/\/MediaBox \[0 0 ([\d.]+) ([\d.]+)\]/g)];
  assert.deepEqual(boxes.map((box) => box.slice(1).map((dimension) => Math.round(dimension * 25.4 / 72))), sizes);
  assert.match(content, /\/ToUnicode/);
}

async function saveExample(editor, filename) {
  const data = await editor.locator('.free-tool-preview').evaluate((preview) => {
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
  await mkdir(examples, {recursive: true});
  await writeFile(path.join(examples, filename), Buffer.from(data, 'base64'));
}

async function assertLanguageMenu(page) {
  const summary = page.locator('.language-switcher summary');
  const languages = page.locator('.language-options a');
  await page.evaluate(() => document.querySelector('[data-cookie-consent]')?.setAttribute('hidden', ''));
  await summary.press('Enter');
  await languages.last().waitFor();
  assert.equal(await languages.count(), 5);
  await languages.last().focus();
  await page.keyboard.press('Escape');
  assert.equal(await languages.last().isVisible(), false);
  assert.equal(await summary.evaluate((node) => node === document.activeElement), true);
  await page.setViewportSize({width: 390, height: 844});
  const menu = page.locator('.menu-button');
  await menu.click();
  await summary.click();
  await languages.last().waitFor();
  await page.keyboard.press('Escape');
  assert.equal(await menu.getAttribute('aria-expanded'), 'true');
  await page.keyboard.press('Escape');
  assert.equal(await menu.getAttribute('aria-expanded'), 'false');
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
}

async function verifyLetter(page, url) {
  const editor = await openTool(page, url, 'dopis-od-jeziska');
  const preview = editor.getByRole('img', {name: 'Náhled dopisu od Ježíška'});
  await preview.waitFor();
  const name = editor.getByLabel('Jméno dítěte');
  const salutation = editor.getByLabel('Oslovení před jménem');
  const body = editor.getByLabel('Výsledný text dopisu');
  const design = editor.getByLabel('Vánoční motiv');
  assert.equal(await design.locator('option').count(), 6);
  await name.fill('Eliško');
  await salutation.fill('Milá');
  assert.match(await body.inputValue(), /^Milá Eliško,/);
  const previous = await preview.evaluate((canvas) => canvas.toDataURL());
  await design.selectOption('snow');
  const frame = page.frames().find((candidate) => candidate.url().includes('/editors/letter/'));
  await frame.waitForFunction((initial) => {
    const canvas = document.querySelector('.free-tool-preview canvas');
    return canvas && canvas.toDataURL() !== initial;
  }, previous);
  if (writeExamples) await saveExample(editor, 'dopis-od-jeziska.webp');

  await name.fill(personalData[0]);
  await body.fill(personalData[1]);
  await name.fill('Eliško');
  assert.equal(await body.inputValue(), personalData[1]);
  await editor.getByRole('button', {name: 'Sestavit text z údajů'}).click();
  assert.match(await body.inputValue(), /^Milá Eliško,/);
  await body.fill(`${personalData[0]}\n\n${personalData[1]}`);
  assert.equal(await page.locator('[data-free-tool-app]').isVisible(), false);
  const pdf = await prepareAndDownload(page, editor, 'Připravit PDF A4', 'dopis-od-jeziska.pdf');
  assertPdf(pdf, [[210, 297]]);
  const cta = page.locator('[data-free-tool-app]');
  assert.equal(await cta.isVisible(), true);
  assert.match(await cta.locator('[data-store-platform="ios"]').getAttribute('href'), /apps\.apple\.com/);
  assert.match(await cta.locator('[data-store-platform="android"]').getAttribute('href'), /play\.google\.com/);
  assert.equal(await cta.locator('.web-app-link').getAttribute('href'), 'https://app.mojerodinka.cz');
  await editor.getByRole('button', {name: 'Vrátit se k úpravám'}).click();
  assert.equal(await body.evaluate((node) => node === document.activeElement), true);
}

async function main() {
  const server = spawn(process.env.PYTHON || 'python', ['tools/serve_site.py', '--port', '0'], {
    cwd: root, stdio: ['ignore', 'pipe', 'ignore'],
  });
  const lines = readline.createInterface({input: server.stdout});
  let browser;
  try {
    const [line] = await once(lines, 'line');
    const url = new URL(line.split(' ')[1]);
    browser = await chromium.launch({executablePath: process.env.RODINKA_BROWSER});
    const page = await browser.newPage({viewport: {width: 1350, height: 900}, acceptDownloads: true});
    const requests = [];
    const errors = [];
    page.on('pageerror', (error) => errors.push(error.message));
    page.on('request', (request) => requests.push([request.url(), request.method(), request.postData()]));
    await page.route('**/*', (route) => new URL(route.request().url()).origin === url.origin ? route.continue() : route.abort());
    await page.addInitScript(() => {
      if (window !== window.top) return;
      localStorage.setItem('rodinka_analytics_consent', JSON.stringify({version: 1, analytics: 'granted'}));
      window.editorMessages = [];
      addEventListener('message', ({data}) => window.editorMessages.push(data));
    });
    await page.goto(url.href);
    await assertLanguageMenu(page);
    await verifyLetter(page, url);
    const messages = await page.evaluate(() => ({events: window.dataLayer, bridge: window.editorMessages}));
    for (const value of personalData) {
      assert.equal(JSON.stringify({requests, messages}).includes(value), false);
      assert.equal(JSON.stringify(requests).includes(encodeURIComponent(value)), false);
    }
    assert.ok(requests.every(([, method, body]) => method === 'GET' && body === null));
    assert.deepEqual(errors, []);
    console.log('Christmas letter editor, A4 PDF, store links, language dropdown and privacy passed.');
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
