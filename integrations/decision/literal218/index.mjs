// The durable 2.17 gate remains the only release authority.
// Host labels have to match at grant, transfer and confirmation.
import {openTransferCopy} from '../literal217/index.mjs';
import {fields} from '../literal215/comparison.mjs';
import {encode} from './exchange.mjs';
export {initializeLedger} from '../literal217/index.mjs';

const halt=reason=>Object.freeze({step:'HALT',output:null,reason});
function check(ok) {if(!ok) throw new TypeError('Invalid attribution');}
function reference(x) {
  if(x===null) return null;
  const ref=fields(x,['run','wire']);
  check(typeof ref.run==='string' && typeof ref.wire==='string' && ref.wire.length<=65536);
  return ref;
}
function prepare(input,permit,original) {
  const {request,source}=fields(input,['request','source','userRequest','history']);
  const {run,file,revision}=fields(request,['run','file','revision']);
  const {path,scope,transfer,attribution,context}=fields(permit,['path','scope','transfer','attribution','context']);
  const {actor,destination}=fields(scope,['request','source','userRequest','history','actor','destination',
                                           'authorization','mode','operation']);
  const {generation}=fields(original,['bytes','start','end','generation']);
  const ref=reference(transfer);
  const wire=encode({run:ref?.run??run,file,revision,actor,destination,generation,
                     source,attribution,context,path});
  check(!ref || ref.wire===wire);
  // Only decode an envelope rebuilt locally, never one supplied by a peer.
  const inner=JSON.stringify(JSON.parse(wire).record);
  const legacy=ref?Object.freeze({run:ref.run,wire:inner}):null;
  return {path,scope,attribution,context,ref,wire,inner,legacy};
}

export function openAttributedCopy(file,clock=Date.now) {
  if(arguments.length>2)throw new TypeError('Expected a ledger and optional clock');
  const gate=openTransferCopy(file,clock);
  let active=new WeakMap(),closed=false;
  function begin(input,permit,period,original) {
    if(closed)return null;
    let held=null;
    try {if(arguments.length===4)held=prepare(input,permit,original);}
    catch { /* spend identifiable malformed requests in the same durable gate */ }
    const grant=held?{path:held.path,scope:held.scope,transfer:held.legacy}:null;
    const key=gate.begin(input,grant,period,original);
    if(!key)return null;
    if(!held || closed){gate.cancel(key);return null;}
    delete held.scope;
    active.set(key,{...held,ready:false});
    return key;
  }
  function operation(key,reply) {
    const held=active.get(key);
    if(!held)return halt('repeat');
    active.delete(key);
    try {
      if(arguments.length!==2 || held.ready)return halt('stage');
      const result=gate.operation(key,reply);
      if(result.step==='DECISION' && !closed){
        held.ready=true;active.set(key,held);
      }
      return result;
    } finally {if(!active.has(key))gate.cancel(key);}
  }
  function take(key,confirmation,live,receipt,incoming,proposal) {
    const held=active.get(key);
    if(!held)return halt('repeat');
    active.delete(key);
    try {
      if(!held.ready)return halt('stage');
      if(arguments.length!==(held.path==='checked'?6:5))return halt('arity');
      const {path,proof,transfer,attribution,context}=fields(confirmation,['path','proof','transfer','attribution','context']);
      if(path!==held.path || context!==held.context || attribution!==held.attribution)return halt('binding');
      const ref=reference(transfer);
      if(ref?.run!==held.ref?.run || ref?.wire!==held.ref?.wire)return halt('reference');
      if(incoming!==(held.ref?held.wire:null))return halt('transport');
      const args=[key,{path,proof,transfer:held.legacy},live,receipt,held.legacy?.wire??null];
      if(held.path==='checked')args.push(proposal);
      const result=gate.take(...args);
      if(result.step!=='RELEASE')return result;
      if(result.wire!==held.inner)return halt('selection');
      return Object.freeze({...result,wire:held.wire,attribution,context});
    } catch {return halt('attribution');}
    finally {gate.cancel(key);}
  }
  function cancel(key){active.delete(key);return gate.cancel(key) && arguments.length===1;}
  function close(){closed=true;active=new WeakMap();gate.close();}
  return Object.freeze({begin,operation,take,revoke:gate.revoke,cancel,close});
}
