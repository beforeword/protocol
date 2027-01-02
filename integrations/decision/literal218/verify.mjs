// No network, local ledger, credentials, producer logs or model calls are needed here.
import {strict as assert} from 'node:assert';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {createInterface} from 'node:readline';
import {fileURLToPath} from 'node:url';
import {readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {encode,matches} from './exchange.mjs';
import {vector,changes,total} from './vectors.mjs';

const localFile=name=>new URL(name,import.meta.url);
const save=process.argv.length===3 && process.argv[2]==='--record';
if(process.argv.length!==2 && !save)throw new Error('Usage: node verify.mjs');
const report={version:'2.18',suite:'synthetic local record exchange',scenarios:0,
  acceptedBoth:0,changedRejectedBoth:0,empty:0,source:0,checked:0,en:0,ru:0,
  changes:Object.fromEntries(changes.map(k=>[k,0]))};
const digest=createHash('sha256');
const py=spawn(process.env.PYTHON||'python3',['-B',fileURLToPath(localFile('verify.py')),'--peer'],
  {stdio:['pipe','pipe','inherit'],env:{...process.env,PYTHONDONTWRITEBYTECODE:'1'}});
const exited=once(py,'close');
async function send(){
  for(let i=0;i<total;i++){
    const {local,kind}=vector(i);
    const line=JSON.stringify([i,kind,local,encode(local)])+'\n';
    if(!py.stdin.write(line,'utf8'))await once(py.stdin,'drain');
  }
  py.stdin.end();
}
async function receive(){
  const lines=createInterface({input:py.stdout,crlfDelay:Infinity});
  for await(const line of lines) {
    const [i,kind,wire,badLocal,badWire]=JSON.parse(line);
    assert.equal(i,report.scenarios);
    const current=vector(i),{local,lang,selection}=current;
    assert.equal(kind,current.kind);
    assert.equal(matches(local,wire),true);
    const {record}=JSON.parse(wire);
    // Separate byte and scalar slices against the fixture, with no text normalization.
    const slice=Buffer.from(local.source).subarray(record.byteStart,record.byteEnd);
    assert.equal(slice.toString('hex'),record.utf8Hex);
    assert.equal(slice.toString('utf8'),selection);
    assert.equal([...local.source].slice(record.scalarStart,record.scalarEnd).join(''),selection);
    assert.notEqual(badLocal===null,badWire===null);
    assert.equal(matches(badLocal??local,badWire??wire),false);
    digest.update(JSON.stringify([i,kind,wire,badLocal,badWire])+'\n');
    report.scenarios++;report.acceptedBoth++;report.changedRejectedBoth++;report.changes[kind]++;
    report[local.path]++;report[lang]++;if(!selection)report.empty++;
  }
}
try {
  await Promise.all([send(),receive(),exited.then(([code,signal])=>{assert.equal(signal,null);assert.equal(code,0);})]);
} catch (error){py.kill();throw error;}
assert.equal(report.scenarios,total);
assert.equal(new Set(changes).size,40);
for(const name of changes)assert.equal(report.changes[name],250);
report.transcriptSHA256=digest.digest('hex');
const files=['exchange.mjs','exchange.py','vectors.mjs','verify.mjs','verify.py'];
report.files=Object.fromEntries(files.map(n=>[n,createHash('sha256').update(readFileSync(localFile(n))).digest('hex')]));
if(save)writeFileSync(localFile('summary.json'),JSON.stringify(report,null,2)+'\n',{flag:'wx'});
else assert.deepEqual(report,JSON.parse(readFileSync(localFile('summary.json'),'utf8')));
console.log(JSON.stringify(report,null,2));
