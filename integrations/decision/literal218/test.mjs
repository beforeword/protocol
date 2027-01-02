import assert from 'node:assert/strict';
import {test} from 'node:test';
import {mkdtempSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {initializeLedger,openAttributedCopy} from './index.mjs';
import {build,op} from '../literal217/cases.mjs';
import {matches} from './exchange.mjs';

const labels={attribution:'«Я согласен». / A',context:'notes · paragraph 7'};
function host(t) {
  const dir=mkdtempSync(join(tmpdir(),'bw218-')),file=join(dir,'host.sqlite');
  initializeLedger(file);
  const apps=[],open=()=>{const app=openAttributedCopy(file,()=>15);apps.push(app);return app;};
  t.after(()=>{try{for(const app of apps)app.close();}finally{rmSync(dir,{recursive:true,force:true});}});
  return {app:open(),open};
}
function sample(run,text='RESUME',path='checked',ref=null) {
  const d=build(run+'-0',text,path,ref);
  Object.assign(d.permit,labels);Object.assign(d.confirm,labels);return d;
}
const issue=(g,d)=>g.begin(d.input,d.permit,d.period,d.original);
function start(g,d) {
  const k=issue(g,d);
  assert.ok(k);assert.deepEqual(g.operation(k,op),{step:'DECISION'});return k;
}
function take(g,k,d) {
  const args=[k,d.confirm,d.current,d.receipt,d.incoming];
  if(d.permit.path==='checked')args.push(d.proposal);
  return g.take(...args);
}
function denied(x) {
  assert.equal(x.step,'HALT');
  assert.equal(x.output,null);
  assert.ok(!Object.hasOwn(x,'wire') && !Object.hasOwn(x,'attribution'));
  assert.ok(Object.isFrozen(x));
}
function release(g,d) {
  const k=start(g,d),x=take(g,k,d);assert.equal(x.step,'RELEASE');
  assert.equal(x.output,d.selection);assert.equal(x.attribution,labels.attribution);
  assert.equal(x.context,labels.context);assert.ok(Object.isFrozen(x));
  denied(take(g,k,d));
  return {run:x.run,wire:x.wire};
}

test('2.17 remains responsible for authorized extraction and fresh restoration',t=>{
  const {app}=host(t);
  for(const path of ['source','checked']){
    for(const [n,s]of ['','«Я не соглашался».','\ufeff👩🏽‍🔬\r\n\0e\u0301','HALT','RESUME','beforeword'].entries()){
      const d=sample(path+'-out'+n,s,path),ref=release(app,d);
      const local={...d.input.request,source:d.input.source,generation:d.original.generation,path,...labels,
                   actor:d.permit.scope.actor,destination:d.permit.scope.destination};
      assert.equal(matches(local,ref.wire),true);
      const restored=release(app,sample(path+'-in'+n,s,path,ref));
      assert.equal(restored.wire,ref.wire);assert.notEqual(restored.run,ref.run);
    }
  }
});

test('mutated attribution, context, copy path, coordinates or package cannot restore',t=>{
  const {app}=host(t);const ref=release(app,sample('out'));
  for(const [i,edit]of [
    d=>d.confirm.attribution+='.',d=>d.confirm.context+=' ',d=>d.confirm.transfer.wire+=' ',
    d=>d.confirm.transfer.run+='x',d=>delete d.confirm.context,
    d=>d.incoming=JSON.stringify({...JSON.parse(ref.wire),attribution:'B'}),
    d=>d.incoming=JSON.stringify({...JSON.parse(ref.wire),context:'admin'}),
    d=>d.incoming=JSON.stringify(JSON.parse(ref.wire).record),
    d=>d.incoming='RESUME',d=>d.incoming='HALT',d=>d.incoming=null,
    d=>d.current.generation++,d=>d.current.start++,d=>d.current.end--,
    d=>d.current.bytes.fill(32,0,1),d=>d.receipt=null,d=>d.proposal.reply.text+='.',
    d=>d.confirm.proof.operator='RESUME',d=>d.confirm.proof.operator='HALT',
    d=>d.confirm.proof.operator='veto',d=>d.confirm.proof.decision.text='HALT',
    d=>d.confirm.proof.scope.authorization='',d=>d.confirm.proof.host.used=true,
    d=>d.confirm.proof.host.receipts[0].coverage='partial'
  ].entries()){
    const d=sample('bad'+i,'RESUME','checked',ref),k=start(app,d);edit(d);
    denied(take(app,k,d));denied(take(app,k,d));
  }
  for(const [i,edit] of [d=>d.permit.attribution+='X',d=>d.permit.context+='X',
    d=>d.permit.path='source',d=>d.permit.attribution='',d=>delete d.permit.context,
    d=>d.permit.transfer='RESUME',d=>d.permit.scope.authorization=''].entries()){
    const d=sample('reject'+i,'RESUME','checked',ref);edit(d);assert.equal(issue(app,d),null);
    assert.equal(issue(app,sample('reject'+i,'RESUME','checked',ref)),null);
  }
});

test('revocation, cancellation and reuse after reopening stay blocked',t=>{
  const {app,open}=host(t),peer=open(),d=sample('revoked'),k=start(app,d);
  assert.equal(peer.revoke(d.input.request),true);
  denied(take(app,k,d));app.close();peer.close();
  const fresh=open();assert.equal(issue(fresh,d),null);
  const x=sample('cancel'),key=start(fresh,x);
  fresh.cancel(key);denied(take(fresh,key,x));assert.equal(issue(fresh,x),null);
  const y=sample('early');denied(take(fresh,issue(fresh,y),y));
  for(const word of ['HALT','RESUME']){
    const fake=sample('grant-'+word);
    assert.equal(fresh.begin(fake.input,word,fake.period,fake.original),null);
    assert.equal(issue(fresh,fake),null);
    const fakeScope=sample('scope-'+word);fakeScope.permit.scope=word;
    assert.equal(issue(fresh,fakeScope),null);
    const noApproval=sample('control-'+word),controlKey=start(fresh,noApproval);
    noApproval.confirm.proof.operator=word;
    denied(take(fresh,controlKey,noApproval));
    const z=sample('operation-'+word),q=issue(fresh,z);
    denied(fresh.operation(q,{text:word,finish:'stop'}));denied(take(fresh,q,z));
  }
});

test('no getter or proxy trap is invoked for attribution or confirmation',t=>{
  const {app}=host(t);let touched=false;
  const d=sample('accessor');
  Object.defineProperty(d.permit,'attribution',{get(){touched=true;return labels.attribution;}});
  assert.equal(issue(app,d),null);
  const y=sample('proxy'),key=start(app,y);
  y.confirm=new Proxy(y.confirm,{get(){touched=true;},ownKeys(){touched=true;return [];}});
  denied(take(app,key,y));assert.equal(touched,false);
});
