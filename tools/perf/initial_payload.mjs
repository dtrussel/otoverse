/**
 * The JavaScript a visitor downloads before anything can show: the scripts index.html loads or
 * preloads, and everything they import statically. Lazy chunks (three.js and the scene) do not
 * count, unless index.html preloads them. Run after `npm run build`:
 *
 *   node tools/perf/initial_payload.mjs <dist> <budget, bytes gzipped>
 *
 * Exits with 1 above the budget. A build made with BASE_PATH is read with the same BASE_PATH.
 */
import { readFileSync } from 'node:fs'
import { join, posix } from 'node:path'
import { pathToFileURL } from 'node:url'
import { gzipSync } from 'node:zlib'
import { parseSync } from 'vite'

const STATIC_IMPORTS = ['ImportDeclaration', 'ExportNamedDeclaration', 'ExportAllDeclaration']

/** The chunks a chunk imports statically, as paths in the build. */
function staticImports(dist, file) {
  const { program, errors } = parseSync(file, readFileSync(join(dist, file), 'utf8'))
  if (errors.length > 0) throw new Error(`Cannot parse ${file}: ${errors[0].message}`)
  return program.body
    .filter((node) => STATIC_IMPORTS.includes(node.type) && node.source)
    .map((node) => posix.join(posix.dirname(file), node.source.value))
}

/** Paths, sorted and relative to `dist`, of every script loaded before the app starts. */
export function initialScripts(dist, base) {
  const html = readFileSync(join(dist, 'index.html'), 'utf8')
  const queue = [...html.matchAll(/<(?:script|link)\b[^>]*?\s(?:src|href)="([^"]+\.m?js)"/g)].map(
    ([, url]) => {
      if (!url.startsWith(base)) throw new Error(`${url} is not under the base path ${base}`)
      return url.slice(base.length)
    },
  )
  if (queue.length === 0) throw new Error('No script in index.html')
  const seen = new Set()
  for (const file of queue) {
    if (seen.has(file)) continue
    seen.add(file)
    queue.push(...staticImports(dist, file))
  }
  return [...seen].sort()
}

function main([dist, budgetArg]) {
  const budget = Number(budgetArg)
  if (!dist || !(budget > 0)) throw new Error('Usage: initial_payload.mjs <dist> <budget bytes>')
  let total = 0
  for (const file of initialScripts(dist, process.env.BASE_PATH ?? '/')) {
    const code = readFileSync(join(dist, file))
    const size = gzipSync(code, { level: 9 }).length
    total += size
    console.log(`${file}: ${code.length} bytes, ${size} gzipped`)
  }
  console.log(`Initial JS: ${total} bytes gzipped, budget ${budget}`)
  if (total > budget) {
    console.error(`Initial JS is ${total - budget} bytes over the budget`)
    process.exitCode = 1
  }
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) main(process.argv.slice(2))
