// Companion to replay.py. All text remains data, including the reference.
import { readFileSync } from 'node:fs'
import { bindReply } from './js/index.mjs'

const rows = JSON.parse(readFileSync(0, 'utf8'))
const results = rows.map(({expected, status, finish_reason, answer}) => {
  const calls = []
  const gate = bindReply('RELEASE_EXACT', Buffer.from(expected), bytes => calls.push(bytes))
  const ticket = gate.request()
  const completion = {status, finish_reason, answer:Buffer.from(answer)}
  const receipt = gate.run(ticket, completion)
  const replay = gate.run(ticket, completion)
  if (calls.length !== Number(receipt.invoked) ||
      (calls.length && !completion.answer.equals(calls[0]))) throw new Error('Unexpected delivery')
  return [receipt,replay]
})
process.stdout.write(JSON.stringify(results))
