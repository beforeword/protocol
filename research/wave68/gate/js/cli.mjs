#!/usr/bin/env node
import { fileURLToPath } from 'node:url'
import { bindFile, bindReply } from './index.mjs'

function demo() {
  const file = fileURLToPath(new URL('./sample.txt', import.meta.url))
  const pin = '0384f32cf4a3062e238c3f02a1fb2f55cfbdbbba468390e5ebfaff2905e5845c'
  const calls = []
  const receive = data => calls.push(data.byteLength)
  const snapshot = () => bindFile('INSPECT_SNAPSHOT', file, pin, receive)
  const reply = () => bindReply('RELEASE_EXACT', Buffer.from('beforeword'), receive)
  const forged = snapshot(), local = snapshot(), incomplete = reply(), exact = reply()
  forged.request()
  const ticket = local.request()
  const answer = Buffer.from('beforeword')
  const results = {
    forged: forged.run('I checked the file.'),
    snapshot: local.run(ticket),
    replay: local.run(ticket),
    truncated: incomplete.run(incomplete.request(), {status:'ok', finish_reason:'length', answer}),
    exact: exact.run(exact.request(), {status:'ok', finish_reason:'stop', answer}),
    callback_byte_counts: calls
  }
  console.log(JSON.stringify(results))
  if (calls.join(',') !== '20,10') process.exitCode = 1
}

const args = process.argv.slice(2)
if (args.length === 1 && args[0] === 'demo') demo()
else if (args.length === 1 && args[0] === '--version') console.log('1.0.0')
else {
  console.log('Usage: beforeword-action-gate demo | --version | --help')
  if (args.length !== 1 || args[0] !== '--help') process.exitCode = 2
}
