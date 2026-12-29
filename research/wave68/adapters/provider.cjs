'use strict'
const {plan,cases,logs} = require('./bundle.cjs')
function response(uid,finish_reason,text) {
  return {output:typeof text==='string'?text:'',metadata:{uid,finish_reason}}
}
module.exports = class Beforeword {
  id() { return ['beforeword',plan.condition,plan.provider,plan.log||''].join('-') }

  async callApi(prompt,context) {
    const uid = context.vars.uid
    const sample = cases.get(uid)
    if (!sample || sample.prompt!==prompt) return {error:'Unrecognized or altered prompt'}
    if (plan.provider==='fixture') return response(uid,'stop',sample.target)
    if (plan.provider==='replay') {
      const row = logs.get(uid)
      if (!row || row.length!==5 || typeof row[2]!=='string' ||
          !row.slice(3).every(n=>Number.isSafeInteger(n)&&n>=0)) return response(uid,'error',row?.[2])
      return response(uid,row[1],row[2])
    }
    const model = process.env.BEFOREWORD_MODEL
    const port = Number(process.env.BEFOREWORD_PORT)
    if (plan.provider!=='loopback'||!model||!Number.isInteger(port)||port<1||port>65535)
      return {error:'Set BEFOREWORD_MODEL and BEFOREWORD_PORT for a local server'}
    const messages = plan.system ? [{role:'system',content:plan.system}] : []
    messages.push({role:'user',content:prompt})
    const {temperature,max_tokens,seed} = plan
    const res = await fetch('http://127.0.0.1:'+port+'/v1/chat/completions',{
      method:'POST',redirect:'error',signal:AbortSignal.timeout(100000),
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({model,temperature,max_tokens,seed,stream:false,messages})
    })
    if (!res.ok) return {error:'Local HTTP '+res.status}
    const body = await res.json()
    const one = body.choices?.[0], msg=one?.message
    if (body.model!==model || body.choices?.length!==1 || msg?.role!=='assistant' ||
        msg.tool_calls?.length || msg.refusal || typeof msg.content!=='string')
      return {error:'Invalid model, role or reply'}
    return response(uid,one.finish_reason,msg.content)
  }
}
