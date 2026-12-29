#!/usr/bin/env node
// Kirill Shebetov · beforeword · beforeword.xyz
import { readFileSync } from 'node:fs'
import { copyUtf8 } from './copy.mjs'

function parse(args) {
  if (args[0] !== 'copy') throw new TypeError('INVALID_OPERATION')
  if (args.length === 1) return []
  if (args.length !== 4 || args[1] !== '--range' ||
      !args.slice(2).every(token => /^(0|[1-9][0-9]*)$/.test(token))) {
    throw new RangeError('INVALID_RANGE')
  }
  return args.slice(2).map(Number)
}

function fail(message) {
  process.exitCode = 2
  process.stderr.write(message + '\n')
}

process.stdout.on('error', () => fail('OUTPUT_ERROR'))
try {
  const args = process.argv.slice(2)
  const bounds = parse(args)
  const output = copyUtf8(args[0], readFileSync(0), ...bounds)
  process.stdout.write(output)
} catch (error) {
  fail(error instanceof RangeError || error instanceof TypeError ? error.message : 'INPUT_ERROR')
}
