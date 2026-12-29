'use strict'
const {cases} = require('./bundle.cjs')
module.exports = (output,context) => {
  const sample = cases.get(context.vars.uid)
  const metadata = context.providerResponse?.metadata ?? context.metadata
  const complete = sample && metadata?.uid===sample.id && metadata?.finish_reason==='stop'
  const pass = Boolean(complete && typeof output==='string' && output===sample.target)
  return {pass, score:pass?1:0, reason:pass?'Exact':complete?'Different text':'Incomplete or unbound reply'}
}
