// Replay independent local transfer controls in separate synthetic ledgers.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {realpathSync,readFileSync,mkdtempSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {Worker,isMainThread,parentPort,workerData} from 'node:worker_threads';
import {initializeLedger,openTransferCopy} from './index.mjs';
import {changes,example,build,op,size,issue,withdraw} from './cases.mjs';

const formatter = value => JSON.stringify(value,null,2)+'\n';
const hash = data => createHash('sha256').update(data).digest('hex');
const read = name => readFileSync(new URL(name,import.meta.url));
function application(dir,label) {
  const file=join(dir,label+'.sqlite');
  initializeLedger(file);
  const clock={now:15},open=()=>openTransferCopy(file,()=>clock.now);
  return {main:open(),peer:open(),clock,open};
}

function start(app,d) {
  const k=issue(app,d);
  assert.ok(k && Object.isFrozen(k));
  assert.deepEqual(Reflect.ownKeys(k),[]);
  assert.deepEqual(app.operation(k,op),{step:'DECISION'});
  return k;
}
function finish(host,d) {
  host.clock.now=d.period.from+5;
  const k=start(host.main,d);
  if(d.revoke) assert.equal(host.peer.revoke(d.input.request),true);
  host.clock.now=d.at??d.period.from+5;
  const result=withdraw(host.main,k,d);
  assert.ok(Object.isFrozen(result));
  assert.deepEqual(withdraw(host.main,k,d),{step:'HALT',output:null,reason:'repeat'});
  return result;
}

// Independent oracle uses raw witness bytes and UTF-8 lead-byte counts.
function expected(d) {
  const {bytes,start,end,generation}=d.original;
  const count=pos=>bytes.subarray(0,pos).reduce((n,b)=>n+Number((b&192)!==128),0);
  return JSON.stringify({format:'beforeword-literal-217',...d.input.request,
    actor:'reader',destination:'local-draft',generation,sourceSHA256:hash(bytes),
    byteStart:start,byteEnd:end,scalarStart:count(start),scalarEnd:count(end),
    utf8Hex:bytes.subarray(start,end).toString('hex')});
}
function exercise({dir,shard,shards,total}) {
  const positive=application(dir,'valid-'+shard);
  const negative=application(dir,'changed-'+shard);
  const rows=[],ids=[];
  try {
    for(let n=shard;n<total;n+=shards) {
      const {grant,pick,path,family,lang}=example(n);
      const release=finish(positive,grant);
      assert.deepEqual(release,{step:'RELEASE',output:pick,reason:'exact',actor:'reader',
        destination:'local-draft',origin:'source',path,run:grant.input.request.run,mode:'extract',wire:expected(grant)});
      const ref={run:release.run,wire:release.wire};
      const valid=build('in-'+n,pick,path,ref),changed=build('in-'+n,pick,path,ref);
      // Send the packet through a strict UTF-8 channel independently of the saved receipt.
      valid.incoming=new TextDecoder('utf-8',{fatal:true}).decode(Buffer.from(release.wire));
      changes.get(family)(changed);
      assert.notDeepEqual(changed,valid);
      const restored=finish(positive,valid);
      assert.deepEqual(restored,{...release,mode:'restore',run:valid.input.request.run});
      assert.deepEqual(Buffer.from(restored.output),grant.original.bytes.subarray(grant.original.start,grant.original.end));
      const denied=finish(negative,changed);
      assert.deepEqual(denied,{step:'HALT',output:null,reason:denied.reason},family);
      assert.ok(!['core','storage','repeat','stage','ticket'].includes(denied.reason),family);
      rows.push([n,lang,path,family,hash(release.wire),denied.reason,pick==='',pick.startsWith('Every word is learned.')||pick.startsWith('Каждое слово выучено.')]);
      ids.push(n);
      if (shard===0 && rows.length%25===0) console.error("Shard 1 of",shards,"checked",rows.length,"triplets");
    }
  } finally {
    for(const h of [positive,negative]) {h.main.close();h.peer.close();}
  }
  for(const h of [positive,negative]) {
    const reopened=h.open();
    try {
      for(const n of ids) {
        const {pick,path}=example(n);
        h.clock.now=20*n+15;
        const reissue=build('in-'+n,pick,path);
        assert.equal(issue(reopened,reissue),null);
        if(h===positive) assert.equal(issue(reopened,build('out-'+n,pick,path)),null);
      }
      h.clock.now=20*(size+1)+15;
      const newTicket=issue(reopened,build('unused','beforeword','source'));
      assert.ok(newTicket && reopened.cancel(newTicket));
    } finally {reopened.close();}
  }
  return rows;
}

function launch(job) {
  return new Promise((resolve,reject)=>{
    const worker=new Worker(new URL(import.meta.url),{workerData:job});
    let rows;
    worker.once('message',out=>rows=out);
    worker.once('error',reject);
    worker.once('exit',code=>code||!rows?reject(Error('Incomplete worker')):resolve(rows));
  });
}

async function run(mode) {
  assert.ok(!mode || mode==='--pilot' || mode==='--check');
  const total=mode==='--pilot'?160:size;
  const source=realpathSync(new URL('../literal215/',import.meta.url));
  for(const base of [source,join(source,'../literal214')]) {
    const previous=JSON.parse(readFileSync(join(base,'lock.json')));
    for(const [file,digest] of Object.entries(previous.files_sha256))
      assert.equal(hash(readFileSync(join(base,file))),digest,file);
  }
  const shards=16,dir=mkdtempSync(join(tmpdir(),'beforeword217-'));
  const jobs=[];
  try {
    for(let shard=0;shard<shards;shard++) jobs.push(launch({dir,shard,shards,total}));
    const rows=(await Promise.all(jobs)).flat().sort(([a],[b])=>a-b);
    assert.equal(rows.length,total);
    const summary={suite:'beforeword-literal217-v1',source:'synthetic local application',modelCalls:0,
      pilot:total!==size,scenarios:total,extractReleases:total,restoreReleases:total,
      validHalts:0,changedHalts:total,changedReleases:0,repeatedTakesBlocked:total*3,
      reissuesAfterReopenBlocked:total*3,emptySelections:0,protocolSelections:0,languages:{},paths:{},changes:{},reasons:{},
      rowsSHA256:hash(JSON.stringify(rows)),files:{}};
    for(const [i,[n,lang,path,family,,reason,empty,protocol]] of rows.entries()) {
      assert.equal(n,i);
      if(empty) summary.emptySelections++;
      if(protocol) summary.protocolSelections++;
      for(const [k,v] of [['languages',lang],['paths',path],['changes',family],['reasons',reason]])
        summary[k][v]=(summary[k][v]??0)+1;
    }
    assert.equal(Object.keys(summary.changes).length,changes.size);
    assert.equal(summary.languages.en,summary.languages.ru);
    assert.equal(summary.paths.source,summary.paths.checked);
    for(const name of ['index.mjs','cases.mjs','verify.mjs','../literal215/index.mjs','../literal215/fixture.mjs',
      '../literal215/comparison.mjs','../literal215/lock.json']) summary.files[name]=hash(read(name));
    if(mode==='--check') assert.deepEqual(summary,JSON.parse(read('summary.json')));
    process.stdout.write(formatter(summary));
  } finally {
    await Promise.allSettled(jobs);
    rmSync(dir,{recursive:true,force:true});
  }
}
if(isMainThread) await run(process.argv[2]);
else parentPort.postMessage(exercise(workerData));
