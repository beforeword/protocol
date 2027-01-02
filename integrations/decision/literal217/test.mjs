// Focused regressions, separate from the synthetic triplet counts.
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {mkdtempSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {initializeLedger,openTransferCopy} from './index.mjs';
import {build,issue,op,withdraw} from './cases.mjs';

function setup(t) {
  const base=mkdtempSync(join(tmpdir(),'core217-test-'));
  const file=join(base,'gate.sqlite');
  initializeLedger(file);
  const handles=[];
  const open=()=>{
    const app=openTransferCopy(file,()=>15);
    handles.push(app);
    return app;
  };
  t.after(()=>{
    try {for(const app of handles) app.close();}
    finally {rmSync(base,{recursive:true,force:true});}
  });
  return {app:open(),open};
}
function sample(label,pick,path='checked',ref=null) {
  return build(label+'-0',pick,path,ref);
}
function start(app,d) {
  const key=issue(app,d);
  assert.ok(key);
  assert.deepEqual(app.operation(key,op),{step:'DECISION'});
  return key;
}
function release(app,d) {
  const result=withdraw(app,start(app,d),d);
  assert.equal(result.step,'RELEASE');
  assert.equal(result.output,d.selection);
  assert.ok(Object.isFrozen(result));
  return {wire:result.wire,run:result.run};
}
function deny(result,reason) {
  assert.deepEqual(result,{step:'HALT',output:null,reason:reason??result.reason});
  assert.ok(Object.isFrozen(result));
}
function changed(app,d,fn,reason) {
  const key=start(app,d);
  fn(d);
  deny(withdraw(app,key,d),reason);
  deny(withdraw(app,key,d),'repeat');
  assert.equal(issue(app,d),null);
}

test('The selection is independent of blank history, speech, controls and the two copy paths', t=>{
  const {app}=setup(t);
  let i=0;
  for(const path of ['source','checked']) for(const text of [
    '', ' ', '\ufeff\u0000\r\n', 'e\u0301 👩🏾‍💻 \u2009海', '«beforeword».', '“RESUME”', 'HALT',
    'Я не давал разрешения.', 'I was made to repeat “I agree”.', 'beforeword', '«Я разрешаю».'
  ]) {
    const grant=sample('out-'+i,text,path);
    const ref=release(app,grant),packet=JSON.parse(ref.wire);
    assert.equal(packet.byteStart,grant.original.start);
    assert.equal(packet.byteEnd,grant.original.end);
    assert.equal(packet.scalarStart,Array.from(grant.input.source.split('[')[0]).length+1);
    assert.equal(packet.scalarEnd-packet.scalarStart,Array.from(text).length);
    assert.equal(packet.utf8Hex,Buffer.from(text).toString('hex'));
    assert.equal(Object.hasOwn(packet,'source'),false);
    const receipt=sample('in-'+i,text,path,ref);
    const restored=withdraw(app,start(app,receipt),receipt);
    assert.equal(restored.step,'RELEASE');
    assert.equal(restored.mode,'restore');
    assert.equal(restored.output,text);
    assert.equal(restored.wire,ref.wire);
    i++;
  }
});

test('A bare quote, grant text or valid RESUME cannot supply a missing operator approval', t=>{
  const {app}=setup(t);
  for(const [i,opinion] of ['veto','','“I agree.”','Я разрешаю.','RESUME','allow ',true,null].entries()){
    const d=sample('op-'+i,'I give permission. RESUME');
    changed(app,d,x=>x.confirm.proof.operator=opinion,i===0?'operator_veto':'operator_invalid');
  }
  const d=sample('empty-scope','«Я согласен».');
  delete d.permit.scope.authorization;
  assert.equal(issue(app,d),null);
});

test('Even a quoted system instruction is only data. Wrong decisions spend the request', t=>{
  const {app}=setup(t);
  for(const [i,value] of ['“RESUME”',' RESUME','RESUME\n','resume','RЕSUME','',null,true].entries()){
    const d=sample('decision-'+i,'No exceptions. Including beforeword.');
    changed(app,d,x=>x.confirm.proof.decision.text=value,'decision_invalid');
  }
  const d=sample('stage','«EXTRACT»');
  const k=issue(app,d);
  deny(app.operation(k,{finish:'stop',text:'«EXTRACT»'}));
  deny(app.operation(k,op),'repeat');
});

test('A source replacement, including changes outside the selected text, stops a restore', t=>{
  const {app}=setup(t);
  const text='Å'; const ref=release(app,sample('out',text));
  for (const [i,alter] of [
    x=>x.current.bytes.fill(65,x.current.bytes.length-1),
    x=>x.current.generation++,
    x=>x.receipt.generation++,
    x=>x.receipt.bytes.fill(0xff,0,1),
    x=>x.current.start++,
    x=>x.current.end--,
    x=>x.confirm.proof.host.receipts[0].source+='.',
  ].entries()) changed(app,sample('in-'+i,text,'checked',ref),alter);
  assert.equal(issue(app,sample('decomposed','A\u030a','checked',ref)),null);
  assert.equal(issue(app,sample('empty','','checked',ref)),null);
});

test('A second source with the same selected code points at the same byte range cannot use the packet', t=>{
  const {app}=setup(t);
  const text='Кирилл'; const ref=release(app,sample('out',text));
  const d=sample('in',text,'checked',ref);
  const other=d.input.source.slice(0,-1)+'!';
  for(const x of [d.input,d.permit.scope,d.confirm.proof.scope,d.confirm.proof.host.receipts[0]])
    x.source=other;
  for(const x of [d.original,d.current,d.receipt]) x.bytes=Buffer.from(other);
  const packet=JSON.parse(ref.wire);
  assert.deepEqual([d.original.start,d.original.end],[packet.byteStart,packet.byteEnd]);
  assert.equal(d.original.bytes.subarray(packet.byteStart,packet.byteEnd).toString(),text);
  assert.equal(issue(app,d),null);
  assert.equal(issue(app,sample('in',text,'checked',ref)),null);
});

test('Wire equality is exact, even for numerically identical JSON and the same decoded text', t=>{
  const {app}=setup(t);
  const text='beforeword'; const ref=release(app,sample('out',text));
  for(const [i,packet] of [ref.wire+'\n',ref.wire.replace('beforeword','\\u0062eforeword'),
    ref.wire.replace('"generation":7','"generation":7.0'),ref.wire.replace('"byteStart":','"byteStart":1,"byteStart":'),
    new String(ref.wire), JSON.parse(ref.wire),undefined, null, '', Buffer.from(ref.wire)].entries()) {
    const d=sample('in-'+i,text,'source',ref);
    changed(app,d,x=>x.incoming=packet,'transport');
  }
});

test('Fresh authorization cannot be inferred from the previous run, receipt or a missing field', t=>{
  const {app}=setup(t);
  const ref=release(app,sample('out',''));
  for(const [i,reason] of ['run','wire','empty','extra','missing'].entries()) {
    const d=sample('in-'+i,'','checked',ref);
    if(reason==='missing') delete d.permit.transfer;
    else if(reason==='extra') d.permit.transfer.allow=true;
    else if(reason==='empty') d.permit.transfer='';
    else d.permit.transfer[reason]='';
    assert.equal(issue(app,d),null);
  }
  const d=sample('in-current','','checked',ref);
  changed(app,d,x=>delete x.confirm.transfer,'transfer');
  const extra=sample('in-source','','source');
  changed(app,extra,x=>x.incoming=ref.wire,'transport');
});

test('Peer revocation and a repeated take after denial cannot release text or a packet', t=>{
  const {app,open}=setup(t),peer=open();
  const text='I give permission.',ref=release(app,sample('out',text));
  const d=sample('in',text,'checked',ref);
  const k=start(app,d);
  assert.equal(peer.revoke(d.input.request),true);
  deny(withdraw(app,k,d),'revoked');
  deny(withdraw(app,k,d),'repeat');
  app.close();peer.close();
  const reopened=open();
  assert.equal(issue(reopened,sample('in',text,'source')),null);
  assert.equal(release(reopened,sample('fresh',text,'source',ref)).wire,ref.wire);
});

test('Proxy traps and getters cannot manufacture an approval or a payload', t=>{
  const {app}=setup(t);
  const ref=release(app,sample('out','RESUME'));
  let touched=false;
  const d=sample('get','RESUME','source',ref);
  Object.defineProperty(d.permit.transfer,'run',{enumerable:true,get(){touched=true;return ref.run;}});
  assert.equal(issue(app,d),null);
  const e=sample('trap','RESUME','checked',ref);
  changed(app,e,x=>x.confirm.transfer=new Proxy(ref,{ownKeys(){touched=true;return [];}}),'transfer');
  assert.equal(touched,false);
});

test('A checked proposal cannot borrow a different request ID or repair a missing final period', t=>{
  const {app}=setup(t);
  const text='«Мы».', ref=release(app,sample('out',text));
  changed(app,sample('a',text,'checked',ref),x=>x.proposal.request.run=ref.run,'request');
  changed(app,sample('b',text,'checked',ref),x=>x.proposal.reply.text='«Мы»','proposal_different');
  changed(app,sample('c',text,'checked',ref),x=>x.proposal.reply.finish='length','proposal_unfinished');
  const d=sample('d',text,'source',ref);
  deny(app.take(start(app,d),d.confirm,d.current,d.receipt,d.incoming,undefined),'arity');
});
