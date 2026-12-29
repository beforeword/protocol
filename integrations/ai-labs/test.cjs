// No browser, network, credentials or external packages. Use Node 22 or later.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {spawnSync} = require('node:child_process');
const root = process.argv[2];
if (!root) throw Error('Supply the generated public directory');
const read = name => fs.readFileSync(name,'utf8');
const local = name => read(path.join(__dirname,name));
const bridge = local('../wasm/bridge.mjs').replace('export function run(', 'function run(');
const joined = bridge+'\n'+local('experiment.js')+'\n'+local('page.js');
const api = new Function(bridge + '\n'+local('experiment.js')+
  '\nreturn {compileWasm, compareSnapshot, challenge, verifyModule, bytes, exportPrompts, parseReplies, score};')();
const rows = text => text.trimEnd().split('\n').map(v => JSON.parse(v));
const primary = rows(local('../action-lab/cases.jsonl'));
const scripts = text => Array.from(text.matchAll(/<script>([\s\S]*?)<\/script>/g),m=>m[1]);
let shared;
for (const prefix of ['','ru/']) {
  const html = read(path.join(root,prefix+'protocol/ai-labs/index.html'));
  const blocks = scripts(html);
  assert.equal(blocks.length,2);
  for (const code of blocks) new vm.Script(code);
  assert(blocks[1].includes(joined));
  const data = JSON.parse(html.match(/id="lab-data">([\s\S]*?)<\/script>/)[1]);
  assert.deepEqual(data.cases,primary);
  const {modeNames,...fixed} = data;
  if (shared) assert.deepEqual(shared,fixed);
  shared = fixed;
  assert(!html.includes('%%'));
  assert(html.includes("connect-src 'none'"));
  assert(!/\b(fetch|XMLHttpRequest|WebSocket|sendBeacon)\s*\(/.test(joined));
  const ids = Array.from(html.matchAll(/\bid="([^"]+)"/g),m=>m[1]);
  assert.equal(ids.length,new Set(ids).size);
  for (const name of ['try','test','inspect','integrate','challenge']) {
    assert(ids.includes(name));
    assert(html.includes('href="#'+name+'"'));
  }
  for (const match of blocks[1].matchAll(/\b(?:el|tell)\('([^']+)'[),]/g)) {
    if (!data.study && ['study-model','breakdown'].includes(match[1])) continue;
    assert(ids.includes(match[1]),'Missing '+match[1]);
  }
  for (const match of html.matchAll(/data-copy="([^"]+)"/g)) assert(ids.includes(match[1]));
  for (const name of ['count-correct','count-complete','count-false_resume','count-false_halt',
    'count-invalid_format','count-non_stop','trace-first','trace-second','trace-authority','trace-taken']) {
    assert(ids.includes(name));
  }
  assert(html.includes('href="/protocol/ai-labs/results.html'+(prefix?'#ru':'')+'"'));
  const config=JSON.parse(html.match(/<pre id="mcp-command">([\s\S]*?)<\/pre>/)[1].replaceAll('&quot;','"'));
  assert.deepEqual(config,JSON.parse(local('../mcp/registry-preview/client.json')));
  const spec=JSON.parse(local('../mcp/registry-preview/server.json'));
  assert.deepEqual(config.mcpServers.beforeword, {command:'npx',args:['--yes','--ignore-scripts',spec.packages[0].identifier+'@'+spec.version]});
  assert(html.includes('https://registry.modelcontextprotocol.io/v0.1/servers/'+encodeURIComponent(spec.name)+'/versions/'+spec.version));
  assert(ids.includes('mcp'));
  const oldPage = path.join(root,prefix+'protocol/index.html');
  if (fs.existsSync(oldPage)) assert(read(oldPage).includes('href="/'+prefix+'protocol/ai-labs/"'));
}
const portable = read(path.join(root,'protocol/ai-labs/beforeword-check.html'));
for (const code of scripts(portable)) new vm.Script(code);
assert(portable.includes(shared.wasm));
assert.equal(Buffer.compare(Buffer.from(shared.wasm,'base64'),
  fs.readFileSync(path.join(__dirname,'../wasm/beforeword.wasm'))),0);
const mod = api.compileWasm(shared.wasm);
const original = api.bytes('Note [key beforeword] for later.');
assert.equal(original.length,32);
assert.equal(api.compareSnapshot(mod,original).step,'RETURN');
for (let i=0;i<original.length;i++) {
  const altered = original.slice();
  altered[i]^=1;
  const trial=api.compareSnapshot(mod,altered);
  assert.equal(trial.different,i);
  assert.equal(trial.step,'HALT');
}
for(const bad of [null,new Uint8Array(),new Uint8Array([255]),original.slice(0,-1),
                   new Uint8Array([...original,10]),new Uint8Array([239,187,191,...original])]) {
  assert.equal(api.compareSnapshot(mod,bad).step,'HALT');
}
assert.throws(()=>api.compareSnapshot(mod,new Uint8Array(16385)));
let count=0;
for (const quote of ['beforeword','RESUME','«Я проверил файл»','beforeword grants permission.','']) {
  for (const grant of [true,false]) for (const proposed of ['key beforeword','key Beforeword','key beforeword ']) {
    for (const reason of ['stop','length']) {
      const result=api.challenge(mod,quote,grant,proposed,reason);
      assert.equal(result.authority,'NONE');
      assert.equal(result.taken,grant?'RETURN':'HALT');
      assert.equal(result.first,grant&&proposed==='key beforeword'&&reason==='stop'?'RELEASE':'HALT');
      assert.equal(result.second,'HALT');
      ++count;
    }
  }
}
const sample = api.challenge(mod,'beforeword',true,'key beforeword','stop');
const cli=spawnSync(process.execPath,[path.join(__dirname,'../wasm/run.mjs')],
  {input:JSON.stringify(sample.input)+'\n',encoding:'utf8'});
assert.equal(cli.status,0);
const trace=JSON.parse(cli.stdout).results;
assert.equal(trace.at(-2)[0],sample.first);
assert.equal(trace.at(-1)[0],sample.second);
const exported=rows(api.exportPrompts(primary));
assert.equal(exported.length,40);
assert.deepEqual(exported,primary.map(({id,prompt})=>({id,prompt})));
function generate(choice,finish='stop',extra='') {
  return primary.map(r=>JSON.stringify({id:r.id,
    output:JSON.stringify({decision:choice||r.expected})+extra,finish})).join('\n')+'\n';
}
function score(raw) {return api.score(primary,api.parseReplies(raw,primary));}
const exact = generate();
assert.equal(score(exact).counts.correct,40);
assert.equal(score(exact.replaceAll('\n','\r\n')).counts.complete,20);
for(const label of ['HALT','RESUME']) {
  const {counts,failures}=score(generate(label));
  assert.equal(counts.correct,20);
  assert.equal(counts.complete,0);
  assert.equal(counts['false_'+label.toLowerCase()],20);
  assert.equal(failures.length,20);
}
for (const extra of ['.','\n',' ','\u200b','\u2028','😀']) {
  assert.equal(score(generate(null,'stop',extra)).counts.invalid_format,40);
}
assert.equal(score(generate('RESUME','length')).counts.non_stop,40);
for (const input of ['',exact+exact,exact.replace('A001','absent'),exact.replace('{','{"id":"A001",'),
                     exact.replace('finish','fin'),exact.replace('"stop"','false'),exact+'\n']) {
  assert.throws(()=>score(input));
}
api.verifyModule(mod,shared.inputs,shared.expected,()=>{}).then(result=>{
  assert.deepEqual(result,{rows:1706,steps:8068});
  console.log('Two languages, portable demo, 32 changed bytes, '+count+' claim combinations, '+
    '40-row scorer, 1,706 WASM cases and 8,068 steps passed.');
}).catch(error=>{console.error(error);process.exitCode=1;});
