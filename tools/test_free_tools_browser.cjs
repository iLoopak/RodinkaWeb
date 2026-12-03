const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const {once} = require('node:events');
const fs = require('node:fs/promises');
const http = require('node:http');
const path = require('node:path');
const {inflateSync} = require('node:zlib');
const {chromium} = require('playwright');

const root = path.join(__dirname, '..');
const assets = '/assets/free-tools/';
const editorPath = assets + 'editors/letter/cs/';
const fixtureScript = assets + 'editors/letter.mjs';
const fixture = execFileSync(process.env.PYTHON || 'python', [
  '-X', 'utf8', '-c', 'from free_family_tools import editor_document; print(editor_document("letter", "cs"))',
], {cwd: root, encoding: 'utf8'});
const html = `<!doctype html><html lang="cs"><body>
  <article data-free-tool="letter" data-free-templates="stars">
    <iframe title="Dopis" sandbox="allow-scripts allow-downloads" src="${editorPath}"></iframe>
    <section data-free-tool-app hidden>Rodinka</section>
  </article>
  <script type="module" src="${assets}page.mjs"></script>
</body></html>`;
const staticPaths = [
  '/styles.css', '/assets/fonts/manrope-latin-ext-500-800.woff2',
  ...['tools.css', 'page.mjs', 'theme.mjs', 'telemetry.mjs', 'document.mjs', 'photos.mjs', 'controls.mjs',
    'vendor/jspdf-4.2.1.js', 'vendor/manrope-500.mjs'].map((file) => assets + file),
];
const allowed = new Set(['/', '/favicon.ico', editorPath, fixtureScript, ...staticPaths]);
const mime = {'.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript', '.woff2': 'font/woff2'};
const server = http.createServer(async (req, res) => {
  res.setHeader('Access-Control-Allow-Origin', '*');
  if (req.url === '/' || req.url === editorPath) {
    res.setHeader('Content-Type', 'text/html; charset=utf-8');
    res.end(req.url === '/' ? html : fixture);
    return;
  }
  if (staticPaths.includes(req.url) || req.url === fixtureScript) {
    const file = req.url === fixtureScript ? 'tools/fixtures/free_tools_editor.mjs' : req.url.slice(1);
    res.setHeader('Content-Type', mime[path.extname(file)]);
    res.end(await fs.readFile(path.join(root, file)));
    return;
  }
  res.writeHead(404).end();
});

function unicodeMap(pdf) {
  const source = pdf.toString('latin1');
  const reference = source.match(/\/ToUnicode (\d+) 0 R/)[1];
  const object = source.slice(source.indexOf(`\n${reference} 0 obj\n`));
  const streamStart = object.indexOf('stream\n') + 'stream\n'.length;
  const bytes = Buffer.from(object.slice(streamStart, streamStart + Number(object.match(/\/Length (\d+)/)[1])), 'latin1');
  return inflateSync(bytes).toString('ascii');
}

async function main() {
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const url = `http://127.0.0.1:${server.address().port}`;
  let browser;
  try {
    browser = await chromium.launch({executablePath: process.env.RODINKA_BROWSER});
    const page = await browser.newPage({viewport: {width: 390, height: 844}, acceptDownloads: true});
    const requests = [];
    const errors = [];
    page.on('request', (request) => requests.push([request.url(), request.method(), request.postData()]));
    page.on('pageerror', (error) => errors.push(error.message));
    await page.route('**/*', (route) => {
      const request = new URL(route.request().url());
      return request.origin === url && !request.search && allowed.has(request.pathname) ? route.continue() : route.abort();
    });
    await page.addInitScript(() => {
      if (window !== window.top) return;
      window.rodinkaConsent = {analytics: 'denied'};
      window.dataLayer = [];
      window.editorMessages = [];
      addEventListener('message', ({data}) => window.editorMessages.push(data));
    });
    await page.goto(url);
    const editor = page.frameLocator('iframe');
    const text = editor.getByRole('textbox', {name: 'Text dopisu'});
    const privateText = 'Fiktivní Žofie Říčná\n' + 'Čáp běží pěšky. '.repeat(24) + '\n' + 'Ž'.repeat(65);
    await text.fill(privateText);
    await page.waitForFunction(() => window.editorMessages.some((entry) => entry.event === 'start'));
    assert.deepEqual(await page.evaluate(() => window.dataLayer), []);
    assert.equal(await page.locator('[data-free-tool-app]').isVisible(), false);
    await page.evaluate(() => { window.rodinkaConsent.analytics = 'granted'; });

    const syntheticImage = await page.evaluate(() => {
      const canvas = document.createElement('canvas');
      canvas.width = 640;
      canvas.height = 480;
      const graphics = canvas.getContext('2d');
      graphics.fillStyle = '#795340';
      graphics.fillRect(0, 0, canvas.width, canvas.height);
      return canvas.toDataURL('image/png').split(',')[1];
    });
    await editor.getByLabel('Fotografie').setInputFiles({
      name: 'soukroma-rodinna-fotografie.png', mimeType: 'image/png',
      buffer: Buffer.from(syntheticImage, 'base64'),
    });
    await editor.getByRole('img', {name: 'Náhled dopisu'}).waitFor();
    const frame = page.frames().find((candidate) => candidate.url().endsWith(editorPath));
    const cspBlocked = await frame.evaluate(async () => {
      try {
        await fetch('/never-sent?fixture=secret');
        return false;
      } catch {
        return true;
      }
    });
    assert.equal(cspBlocked, true);

    for (const format of ['PDF', 'PNG']) {
      await editor.getByRole('button', {name: `Vytvořit ${format}`}).press('Enter');
      await editor.getByRole('status').getByText('Soubor je připravený').waitFor();
      const [download] = await Promise.all([
        page.waitForEvent('download'), editor.getByRole('link', {name: 'Stáhnout'}).press('Enter'),
      ]);
      assert.equal(download.suggestedFilename(), `rodinka.${format.toLowerCase()}`);
      const bytes = await fs.readFile(await download.path());
      if (format === 'PDF') {
        assert.match(bytes.toString('latin1'), /\/Count 2\b/);
        const boxes = [...bytes.toString('latin1').matchAll(/\/MediaBox \[0 0 ([\d.]+) ([\d.]+)\]/g)];
        assert.deepEqual(boxes.map((box) => box.slice(1).map((dimension) => Math.round(dimension * 25.4 / 72))),
          [[210, 297], [148, 105]]);
        assert.match(bytes.toString('latin1'), /\/Filter \/DCTDecode/);
        assert.match(unicodeMap(bytes), /<017d>/i);
        assert.match(unicodeMap(bytes), /<0158>/i);
      } else {
        assert.equal(bytes.subarray(1, 4).toString(), 'PNG');
        assert.equal(bytes.readUInt32BE(16), Math.floor(210 * 144 / 25.4));
        assert.equal(bytes.readUInt32BE(20), Math.floor(297 * 144 / 25.4));
      }
    }

    assert.equal(await page.locator('[data-free-tool-app]').isVisible(), true);
    await page.setViewportSize({width: 1280, height: 900});
    await frame.locator('#editor').evaluate((node) => {
      node.querySelector('button').dataset.abort = 'true';
    });
    await editor.getByRole('button', {name: 'Vytvořit PDF'}).click();
    await editor.locator('#editor[data-error="cancelled"]').waitFor();
    assert.equal(await editor.getByRole('link', {name: 'Stáhnout'}).count(), 0);

    await page.evaluate(() => { window.rodinkaConsent.analytics = 'denied'; });
    const recorded = await page.evaluate(() => window.dataLayer.length);
    await text.fill('Soukromá zkouška 🧪');
    await frame.locator('#editor').evaluate((node) => {
      node.querySelector('button').dataset.abort = 'false';
    });
    await editor.getByRole('button', {name: 'Vytvořit PDF'}).click();
    const outcome = await frame.waitForFunction(() => {
      const editor = document.querySelector('#editor');
      return editor.dataset.error || (editor.querySelector('a[href]') ? 'ready' : null);
    });
    assert.equal(await outcome.jsonValue(), 'unsupported_text');
    assert.equal(await page.evaluate(() => window.dataLayer.length), recorded);
    const telemetry = await page.evaluate(() => ({events: window.dataLayer, messages: window.editorMessages}));
    assert.ok(telemetry.events.some((event) => event.event === 'free_tool_export_success' && event.format === 'pdf'));
    assert.ok(telemetry.events.some((event) => event.event === 'free_tool_download' && event.format === 'png'));
    for (const sensitive of ['Žofie', 'Soukromá zkouška', 'soukroma-rodinna', 'personal_text', 'blob:', syntheticImage.slice(-40)]) {
      assert.ok(!JSON.stringify({telemetry, requests}).includes(sensitive));
    }
    assert.ok(requests.every(([address, method, data]) => {
      const request = new URL(address);
      return request.origin === url && !request.search && allowed.has(request.pathname) && method === 'GET' && data === null;
    }), JSON.stringify(requests));
    assert.deepEqual(errors, []);
    console.log('Browser export, physical PDF sizes, diacritics, image export, downloads, consent and network privacy passed.');
  } finally {
    await browser?.close();
    server.close();
  }
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
