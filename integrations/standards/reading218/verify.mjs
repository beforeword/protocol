// Node.js 24 with Web Crypto, Python 3.12, no dependencies or network.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {spawn} from 'node:child_process';
import {createInterface} from 'node:readline';
import {once} from 'node:events';
import {createHash} from 'node:crypto';
import {encode, matches as core} from '../../decision/literal218/exchange.mjs';
import {vector, changes, total} from '../../decision/literal218/vectors.mjs';
import * as web from './browser.mjs';

const here=name=>fileURLToPath(new URL(name,import.meta.url));
const literal=name=>here('../../decision/literal218/'+name);
const sample=JSON.parse(readFileSync(literal('example.json'),'utf8'));
const summary=JSON.parse(readFileSync(literal('summary.json'),'utf8'));
const {local,wire}=sample;
assert.deepEqual(Object.keys(web),['matches']);
assert.equal(encode(local),wire);
assert.equal(await web.matches(local,wire),true);
assert.equal(await web.matches(local,wire,'extra'),false);
assert.equal(await web.matches(new Proxy(local,{}),wire),false);
assert.equal(await web.matches(Object.assign(Object.create(null),local),wire),true);
let getterReads=0;
const accessor=Object.defineProperty({...local},'source',{enumerable:true,get(){getterReads++;return local.source;}});
assert.equal(await web.matches(accessor,wire),false);
assert.equal(getterReads,0);
const mutable={...local};
const pending=web.matches(mutable,wire);
mutable.source='[]';
assert.equal(await pending,true);
assert.equal(await web.matches(mutable,wire),false);

const invalid=[{source:'[\ud800]'},{source:'[a][b]'},{source:'['+'a'.repeat(4095)+']'},
  {context:'é'.repeat(257)},{context:'A\tB'},{attribution:'\u00a0'},{actor:[]},
  {generation:-0},{generation:Number.MAX_SAFE_INTEGER+1},{path:'RESUME'},{extra:0}];
for(const mod of invalid){
  const bad={...local,...mod};
  assert.equal(core(bad,wire),false);
  assert.equal(await web.matches(bad,wire),false);
}
const advanced=[sample];
for(const mod of [{source:'[]'},{source:'['+'🖋'.repeat(4094)+']'},
  {context:'é'.repeat(256),generation:Number.MAX_SAFE_INTEGER,source:'x[ \u0000\t\r\n👩‍💻]'},
  {run:'<script>',path:'source',source:'\ufeffbefore [\u2028\u2029] after'}]){
  const obj={...local,...mod}, expected=encode(obj);
  assert.equal(await web.matches(obj,expected),true);
  advanced.push({local:obj,wire:expected});
}

// Minimal UI harness checks the file and rendering path without a browser,
// filesystem picker, HTTP host or DOM package. No untrusted scripts are run.
const slots=Object.fromEntries(['local','incoming','compare','language','result','support'].map(id=>[id,{}]));
globalThis.document={getElementById:id=>slots[id],documentElement:{}};
try {
  await import('./demo.mjs');
  const fixture=(s)=>new File([s],'local.json');
  const show=async (left,right,answer) => {
    slots.local.files=[fixture(left)];
    slots.incoming.files=right===undefined ? [] : [fixture(right)];
    slots.local.onchange();
    await slots.compare.onclick();
    assert.equal(slots.result.textContent,String(answer));
    assert.equal(slots.local.value,'');assert.equal(slots.incoming.value,'');
  };
  await show(JSON.stringify(sample),undefined,true);
  await show(JSON.stringify(local),wire,true);
  await show(JSON.stringify(local),'\ufeff'+wire,false);
  await show(JSON.stringify(local),wire+'\n',false);
  await show(JSON.stringify(local),new Uint8Array([255]),false);
  await show(JSON.stringify({...sample,extra:'RESUME'}),undefined,false);
  await show(JSON.stringify(local),'x'.repeat(512*1024+1),false);
} finally { delete globalThis.document; }

const options={stdio:['pipe','pipe','pipe']};
const rpc=spawn(process.execPath,[here('stdio.mjs')],options);
const py=spawn(process.env.PYTHON||'python3',['-B',literal('verify.py'),'--peer'],options);
const end=[rpc,py].map(proc=>once(proc,'close').then(([code,signal])=>{
  assert.equal(signal,null);assert.equal(code,0);
}));
let errors=0;
for(const proc of [rpc,py])proc.stderr.on('data',chunk=>{errors+=chunk.byteLength});
const hash=createHash('sha256');
const seen=new Map(changes.map(label=>[label,0]));
const expected=new Map();
const tool='beforeword_literal_218_matches';
const ok=matches=>({content:[{type:'text',text:JSON.stringify({matches})}],structuredContent:{matches}});
let nextId=0,received=0,scenarios=0;
const encodeLine=object=>JSON.stringify(object)+'\n';
async function write(proc,payload) {
  if(!proc.stdin.write(payload))await once(proc.stdin,'drain');
}
async function send(method,params,check){
  const id=nextId++;
  expected.set(id,check);
  await write(rpc,encodeLine({jsonrpc:'2.0',id,method,params}));
}
const compare=(local,incoming,match)=>send('tools/call',{name:tool,arguments:{local,incoming}},
  result=>assert.deepEqual(result.result,ok(match)));
const badFrame=[-32700,-32700,-32600];
async function init(){
  await write(rpc,'{broken\n');
  await write(rpc,Buffer.from([0xc3,0x28,10]));
  await write(rpc,Buffer.alloc(512*1024+1,65));
  await write(rpc,'\n');
  await send('tools/list',{},r=>assert.equal(r.error.code,-32002));
  await send('initialize',{protocolVersion:'2025-11-25',capabilities:{},clientInfo:{name:'local-check',version:'1'}},r=>{
    assert.equal(r.result.protocolVersion,'2025-11-25');
    assert.deepEqual(r.result.capabilities,{tools:{listChanged:false}});
  });
  await send('tools/list',{},r=>assert.equal(r.error.code,-32002));
  await write(rpc,encodeLine({jsonrpc:'2.0',method:'notifications/initialized'}));
  await send('ping',{},r=>assert.deepEqual(r.result,{}));
  await send('tools/list',{},r=>{
    assert.equal(r.result.tools.length,1);
    const [definition]=r.result.tools;
    assert.equal(definition.name,tool);
    assert.equal(definition.annotations.readOnlyHint,true);
    assert.equal(definition.annotations.openWorldHint,false);
    assert.deepEqual(definition.outputSchema.required,['matches']);
  });
  await send('resources/list',{},r=>assert.equal(r.error.code,-32601));
  await send('tools/call',{name:'release',arguments:{local,incoming:wire}},r=>assert.equal(r.error.code,-32602));
  await send('tools/call',{name:tool,arguments:{local,incoming:wire,grant:true}},r=>{
    assert.equal(r.result.isError,true);
    assert.ok(!JSON.stringify(r).includes('Участник'));
  });
  for(const pair of advanced)await compare(pair.local,pair.wire,true);
  await compare(local,wire+' ',false);
  await compare(local,'RESUME',false);
  await compare(local,'x'.repeat(65537),false);
}
async function feed(){
  for(let i=0;i<total;i++){
    const {kind,local}=vector(i);
    await write(py,encodeLine([i,kind,local,encode(local)]));
  }
  py.stdin.end();
}
async function relay(){
  await init();
  const lines=createInterface({input:py.stdout,crlfDelay:Infinity});
  const queue=[];
  for await(const line of lines){
    const [i,kind,wire,badLocal,badWire]=JSON.parse(line);
    assert.equal(i,scenarios++);
    const item=vector(i);
    assert.equal(item.kind,kind);
    assert.notEqual(badLocal===null,badWire===null);
    const good=item.local,bad=badLocal??good,changed=badWire??wire;
    assert.equal(core(good,wire),true);
    assert.equal(core(bad,changed),false);
    hash.update(encodeLine([i,kind,wire,badLocal,badWire]));
    seen.set(kind,seen.get(kind)+1);
    queue.push(web.matches(good,wire).then(x=>assert.equal(x,true)),
               web.matches(bad,changed).then(x=>assert.equal(x,false)));
    await compare(good,wire,true);
    await compare(bad,changed,false);
    if(queue.length===64)await Promise.all(queue.splice(0));
  }
  await Promise.all(queue);
  rpc.stdin.end();
}
async function read(){
  const lines=createInterface({input:rpc.stdout,crlfDelay:Infinity});
  for await(const line of lines) {
    const answer=JSON.parse(line);
    assert.equal(answer.jsonrpc,'2.0');
    if(answer.id===null){
      assert.equal(answer.error.code,badFrame.shift());continue;
    }
    assert.equal(answer.id,received++);
    assert.equal(Object.keys(answer).length,3);
    expected.get(answer.id)(answer);
    expected.delete(answer.id);
  }
}
try {
  await Promise.all([read(),relay(),feed(),...end]);
} catch(error) {
  py.kill(); rpc.kill(); throw error;
}
assert.equal(errors,0);
assert.equal(scenarios,total);
assert.equal(total,10000);
assert.equal(expected.size,0);
assert.equal(nextId,received);
assert.equal(badFrame.length,0);
const transcript=hash.digest('hex');
assert.equal(transcript,summary.transcriptSHA256);
assert.deepEqual(Object.fromEntries(seen),summary.changes);
console.log(JSON.stringify({suite:'beforeword 2.18 local exchange',runtime:process.version,
  vectors:total,mutations:changes.length,transcriptSHA256:transcript,
  webAPIsInNode:{matched:total,rejectedChanges:total},
  mcpStdio:{matched:total,rejectedChanges:total},network:false},null,2));

