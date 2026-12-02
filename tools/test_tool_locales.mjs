import assert from 'node:assert/strict';
import {readFileSync, readdirSync} from 'node:fs';
import {test} from 'node:test';

const editors = new URL('../assets/free-tools/editors/', import.meta.url);
const expected = new Set();
for (const name of readdirSync(editors)) {
  if (!name.endsWith('.mjs') || name.startsWith('tool-copy-')) continue;
  const source = readFileSync(new URL(name, editors), 'utf8');
  for (const match of source.matchAll(/\bt\((["'])(.*?)\1/g)) expected.add(match[2]);
}
const tokens = (text) => new Set(text.match(/\{\d+\}/g) || []);
for (const locale of ['en', 'sk', 'de', 'pl']) {
  test(`${locale}: editors translate every visible message and preserve placeholders`, async () => {
    const {default: copy} = await import(new URL(`tool-copy-${locale}.mjs`, editors));
    for (const key of expected) {
      assert.ok(Object.hasOwn(copy, key) && copy[key].trim(), `Missing ${locale} message: ${key}`);
      // Some locales legitimately omit an age unit when using a birthday ordinal.
      if (key === 'Slavíme {0} {1}' && locale !== 'sk') continue;
      assert.deepEqual(tokens(copy[key]), tokens(key), key);
    }
  });
}
