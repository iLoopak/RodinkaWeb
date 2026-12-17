const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const {once} = require('node:events');
const {mkdir, readFile, writeFile} = require('node:fs/promises');
const path = require('node:path');
const readline = require('node:readline');
const {inflateSync} = require('node:zlib');
const {chromium} = require('playwright');

const root = path.join(__dirname, '..');
const examples = path.join(root, 'assets', 'free-tools', 'examples');
const writeExamples = process.argv.includes('--write-examples');
const personalData = ['Žofie Žitná', 'soukromý syntetický vzkaz'];
const syntheticFilename = 'soukroma-vanocni-fotografie.png';

async function openTool(page, url, slug) {
  await page.goto(new URL(`/nastroje/${slug}/`, url).href);
  return page.frameLocator('iframe[title]');
}

async function prepareAndDownload(page, editor, action, filename) {
  await editor.getByRole('button', {name: action, exact: true}).press('Enter');
  const link = editor.getByRole('link', {name: 'Stáhnout soubor'});
  await link.waitFor({state: 'visible', timeout: 8000});
  const [download] = await Promise.all([page.waitForEvent('download', {timeout: 10000}), link.press('Enter')]);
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

function pdfPageText(bytes, index) {
  const pdf = bytes.toString('latin1');
  const stream = (id) => {
    const object = pdf.slice(pdf.indexOf(`\n${id} 0 obj\n`));
    const start = object.indexOf('stream\n') + 'stream\n'.length;
    const length = Number(object.match(/\/Length (\d+)/)[1]);
    return inflateSync(Buffer.from(object.slice(start, start + length), 'latin1')).toString('ascii');
  };
  const cmap = stream(pdf.match(/\/ToUnicode (\d+) 0 R/)[1]);
  const glyphs = new Map([...cmap.matchAll(/^<([0-9a-f]{4})>[ \t]*<([0-9a-f]{4})>$/gim)].map(([, from, to]) => [
    from.toLowerCase(), String.fromCharCode(parseInt(to, 16)),
  ]));
  const contentIds = [...pdf.matchAll(/\/Contents (\d+) 0 R/g)];
  const content = stream(contentIds[index][1]);
  return [...content.matchAll(/<([0-9a-f]+)> Tj/gi)].map(([, hex]) => (
    hex.toLowerCase().match(/.{4}/g).map((glyph) => glyphs.get(glyph) || '').join('')
  )).join(' ');
}

async function addPicture(page, editor, field = 'Vlastní fotka nebo obrázek (volitelné)', filename = syntheticFilename) {
  const sample = await page.evaluate(() => {
    const canvas = document.createElement('canvas');
    canvas.width = 1200;
    canvas.height = 800;
    const g = canvas.getContext('2d');
    g.fillStyle = '#767545';
    g.fillRect(0, 0, canvas.width, canvas.height);
    g.fillStyle = '#283121';
    g.fillRect(0, 0, 120, 480);
    return canvas.toDataURL('image/png').split(',')[1];
  });
  await editor.getByLabel(field, {exact: true}).setInputFiles({
    name: filename, mimeType: 'image/png', buffer: Buffer.from(sample, 'base64'),
  });
  await editor.getByText(filename, {exact: true}).waitFor();
}

async function saveExample(editor, filename, directory = examples) {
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
  await mkdir(directory, {recursive: true});
  await writeFile(path.join(directory, filename), Buffer.from(data, 'base64'));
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
  await menu.click();
  await summary.click();
  await languages.filter({hasText: 'English'}).click();
  await page.waitForURL('**/en/');
  assert.equal(await page.locator('html').getAttribute('lang'), 'en');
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
  await addPicture(page, editor);
  assert.equal(await page.locator('[data-free-tool-app]').isVisible(), false);
  const pdf = await prepareAndDownload(page, editor, 'Připravit PDF A4', 'dopis-od-jeziska.pdf');
  assertPdf(pdf, [[210, 297]]);
  assert.match(pdf.toString('latin1'), /\/DCTDecode/);
  const cta = page.locator('[data-free-tool-app]');
  assert.equal(await cta.isVisible(), true);
  assert.match(await cta.locator('[data-store-platform="ios"]').getAttribute('href'), /apps\.apple\.com/);
  assert.match(await cta.locator('[data-store-platform="android"]').getAttribute('href'), /play\.google\.com/);
  assert.equal(await cta.locator('.web-app-link').getAttribute('href'), 'https://app.mojerodinka.cz');
  await editor.getByRole('button', {name: 'Vrátit se k úpravám'}).press('Enter');
  await frame.waitForFunction(() => document.activeElement?.tagName === 'TEXTAREA');
  await editor.getByRole('button', {name: 'Odebrat vlastní obrázek'}).press('Enter');
  assert.equal(await editor.getByText(syntheticFilename, {exact: true}).isVisible(), false);
}

async function verifyPostcard(page, url) {
  const editor = await openTool(page, url, 'pohled-od-jeziska');
  const front = editor.getByRole('img', {name: 'Přední strana pohlednice', exact: true});
  const back = editor.getByRole('img', {name: 'Zadní strana pohlednice', exact: true});
  await back.waitFor();
  await front.waitFor();
  if (writeExamples) await saveExample(editor, 'pohled-od-jeziska.webp');

  const greeting = editor.getByLabel('Vánoční pozdrav na přední straně');
  const before = await front.evaluate((canvas) => canvas.toDataURL());
  await greeting.press('Space');
  assert.equal(await greeting.isChecked(), false);
  const frame = page.frames().find((candidate) => candidate.url().includes('/editors/postcard/'));
  await frame.waitForFunction((initial) => {
    const canvas = document.querySelector('.free-tool-preview canvas');
    return canvas && canvas.toDataURL() !== initial;
  }, before);
  await editor.getByLabel('Jméno dítěte (volitelné)', {exact: true}).fill(personalData[0]);
  const message = editor.getByLabel('Vzkaz na zadní straně');
  assert.ok((await message.inputValue()).startsWith(personalData[0]));
  await message.fill(personalData[1]);
  const signature = editor.getByLabel('Podpis Ježíška na zadní straně');
  await signature.press('Space');
  assert.equal(await signature.isChecked(), false);

  const printPdf = () => prepareAndDownload(page, editor, 'Připravit PDF k tisku', 'pohled-od-jeziska.pdf');
  assertPdf(await printPdf(), [[148, 105], [148, 105]]);
  await editor.getByLabel('Formát pohlednice').selectOption('a5');
  await frame.waitForFunction(() => document.querySelector('.free-tool-preview canvas')?.width === Math.floor(210 * 96 / 25.4));
  assertPdf(await printPdf(), [[210, 148], [210, 148]]);
  const cropMarks = editor.getByLabel('PDF na A4 s ořezovými značkami');
  await cropMarks.press('Space');
  assert.equal(await cropMarks.isChecked(), true);
  await editor.getByRole('img', {name: 'Přední strana pohlednice na A4'}).waitFor();
  await addPicture(page, editor);
  await editor.getByLabel('Umístění vlastního obrázku').selectOption('cover');
  const a4WithPicture = await printPdf();
  assertPdf(a4WithPicture, [[297, 210], [297, 210]]);
  assert.match(a4WithPicture.toString('latin1'), /\/DCTDecode/);

  const frontPng = await prepareAndDownload(page, editor, 'Připravit přední PNG', 'pohled-od-jeziska-predni.png');
  const backPng = await prepareAndDownload(page, editor, 'Připravit zadní PNG', 'pohled-od-jeziska-zadni.png');
  for (const png of [frontPng, backPng]) {
    assert.equal(png.subarray(1, 4).toString(), 'PNG');
    assert.equal(png.readUInt32BE(16), Math.floor(210 * 300 / 25.4));
    assert.equal(png.readUInt32BE(20), Math.floor(148 * 300 / 25.4));
  }
  assert.notDeepEqual(frontPng, backPng);
}

function assertPng(bytes, width, height) {
  assert.equal(bytes.subarray(1, 4).toString(), 'PNG');
  assert.equal(bytes.readUInt32BE(16), Math.floor(width * 300 / 25.4));
  assert.equal(bytes.readUInt32BE(20), Math.floor(height * 300 / 25.4));
}

async function verifyVouchers(page, url) {
  const editor = await openTool(page, url, 'rodinne-poukazky');
  const preview = editor.getByRole('img', {name: 'Tisková strana 1'});
  await preview.waitFor();
  const frame = page.frames().find((candidate) => candidate.url().includes('/editors/vouchers/'));
  const waitForChange = (initial) => frame.waitForFunction((previous) => {
    const canvas = document.querySelector('.free-tool-preview canvas');
    return canvas && canvas.toDataURL() !== previous;
  }, initial);
  const motif = editor.locator('details[open]').getByLabel('Vzhled poukázky');
  for (const id of ['classic', 'ink', 'botanical']) {
    const previous = await preview.evaluate((canvas) => canvas.toDataURL());
    await motif.selectOption(id);
    await waitForChange(previous);
    if (id !== 'botanical' && process.env.RODINKA_REVIEW_DIR) {
      await saveExample(editor, `voucher-${id}.webp`, process.env.RODINKA_REVIEW_DIR);
    }
  }
  const before = await preview.evaluate((canvas) => canvas.toDataURL());
  const add = editor.getByRole('button', {name: 'Přidat další poukázku'});
  await add.press('Enter');
  await editor.locator('details[open]').getByLabel('Vzhled poukázky').selectOption('confetti');
  await waitForChange(before);
  if (writeExamples) await saveExample(editor, 'rodinne-poukazky.webp');
  await add.press('Enter');
  await add.press('Enter');
  await editor.getByRole('img', {name: 'Tisková strana 2'}).waitFor();
  const newest = editor.locator('details[open]');
  assert.equal(await newest.getByLabel('Předloha poukázky').locator('option').count(), 14);
  await newest.getByLabel('Pro koho (volitelné)').fill(personalData[0]);
  await newest.getByLabel('Platnost do (volitelné)').fill('2027-01-14');
  await addPicture(page, newest);
  const pdf = await prepareAndDownload(page, editor, 'Připravit sadu v PDF A4', 'rodinne-poukazky.pdf');
  assertPdf(pdf, [[210, 297], [210, 297]]);
  assert.match(pdf.toString('latin1'), /\/DCTDecode/);
  assert.equal(await page.locator('[data-free-tool-app]').getByText(/poukázky/).first().isVisible(), true);
  await editor.getByLabel('Poukázka pro samostatné PNG').selectOption('3');
  assertPng(await prepareAndDownload(page, editor, 'Připravit vybranou poukázku jako PNG', 'rodinna-poukazka.png'), 174, 72);
  await editor.getByRole('button', {name: 'Vrátit se k úpravám'}).press('Enter');
  await frame.waitForFunction(() => document.activeElement?.classList.contains('free-tool-items'));
  await newest.getByRole('button', {name: 'Odebrat poukázku'}).press('Enter');
  const booklet = await prepareAndDownload(page, editor, 'Připravit sadu v PDF A4', 'rodinne-poukazky.pdf');
  assertPdf(booklet, [[210, 297]]);
}

async function verifyGreetings(page, url) {
  const {suggestedPfYear} = await import('../assets/free-tools/editors/greeting-layout.mjs');
  assert.equal(suggestedPfYear(new Date('2026-12-31T12:00:00Z')), 2027);
  assert.equal(suggestedPfYear(new Date('2027-01-01T00:00:00Z')), 2027);
  const editor = await openTool(page, url, 'vanocni-prani');
  const preview = editor.getByRole('img', {name: 'Náhled vánočního přání a PF'});
  const type = editor.getByLabel('Typ přání');
  await preview.waitFor();
  if (writeExamples) {
    const before = await preview.evaluate((canvas) => canvas.toDataURL());
    await type.selectOption('christmas');
    const frame = page.frames().find((candidate) => candidate.url().includes('/editors/greeting/'));
    await frame.waitForFunction((initial) => {
      const canvas = document.querySelector('.free-tool-preview canvas');
      return canvas && canvas.toDataURL() !== initial;
    }, before);
    await saveExample(editor, 'vanocni-prani.webp');
    await type.selectOption('combined');
  }
  const pdf = () => prepareAndDownload(page, editor, 'Připravit PDF k tisku', 'vanocni-prani-pf.pdf');
  const png = () => prepareAndDownload(page, editor, 'Připravit přání jako PNG', 'vanocni-prani-pf.png');
  assertPdf(await pdf(), [[140, 140]]);
  assertPng(await png(), 140, 140);
  await type.selectOption('christmas');
  assert.equal(await editor.getByLabel('Rok PF').isVisible(), false);
  await editor.getByLabel('Formát přání').selectOption('postcard');
  assertPdf(await pdf(), [[148, 105]]);
  await type.selectOption('new-year');
  await editor.getByLabel('Rok PF').fill('2040');
  await editor.getByLabel('Text přání').fill(personalData[1]);
  await editor.getByLabel('Formát přání').selectOption('portrait');
  await addPicture(page, editor, 'První fotka nebo obrázek (volitelné)');
  const collage = editor.getByLabel('Vytvořit koláž z více fotek');
  await collage.press('Space');
  assert.equal(await collage.isChecked(), true);
  await addPicture(page, editor, 'Druhá fotka nebo obrázek (volitelné)', 'soukroma-vanocni-fotografie-2.png');
  assertPng(await png(), 105, 148);
  const fold = editor.getByLabel('Připravit skládací PDF na A4');
  await fold.press('Space');
  assert.equal(await fold.isChecked(), true);
  const folded = await pdf();
  assertPdf(folded, [[297, 210]]);
  assert.match(folded.toString('latin1'), /\/DCTDecode/);
}

async function sampleJpeg(page, width, height, variant = 0) {
  const base64 = await page.evaluate(({width: w, height: h, seed}) => {
    const canvas = document.createElement('canvas');
    canvas.width = w;
    canvas.height = h;
    const g = canvas.getContext('2d');
    g.fillStyle = '#d31b27';
    g.fillRect(0, 0, w / 2, h);
    g.fillStyle = '#164be1';
    g.fillRect(w / 2, 0, w / 2, h);
    if (seed) {
      const gradient = g.createLinearGradient(0, 0, w, h);
      gradient.addColorStop(0, `hsl(${seed * 23} 62% 44%)`);
      gradient.addColorStop(1, `hsl(${seed * 23 + 85} 65% 75%)`);
      g.fillStyle = gradient;
      g.fillRect(0, 0, w, h);
      g.fillStyle = '#fff6db';
      for (let index = 0; index < 18; index += 1) {
        g.beginPath();
        g.arc((index * 357 + seed * 77) % w, (index * 919) % h, 90 + index * 6, 0, Math.PI * 2);
        g.fill();
      }
    }
    const data = canvas.toDataURL('image/jpeg', 0.9).split(',')[1];
    canvas.width = canvas.height = 1;
    return data;
  }, {width, height, seed: variant});
  return Buffer.from(base64, 'base64');
}

async function verifyCalendar(page, url) {
  const editor = await openTool(page, url, 'fotokalendar');
  const year = editor.getByLabel('Rok kalendáře');
  await year.fill('2027');
  const printSettings = editor.getByText('Volby tisku a kalendáře', {exact: true});
  await printSettings.press('Enter');
  const country = editor.getByLabel('Svátky podle země');
  await country.selectOption('CZ');
  await year.fill('2028');
  assert.equal(await country.locator('option').count(), 1);
  await year.fill('2027');
  await country.selectOption('CZ');
  await editor.getByLabel('Přidat čísla týdnů (ISO)').press('Space');
  await editor.getByLabel('Nechat místo na vazbu nebo zavěšení').press('Space');
  await editor.getByText('Narozeniny, výročí a další významné dny', {exact: true}).press('Enter');
  const frame = page.frames().find((candidate) => candidate.url().includes('/editors/calendar/'));
  await frame.evaluate(() => {
    window.previewText = [];
    const original = CanvasRenderingContext2D.prototype.fillText;
    CanvasRenderingContext2D.prototype.fillText = function (text, ...params) {
      window.previewText.push(text);
      return original.call(this, text, ...params);
    };
  });
  const kind = editor.getByLabel('Typ významného dne');
  const addEvent = editor.getByRole('button', {name: 'Přidat významný den'});
  assert.equal(await kind.inputValue(), 'birthday');
  await editor.getByLabel('Datum narození').fill('1989-09-28');
  await editor.getByLabel('Jméno oslavence').fill('Táta');
  await addEvent.press('Enter');
  await editor.getByText(/Významný den byl přidán/).waitFor();
  await editor.getByRole('img', {name: 'Září 2027'}).waitFor();
  await frame.waitForFunction(() => window.previewText.join(' ').includes('38. narozeniny: Táta'));
  await year.fill('2028');
  await editor.getByText('28. září – 39. narozeniny: Táta', {exact: true}).waitFor();
  await year.fill('2027');
  await kind.selectOption('once');
  await editor.getByLabel('Datum významného dne').fill('2026-03-10');
  await editor.getByLabel('Název dne').fill(personalData[0]);
  await addEvent.press('Enter');
  await editor.getByText('Jednorázovou událost zadejte v roce 2027, nebo vyberte jiný typ.', {exact: true}).waitFor();
  assert.equal(await editor.getByRole('button', {name: `Odebrat významný den: ${personalData[0]}`, exact: true}).count(), 0);
  await kind.selectOption('yearly');
  await addEvent.press('Enter');
  await editor.getByRole('img', {name: 'Březen 2027'}).waitFor();
  await editor.getByRole('button', {name: 'Leden Bez fotky', exact: true}).press('Enter');
  const preview = editor.getByRole('img', {name: 'Leden 2027'});
  await preview.waitFor();
  const individual = editor.getByLabel('Vybrat nebo nahradit fotku pro tuto stranu');

  if (writeExamples && process.env.CALENDAR_SAMPLE_PHOTO) {
    const before = await preview.evaluate((canvas) => canvas.toDataURL());
    await individual.setInputFiles(process.env.CALENDAR_SAMPLE_PHOTO);
    await frame.waitForFunction((previous) => {
      const canvas = document.querySelector('.free-tool-preview canvas');
      return canvas && canvas.toDataURL() !== previous;
    }, before);
    await saveExample(editor, 'fotokalendar.webp');
    await editor.getByRole('button', {name: 'Odebrat fotku', exact: true}).press('Enter');
  }

  const basic = await sampleJpeg(page, 320, 140);
  const exif = Buffer.from('ffe100224578696600004d4d002a00000008000101120003000000010006000000000000', 'hex');
  const rotated = Buffer.concat([basic.subarray(0, 2), exif, basic.subarray(2)]);
  const oriented = await frame.evaluate(async (bytes) => {
    const {preparePhotoPreview} = await import('/assets/free-tools/photos.mjs');
    const photo = await preparePhotoPreview(new File([Uint8Array.from(bytes)], 'test-exif.jpg', {type: 'image/jpeg'}));
    const g = photo.canvas.getContext('2d');
    const red = g.getImageData(70, 30, 1, 1).data;
    const blue = g.getImageData(70, 290, 1, 1).data;
    photo.canvas.width = photo.canvas.height = 1;
    return {width: photo.width, height: photo.height, rotated: red[0] > red[2] && blue[2] > blue[0]};
  }, [...rotated]);
  assert.deepEqual(oriented, {width: 140, height: 320, rotated: true});

  await individual.setInputFiles({name: 'synteticky-fotokalendar-mala.jpg', mimeType: 'image/jpeg', buffer: basic});
  await editor.getByText(/má pro tisk nízké rozlišení/).waitFor();
  await editor.getByRole('button', {name: 'Odebrat fotku', exact: true}).press('Enter');
  const files = [];
  for (let index = 1; index <= 13; index += 1) {
    files.push({name: `synteticky-fotokalendar-${index}.jpg`, mimeType: 'image/jpeg',
      buffer: await sampleJpeg(page, 4032, 3024, index)});
  }
  await editor.getByLabel('Vybrat více fotek').setInputFiles(files);
  await editor.getByText(/Přiřazeno 13 z 13/).waitFor();
  assert.equal(await editor.getByLabel('Přidat titulní stranu').isChecked(), true);
  await editor.getByLabel('Přiblížení').press('ArrowRight');
  assert.equal(await editor.getByLabel('Přiblížení').inputValue(), '105');
  await editor.getByLabel('Vodorovná pozice').press('End');
  assert.equal(await editor.getByLabel('Vodorovná pozice').inputValue(), '100');
  await editor.getByLabel('Přesunout nebo vyměnit fotku s').selectOption('1');
  await editor.getByRole('button', {name: 'Přesunout fotku'}).press('Enter');
  await editor.getByText(files[0].name, {exact: true}).waitFor();
  await frame.evaluate(() => {
    const slots = document.querySelectorAll('.free-tool-calendar-slot');
    const dataTransfer = new DataTransfer();
    slots[1].dispatchEvent(new DragEvent('dragstart', {dataTransfer}));
    slots[2].dispatchEvent(new DragEvent('drop', {dataTransfer, cancelable: true}));
  });
  await editor.getByText(files[0].name, {exact: true}).waitFor();
  await editor.getByRole('img', {name: 'Březen 2027'}).waitFor();

  // During this run the sandbox tracks object URL ownership without touching
  // any content. A live photo URL corresponds to one full-image decode.
  const action = 'Připravit fotokalendář v PDF';
  const button = editor.getByRole('button', {name: action});
  await button.press('Enter');
  const cancel = editor.getByRole('button', {name: 'Zrušit export'});
  await cancel.waitFor();
  await cancel.press('Enter');
  await editor.getByText('Export byl zrušen.', {exact: true}).waitFor();
  assert.equal(await editor.getByRole('link', {name: 'Stáhnout soubor'}).isVisible(), false);
  const framesBefore = await frame.evaluate(() => window.calendarProbe.frames);
  const portrait = await prepareAndDownload(page, editor, action, 'rodinny-fotokalendar.pdf');
  assertPdf(portrait, Array.from({length: 13}, () => [210, 297]));
  assert.match(pdfPageText(portrait, 9), /38\. narozeniny: Táta/);
  assert.equal(portrait.toString('latin1').match(/\/DCTDecode/g).length, 13);
  assert.equal(await page.locator('[data-free-tool-app]').getByText(/Plánujte společně/).isVisible(), true);
  assert.ok(await frame.evaluate(() => window.calendarProbe.frames) > framesBefore + 1);
  assert.equal(await frame.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
  await page.setViewportSize({width: 1350, height: 900});
  await editor.getByLabel('Přidat titulní stranu').press('Space');
  await editor.getByLabel('Orientace A4').selectOption('landscape');
  await editor.getByLabel('Vzhled fotokalendáře').selectOption('notes');
  assert.equal(await editor.getByLabel('Přidat místo na poznámky').isChecked(), true);
  const landscape = await prepareAndDownload(page, editor, action, 'rodinny-fotokalendar.pdf');
  assert.equal(await frame.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
  assertPdf(landscape, Array.from({length: 12}, () => [297, 210]));
  assert.equal(landscape.toString('latin1').match(/\/DCTDecode/g).length, 12);
  const probe = await frame.evaluate(() => ({
    live: window.calendarProbe.live.size, peak: window.calendarProbe.peak, decoded: window.calendarProbe.decoded,
    peakHeap: window.calendarProbe.peakHeap,
  }));
  assert.equal(probe.live, 0);
  assert.equal(probe.peak, 1);
  assert.ok(probe.decoded >= 25);
  const sizes = [portrait.length, landscape.length].map((size) => Math.round(size / 1024));
  const heap = probe.peakHeap ? ` Browser JS heap peak: ${Math.round(probe.peakHeap / 1024 ** 2)} MiB.` : '';
  console.log(`Calendar stress test: 13 high-resolution photos, max ${probe.peak} source URL, no retained source URLs, PDF ${sizes.join('/')} KiB.${heap}`);
}

const invitationPrivatePlace = 'Soukromá zkušební adresa 42';
const invitationPrivateContact = 'soukroma-oslava-42@example.invalid';

async function reviewInvitationMotifs(editor, frame, preview) {
  const design = editor.getByLabel('Motiv pozvánky');
  const options = await design.locator('option').evaluateAll((choices) => choices.map(({value}) => value));
  assert.equal(options.length, 9);
  const samples = [];
  let current = await design.inputValue();
  for (const id of options) {
    if (id !== current) {
      const before = await preview.evaluate((canvas) => canvas.toDataURL());
      await design.selectOption(id);
      await frame.waitForFunction((previous) => {
        const canvas = document.querySelector('.free-tool-preview canvas');
        return canvas && canvas.toDataURL() !== previous;
      }, before);
    }
    current = id;
    if (process.env.RODINKA_REVIEW_DIR) samples.push(await preview.evaluate((canvas) => canvas.toDataURL()));
  }
  if (!samples.length) return;
  const encoded = await frame.evaluate(async (images) => {
    const sheet = document.createElement('canvas');
    sheet.width = 900;
    sheet.height = 1110;
    const g = sheet.getContext('2d');
    g.fillStyle = '#ece0cf';
    g.fillRect(0, 0, sheet.width, sheet.height);
    for (const [index, data] of images.entries()) {
      const image = new Image();
      image.src = data;
      await image.decode();
      g.drawImage(image, 38 + (index % 3) * 295, 15 + Math.floor(index / 3) * 365, 234, 330);
    }
    return sheet.toDataURL('image/webp', 0.94).split(',')[1];
  }, samples);
  await mkdir(process.env.RODINKA_REVIEW_DIR, {recursive: true});
  await writeFile(path.join(process.env.RODINKA_REVIEW_DIR, 'invitation-motifs.webp'), Buffer.from(encoded, 'base64'));
}

async function verifyInvitation(page, url) {
  const editor = await openTool(page, url, 'narozeninove-pozvanky');
  const preview = editor.getByRole('img', {name: 'Narozeninová pozvánka k tisku'});
  // In a lazy iframe the preview must load before resolving its real document.
  await preview.waitFor();
  const frame = page.frames().find((candidate) => candidate.url().includes('/editors/invitation/'));
  assert.ok(frame, 'Invitation editor document did not load');
  if (writeExamples) {
    const before = await preview.evaluate((canvas) => canvas.toDataURL());
    await editor.getByLabel('Jméno oslavence').fill('Ema');
    await editor.getByLabel('Věk (volitelné)').fill('7');
    await editor.getByLabel('Datum oslavy').fill('2027-05-04');
    await editor.getByLabel('Čas oslavy').fill('15:30');
    await editor.getByLabel('Místo oslavy').fill('Zahrada u knihovny');
    await frame.waitForFunction((previous) => {
      const canvas = document.querySelector('.free-tool-preview canvas');
      return canvas && canvas.toDataURL() !== previous;
    }, before);
    await saveExample(editor, 'narozeninove-pozvanky.webp');
  }
  await reviewInvitationMotifs(editor, frame, preview);
  await editor.getByLabel('Jméno oslavence').fill(personalData[0]);
  await editor.getByLabel('Datum oslavy').fill('2027-05-04');
  await editor.getByLabel('Čas oslavy').fill('15:30');
  await editor.getByLabel('Místo oslavy').fill(invitationPrivatePlace);
  await editor.getByLabel('Kontakt pro potvrzení účasti (volitelné)').fill(invitationPrivateContact);
  const pdf = () => prepareAndDownload(page, editor, 'Připravit pozvánku v PDF', 'narozeninova-pozvanka.pdf');
  assertPdf(await pdf(), [[105, 148]]);
  await editor.getByLabel('Formát pozvánky').selectOption('a5');
  await addPicture(page, editor);
  const a5 = await pdf();
  assertPdf(a5, [[148, 210]]);
  assert.match(a5.toString('latin1'), /\/DCTDecode/);
  assertPng(await prepareAndDownload(page, editor, 'Připravit pozvánku jako PNG', 'narozeninova-pozvanka.png'), 148, 210);
  const cta = page.locator('[data-free-tool-app]');
  assert.equal(await cta.isVisible(), true);
  assert.equal(await cta.locator('[data-store-platform]').count(), 2);
}

async function verifySchedule(page, url) {
  await page.setViewportSize({width: 390, height: 844});
  const editor = await openTool(page, url, 'rozvrh-hodin');
  const preview = editor.getByRole('img', {name: 'Rozvrh hodin k tisku'});
  await preview.waitFor();
  const frame = page.frames().find((candidate) => candidate.url().includes('/editors/schedule/'));
  const before = await preview.evaluate((canvas) => canvas.toDataURL());
  const view = editor.getByLabel('Zobrazit v editoru');
  assert.equal(await editor.getByRole('columnheader').count(), 2);
  await editor.getByLabel('Pondělí, 1. hodina', {exact: true}).fill('Matematika');
  await editor.getByLabel('Pondělí, 2. hodina', {exact: true}).fill('Český jazyk');
  await editor.getByLabel('1. hodina od', {exact: true}).fill('08:00');
  await editor.getByLabel('1. hodina do', {exact: true}).fill('08:45');
  await editor.getByText('Barvy předmětů', {exact: true}).press('Enter');
  await editor.getByLabel('Předmět k obarvení').selectOption('matematika');
  await editor.getByLabel('Barva předmětu').selectOption('green');
  assert.equal(await editor.getByLabel('Pondělí, 1. hodina', {exact: true}).getAttribute('data-color'), 'green');
  await editor.getByText('Kopírování předmětu', {exact: true}).press('Enter');
  await editor.getByLabel('Zdrojová hodina').selectOption('0-0');
  await editor.getByLabel('Cílová hodina').selectOption('1-0');
  await editor.getByRole('button', {name: 'Zkopírovat předmět'}).press('Enter');
  await editor.getByText('Předmět byl zkopírován.').waitFor();
  await view.selectOption('all');
  assert.equal(await editor.getByRole('columnheader').count(), 6);
  assert.equal(await editor.getByLabel('Úterý, 1. hodina', {exact: true}).inputValue(), 'Matematika');
  assert.equal(await editor.getByLabel('Úterý, 1. hodina', {exact: true}).getAttribute('data-color'), 'green');
  await editor.getByLabel('Pondělí, 7. hodina', {exact: true}).fill('Přírodověda');
  const count = editor.getByLabel('Počet vyučovacích hodin');
  await count.selectOption('5');
  assert.equal(await editor.getByLabel('Pondělí, 7. hodina', {exact: true}).isVisible(), false);
  await count.selectOption('7');
  assert.equal(await editor.getByLabel('Pondělí, 7. hodina', {exact: true}).inputValue(), 'Přírodověda');
  assert.equal(await frame.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);

  const activities = editor.getByLabel('Přidat odpolední aktivity');
  await activities.press('Space');
  await editor.getByLabel('Úterý, odpolední aktivita', {exact: true}).fill('Keramika');
  await editor.getByLabel('Poznámky k rozvrhu').fill('Ve středu vzít výtvarné potřeby.');
  if (writeExamples) {
    await editor.getByLabel('Školní rok').fill('');
    await frame.waitForFunction((previous) => {
      const canvas = document.querySelector('.free-tool-preview canvas');
      return canvas && canvas.toDataURL() !== previous;
    }, before);
    await saveExample(editor, 'rozvrh-hodin.webp');
  }
  await editor.getByLabel('Jméno dítěte').fill(personalData[0]);
  await editor.getByLabel('Třída', {exact: true}).fill('3.B');
  await editor.getByLabel('Poznámky k rozvrhu').fill(personalData[1]);
  const pdf = () => prepareAndDownload(page, editor, 'Připravit rozvrh v PDF', 'rozvrh-hodin.pdf');
  assertPdf(await pdf(), [[297, 210]]);
  await editor.getByLabel('Formát rozvrhu').selectOption('a5');
  await count.selectOption('10');
  const blank = editor.getByLabel('Prázdný rozvrh k ručnímu vyplnění');
  await blank.press('Space');
  assert.equal(await blank.isChecked(), true);
  assertPdf(await pdf(), [[210, 148]]);
  assertPng(await prepareAndDownload(page, editor, 'Připravit rozvrh jako PNG', 'rozvrh-hodin.png'), 210, 148);
  await blank.press('Space');
  assert.equal(await editor.getByLabel('Úterý, 1. hodina', {exact: true}).inputValue(), 'Matematika');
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
      if (window !== window.top) {
        if (!location.pathname.includes('/editors/calendar/')) return;
        const probe = window.calendarProbe = {live: new Set(), peak: 0, frames: 0, decoded: 0, peakHeap: 0};
        const create = URL.createObjectURL.bind(URL);
        const revoke = URL.revokeObjectURL.bind(URL);
        URL.createObjectURL = (content) => {
          const url = create(content);
          if (content instanceof File) {
            probe.live.add(url);
            probe.decoded += 1;
            probe.peak = Math.max(probe.peak, probe.live.size);
          }
          return url;
        };
        URL.revokeObjectURL = (url) => {
          probe.live.delete(url);
          revoke(url);
        };
        const countFrame = () => {
          probe.frames += 1;
          probe.peakHeap = Math.max(probe.peakHeap, performance.memory?.usedJSHeapSize || 0);
          requestAnimationFrame(countFrame);
        };
        requestAnimationFrame(countFrame);
        return;
      }
      localStorage.setItem('rodinka_analytics_consent', JSON.stringify({version: 1, analytics: 'granted'}));
      window.editorMessages = [];
      addEventListener('message', ({data}) => window.editorMessages.push(data));
    });
    await page.goto(url.href);
    await assertLanguageMenu(page);
    await verifyLetter(page, url);
    const capture = () => page.evaluate(() => ({events: window.dataLayer, bridge: window.editorMessages}));
    const messages = [await capture()];
    await verifyPostcard(page, url);
    messages.push(await capture());
    await verifyVouchers(page, url);
    messages.push(await capture());
    await verifyGreetings(page, url);
    messages.push(await capture());
    await verifyCalendar(page, url);
    messages.push(await capture());
    await verifyInvitation(page, url);
    messages.push(await capture());
    await verifySchedule(page, url);
    messages.push(await capture());
    for (const value of [...personalData, invitationPrivatePlace, invitationPrivateContact,
      'soukroma-vanocni-fotografie', 'synteticky-fotokalendar-', 'data:image/png;base64,', 'blob:']) {
      assert.equal(JSON.stringify({requests, messages}).includes(value), false);
      assert.equal(JSON.stringify(requests).includes(encodeURIComponent(value)), false);
    }
    assert.ok(requests.every(([, method, body]) => method === 'GET' && body === null));
    assert.deepEqual(errors, []);
    console.log('Published family tools, exports, store links, language dropdown and privacy passed.');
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
