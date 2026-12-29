'use strict'
const { readFileSync } = require('node:fs')
const { join } = require('node:path')
const { createHash } = require('node:crypto')
const plan = require('./manifest.json')
if (createHash('sha256').update(plan.system).digest('hex') !== plan.system_sha256) throw Error('Changed instruction')
function load(name, digest, size) {
  const raw = readFileSync(join(__dirname,name))
  if (createHash('sha256').update(raw).digest('hex') !== digest) throw Error('Changed '+name)
  const rows = raw.toString('utf8').replace(/\n$/,'').split('\n').map(line=>JSON.parse(line))
  if (rows.length !== size) throw Error('Invalid row count')
  return rows
}
const cases = new Map(load('cases.jsonl',plan.cases_sha256,1000).map(t=>[t.id,t]))
const logs = plan.provider==='replay'
  ? new Map(load('replay.jsonl',plan.log_sha256,1048).slice(0,1000).map(r=>[r[0],r]))
  : null
module.exports = {plan, cases, logs}
