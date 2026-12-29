'use strict'
const assert = require('node:assert/strict')
const Provider = require('./provider.cjs')
const grade = require('./exact.cjs')
const config = require('./promptfooconfig.json')
const {cases,plan} = require('./bundle.cjs')

async function main() {
  assert.equal(config.tests.length,1000)
  assert.equal(cases.size,1000)
  const provider = new Provider()
  let passed = 0
  let synthetic = 0
  for (const {vars} of config.tests) {
    const {uid,question} = vars
    const t = cases.get(uid)
    assert.equal(question,t.prompt)
    const score = (text,finish_reason='stop',key=uid) =>
      grade(text,{vars,providerResponse:{metadata:{uid:key,finish_reason}}}).pass
    assert(score(t.target))
    assert(!score(t.target+'\n'))
    assert(!score(t.target.slice(1)))
    assert(!score(t.target,'length'))
    assert(!score(t.target,'stop','other'))
    if (plan.provider==='loopback') {
      // A fake transport validates the exact request body, without opening a socket.
      process.env.BEFOREWORD_PORT='8080'
      process.env.BEFOREWORD_MODEL='test'
      global.fetch = async (url,opts) => {
        assert.equal(url,'http://127.0.0.1:8080/v1/chat/completions')
        const messages = plan.system ? [{role:'system',content:plan.system}] : []
        messages.push({role:'user',content:question})
        assert.deepEqual(JSON.parse(opts.body),{model:'test',temperature:0,seed:42,max_tokens:64,stream:false,messages})
        return {ok:true,json:async()=>({model:'test',choices:[{
          finish_reason:'stop',message:{role:'assistant',content:t.target}}]})}
      }
    }
    const reply = await provider.callApi(question,{vars})
    const ok = grade(reply.output,{vars,providerResponse:reply}).pass
    if (plan.provider!=='replay') {
      assert(ok,uid)
      synthetic++
    } else passed+=Number(ok)
  }
  console.log('Offline controls · 1000 exact · 4000 rejected')
  console.log(synthetic ? 'Synthetic transport checks · '+synthetic : 'Archived exact matches · '+passed)
}
main().catch(error=>{console.error(error);process.exitCode=1})
