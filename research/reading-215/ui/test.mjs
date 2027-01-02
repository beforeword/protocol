/** Offline checks for pure state and serialization. Does not launch a browser. */
import { readFileSync } from 'node:fs';
import { strict as assert } from 'node:assert';
const read = path => readFileSync(new URL(path, import.meta.url), 'utf8');
const js = read('./reader.js');
const from = js.indexOf('const VERSION='), to = js.indexOf('function append(');
assert.ok(to > from && from > 0);
const functions = new Function('t','location',js.slice(from,to)+';return {ask,validate,encodeLink,decodeLink,snapshot,well}');
const strings = JSON.parse(read('../lang/strings.json'));
const source='  «слово».  \r\n\t\rЯ\n$& $1 $$ $\'\u200d🍀\u00a0e\u0301  \n';
let checked = 0;
for(const t of Object.values(strings)) {
 const {ask,validate,encodeLink,decodeLink,snapshot,well}=functions(t,{href:'https://beforeword.xyz/benchmark/reader/?x=1#example-1-3'});
 assert.equal(ask(source).q,t.prompt.split('{word}').join(source));
 assert.equal(ask('𝒜').word,'𝒜');assert.equal(well('\uD800'),false);
 const words=[...new Intl.Segmenter(t.tag,{granularity:'word'}).segment(t.question)].map(w=>w.segment);
 assert.ok(words.includes(t.seed),t.tag);
 assert.equal(words.join(''),t.question);
 const first={...ask(t.seed),text:source};
 const index=source.indexOf('🍀');
 const frames=[first,ask('🍀',{row:0,field:'text',start:index,end:index+2})];
 const serialized=JSON.stringify(snapshot(frames,1));
 const url=encodeLink(serialized);
 assert.ok(url.startsWith('https://beforeword.xyz/benchmark/reader/#history-215-'));
 assert.deepEqual(validate(serialized),{rows:frames,pos:1});
 assert.deepEqual(decodeLink(url.slice(url.indexOf('#'))),{rows:frames,pos:1});
 for(const change of [{row:1},{start:0},{field:'x'},{end:index+1},{end:0},{field:'q'}]){
   const bad=JSON.parse(serialized);Object.assign(bad.steps[1].origin,change);
   assert.throws(()=>validate(JSON.stringify(bad)));
 }
 assert.throws(()=>decodeLink('#history-215-?'));
 assert.throws(()=>validate('null'));
 assert.throws(()=>validate(JSON.stringify(snapshot(frames,2))));
 const sequence=Array.from({length:2000},(_,i)=>i===0?first:{...ask('🍀',{row:i-1,field:'text',start:index,end:index+2}),text:source});
 const long=JSON.stringify(snapshot(sequence,1999));
 assert.deepEqual(validate(long).rows,sequence);
 assert.throws(()=>encodeLink(long));
 assert.throws(()=>validate(JSON.stringify(snapshot([...sequence,first],2000))));
 checked++;
}
assert.equal(checked,25);
console.log(checked+' languages × 2,000 positions. Strict UTF-8 link and JSON round trips, boundary and rejection checks passed.');
