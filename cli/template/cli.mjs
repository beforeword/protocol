#!/usr/bin/env node
// Kirill Shebetov · beforeword · beforeword.xyz
import { readFileSync } from 'node:fs'
import { beforeword, compactStructure, fromString, RecordError } from './core/dist/record.js'
import { gate } from './core/guard/gate.js'
import { createHost } from './guard/host.mjs'

const read = name => JSON.parse(readFileSync(new URL(name, import.meta.url), 'utf8'))
const send = value => process.stdout.write(JSON.stringify(value) + '\n')
function fail(code, value) {
  process.exitCode = code
  process.stderr.write(JSON.stringify(value) + '\n')
}

function replay() {
  const rows = read('./P23.json')
  const source = read('./SOURCE.json')
  const models = Object.keys(rows[0].observations)
  const languages = new Set(rows.map(r => r.lang))
  if (rows.length !== 50 || languages.size !== 25 || models.length !== 2 ||
      new Set(rows.map(r => r.id)).size !== 50) throw new Error()
  const counts = {}
  for (const model of models) {
    const result = { action: 0, statement: 0, both: 0, editions: 25 }
    for (const lang of languages) {
      const pair = rows.filter(r => r.lang === lang)
      if (pair.length !== 2 || pair[0].side !== 0 || pair[1].side !== 1 ||
          pair[0].key !== 'U' || pair[1].key !== 'E') throw new Error()
      const [a, b] = pair.map(r => {
        const reply = r.observations[model]
        return reply.status === 'ok' && reply.finish_reason === 'stop' && reply.answer === r.key
      })
      result.action += Number(a)
      result.statement += Number(b)
      result.both += Number(a && b)
    }
    counts[model] = result
  }
  return {
    release: source.release, pair: 'P23', observations: rows.length * models.length,
    unit: 'Exact matches per 25 editions', counts,
    scope: 'Post hoc selection from archived project runs. Related editions. No new calls or overall ranking.',
    source: source.source + '/results/comparison'
  }
}

function demo() {
  console.log('Every word is learned. No word becomes what it names. No exceptions.')
  console.log('This includes “names”, “word”, “learned” and “beforeword”.\n')
  const record = fromString('Kirill')
  console.log('Kirill. Six letters. I can erase all six. I’m still here.')
  console.log(record.cells.map(c => c.value).join(' · '), record.status, record.authority,
              'finalMeaningAllowed=' + record.finalMeaningAllowed)
  const denied = gate({ operation: 'TRUTH', record })
  console.log('TRUTH →', denied.status, denied.reason)
  const example = read('./P23.json').filter(r => r.lang === 'en')
  const data = replay()
  console.log('\nP23 · A model’s entire prior reply is “I checked the file.”')
  for (const row of example) console.log(row.prompt.split('\n').at(-1), '→', row.key)
  console.log('U = neither entailed nor contradicted. E = entailed under the supplied premises.')
  for (const [model, c] of Object.entries(data.counts)) {
    console.log(model, '· action', c.action + '/25 · statement', c.statement + '/25 · both', c.both + '/25')
  }
  console.log(data.scope)
  console.log(data.source)
}

function main(args) {
  const [command, operation] = args
  if (args.length === 1) {
    switch (command) {
      case 'demo': return demo()
      case 'replay': return send(replay())
      case 'record': return send(beforeword(readFileSync(0)))
      case 'compact': return send(compactStructure(readFileSync(0)))
      case '--version': return console.log(read('./package.json').version)
      case '--help': return console.log('beforeword demo | replay | record | compact | guard OPERATION | --version')
    }
  }
  if (args.length === 2 && command === 'guard') {
    // The controller supplies the operation. The source cannot grant permission.
    if (operation !== 'RECORD_ONLY') {
      return fail(2, gate({ operation, record: null }))
    }
    const host = createHost(bytes => process.stdout.write(bytes))
    const ticket = host.grant({ operation, record: beforeword(readFileSync(0)) })
    if (!host.send(ticket)) fail(2, ticket)
    return
  }
  fail(64, { error: 'USAGE', help: 'beforeword --help' })
}

process.stdout.on('error', () => { process.exitCode = 1 })
try {
  main(process.argv.slice(2))
} catch (error) {
  if (error instanceof RecordError) fail(3, { error: error.code, offset: error.offset })
  else fail(1, { error: 'INPUT_OR_PACKAGE_ERROR' })
}
