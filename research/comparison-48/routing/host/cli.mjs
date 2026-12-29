#!/usr/bin/env node
import { readFileSync } from 'node:fs'
import { routeJson } from './host.mjs'

function fail(label) {
  process.exitCode = 2
  process.stderr.write(label + '\n')
}
process.stdout.on('error', () => fail('OUTPUT_ERROR'))
try {
  if (process.argv.length !== 2) throw new TypeError()
  process.stdout.write(routeJson(readFileSync(0)))
} catch {
  fail('INVALID_REQUEST')
}
