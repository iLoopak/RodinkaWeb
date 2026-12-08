// Copies the public Terms and Privacy text from the Rodinka app repository
// into data/legal-content.json, which generate_site.py renders as /terms/ and
// /privacy/ on mojerodinka.cz. The app stays the single source of truth: never
// edit the JSON by hand, change Rodinka/src/features/legal/ and run
//
//   node tools/sync_legal_content.mjs ../Rodinka
//
// Only sections meant for the web are kept (`audience` absent or containing
// 'web'), the same filter LegalScreen applies in the browser build.

import { execFileSync } from 'node:child_process'
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { stripTypeScriptTypes } from 'node:module'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const check = process.argv.includes('--check')
const appRoot = resolve(process.argv.slice(2).find((arg) => arg !== '--check') ?? '../Rodinka')
const legalDir = join(appRoot, 'src/features/legal')
const out = resolve(import.meta.dirname, '../data/legal-content.json')
const work = mkdtempSync(join(tmpdir(), 'rodinka-legal-'))

try {
  const strip = (name) => stripTypeScriptTypes(readFileSync(join(legalDir, `${name}.ts`), 'utf8'))
  const runtimeImport = /^\s*import\s+(?!type\b)/m
  // Only these two pure legal modules may be imported by the snapshot source.
  const allowedImports = /^import \{ (?:OPERATOR|CROSS_FAMILY_PRIVACY_SECTION) \} from '\.\/(?:operator|legalRoutes)'$/gm
  const content = strip('legalContent')
  if (runtimeImport.test(content.replace(allowedImports, ''))) {
    throw new Error('legalContent.ts gained a runtime import; extend this script before syncing.')
  }
  for (const name of ['operator', 'legalRoutes']) {
    const source = strip(name)
    if (runtimeImport.test(source)) throw new Error(`${name}.ts gained a runtime import; extend this script before syncing.`)
    writeFileSync(join(work, `${name}.mjs`), source)
  }
  writeFileSync(join(work, 'legalContent.mjs'), content.replace(allowedImports, (line) => line.replace(/'$/, ".mjs'")))
  const { OPERATOR } = await import(pathToFileURL(join(work, 'operator.mjs')).href)
  const { LEGAL_CONTENT } = await import(pathToFileURL(join(work, 'legalContent.mjs')).href)

  const forWeb = (page) => ({
    title: page.title,
    intro: page.intro ?? '',
    sections: page.sections
      .filter((section) => !section.audience || section.audience.includes('web'))
      .map(({ id, heading, paragraphs, items, links }) => ({ id, heading, paragraphs, items: items ?? [], links: links ?? [] })),
  })
  const languages = Object.fromEntries(Object.entries(LEGAL_CONTENT).map(([language, value]) => [language, {
    operatorHeading: value.operatorHeading,
    registrationLabel: value.registrationLabel,
    businessRegisterLabel: value.businessRegisterLabel,
    phoneLabel: value.phoneLabel,
    notVatRegistered: value.notVatRegistered,
    lastUpdated: value.lastUpdated,
    terms: forWeb(value.terms),
    privacy: forWeb(value.privacy),
  }]))
  for (const language of ['cs', 'sk', 'en']) {
    if (!languages[language]) throw new Error(`Missing ${language} legal content`)
  }
  if (!['legalName', 'address', 'registrationNumber', 'contactEmail', 'contactPhone', 'businessRegister'].every((key) => OPERATOR[key]?.trim())) {
    throw new Error('Operator details are not published in the app; refusing to sync.')
  }

  const commit = execFileSync('git', ['-C', appRoot, 'rev-parse', '--short', 'HEAD'], { encoding: 'utf8' }).trim()
  const payload = {
    source: `iLoopak/Rodinka src/features/legal @ ${commit}`,
    operator: OPERATOR,
    languages,
  }
  const serialized = `${JSON.stringify(payload, null, 2)}\n`
  if (check) {
    if (readFileSync(out, 'utf8') !== serialized) throw new Error('Legal snapshot differs from the selected app checkout; sync it before publishing.')
    console.log('Legal snapshot matches the selected app source.')
  } else {
    writeFileSync(out, serialized)
    console.log(`Wrote ${out} from ${payload.source}.`)
  }
} finally {
  rmSync(work, { recursive: true, force: true })
}
