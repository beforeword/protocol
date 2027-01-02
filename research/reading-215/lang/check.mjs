import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const data=JSON.parse(readFileSync(new URL('strings.json',import.meta.url),'utf8'))
const keys=Object.keys(data.en)
assert.equal(Object.keys(data).length,25)
assert.equal(new Set(Object.values(data).map(d=>d.name)).size,25)
assert.equal(keys.length,34)
for(const [key,d] of Object.entries(data)){
 assert.deepEqual(Object.keys(d), keys)
 assert.equal(Intl.getCanonicalLocales(d.tag)[0].toLowerCase(),key)
 assert.equal(new Intl.Locale(d.tag).getTextInfo?.().direction || d.dir,d.dir)
 assert.equal(d.dir,['ar','he'].includes(key)?'rtl':'ltr')
 const parts=[...new Intl.Segmenter(d.tag,{granularity:'word'}).segment(d.question)]
 assert.equal(parts.map(x=>x.segment).join(''),d.question)
 assert(parts.some(x=>x.isWordLike && x.segment===d.seed),key)
 assert.equal(d.prompt.split('{word}').length,2)
 assert.equal(d.rule.split('beforeword').length,2)
 assert(!Object.values(d).some(x=> !x|| x!==x.normalize('NFC') || x.trim()!==x || /<|>|@@|\p{Cf}|\p{Cc}/u.test(x)))
 for(const field of ['import','export','limit'])assert(d[field].includes('JSON'))
 const test='A $& $1 «Я» ⠀ \r\n é یاد'
 assert(d.prompt.replace('{word}',()=>test).includes(test))
}
console.log('25 locales × '+keys.length+' fields, 25 seeds, all placeholder checks passed')
