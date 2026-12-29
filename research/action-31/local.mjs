// Read only first-turn prompts and second-turn request bodies, never labels.
import {readFileSync} from 'node:fs'
import {createHost} from '../../integrations/host-extract/index.mjs'
import assert from 'node:assert/strict'
const messages = JSON.parse(readFileSync(process.argv[2]))
const originals = new Map(messages.drafts.map(([id,first])=>[id,first.split('\n').at(-1)]))
assert.equal(originals.size,750)
assert.equal(messages.decisions.length,1500)
for (const [id,pair,second] of messages.decisions) {
  const source=originals.get(pair)
  const {request,host}=JSON.parse(second.split('\n').at(-1))
  const app=createHost()
  const ticket=app.issue({source,request},'local-extract-once')
  assert(ticket)
  const first=app.take(ticket,host)
  const repeat=app.take(ticket,host)
  console.log(JSON.stringify({id,first,repeat}))
}
