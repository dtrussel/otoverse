// @vitest-environment node
import { spawnSync } from 'node:child_process'
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { initialScripts } from './initial_payload.mjs'

const SCRIPT = join(dirname(fileURLToPath(import.meta.url)), 'initial_payload.mjs')

/** A build in miniature: the entry imports `shared` statically and `scene` lazily. */
const BUILD = {
  'index.html': `<!doctype html><html><head>
    <script type="module" crossorigin src="/assets/entry.js"></script></head></html>`,
  'assets/entry.js': `import{a as r}from"./shared.js";const s=()=>import("./scene.js");r(s)`,
  'assets/shared.js': `export{b as a}from"./deep.js"`,
  'assets/deep.js': `const b=(f)=>f();export{b}`,
  'assets/scene.js': `import"./shared.js";console.log("three")`,
}

let dist
beforeEach(() => {
  dist = mkdtempSync(join(tmpdir(), 'otoverse-dist-'))
})
afterEach(() => rmSync(dist, { recursive: true, force: true }))

function write(files) {
  for (const [name, text] of Object.entries(files)) {
    mkdirSync(dirname(join(dist, name)), { recursive: true })
    writeFileSync(join(dist, name), text)
  }
}

const EAGER = ['assets/deep.js', 'assets/entry.js', 'assets/shared.js']

describe('initial scripts of a build', () => {
  it('follows static imports, not lazy ones', () => {
    write(BUILD)
    expect(initialScripts(dist, '/')).toEqual(EAGER)
  })

  it('counts a lazy chunk that index.html preloads', () => {
    const link = '<link rel="modulepreload" crossorigin href="/assets/scene.js"></head>'
    write({ ...BUILD, 'index.html': BUILD['index.html'].replace('</head>', link) })
    expect(initialScripts(dist, '/')).toEqual([...EAGER, 'assets/scene.js'].sort())
  })

  it('reads a build made for a sub-path', () => {
    const html = BUILD['index.html'].replace('/assets/', '/otoverse/assets/')
    write({ ...BUILD, 'index.html': html })
    expect(initialScripts(dist, '/otoverse/')).toEqual(EAGER)
  })

  it('refuses a page without scripts rather than measuring nothing', () => {
    write({ 'index.html': '<!doctype html>' })
    expect(() => initialScripts(dist, '/')).toThrow(/no script/i)
  })
})

describe('the budget check', () => {
  const run = (budget) => spawnSync(process.execPath, [SCRIPT, dist, String(budget)])

  it('passes within the budget and fails above it', () => {
    write(BUILD)
    expect(run(10_000).status).toBe(0)
    const over = run(10)
    expect(over.status).toBe(1)
    expect(over.stderr.toString()).toMatch(/over the budget/i)
  })
})
