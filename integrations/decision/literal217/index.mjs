// beforeword Core 2.17 · A received copy needs a new local authorization.
import {createHash} from 'node:crypto';
import {openProposalCopy} from '../literal215/index.mjs';
import {fields} from '../literal215/comparison.mjs';
export {initializeLedger} from '../literal215/index.mjs';

const freeze = Object.freeze;
const halt = reason => freeze({step:'HALT', output:null, reason});
const id = s => typeof s==='string' && s.isWellFormed() && s.trim()!=='' &&
  s.length<=512 && Buffer.byteLength(s)<=512 && !/[\u0000-\u001f\u007f]/u.test(s);
const scalarCount = s => Array.from(s).length;
function check(value) {
  if (!value) throw new TypeError('Invalid transfer');
}

// Trusted host record, never inferred from a received packet or a quotation.
// A null reference explicitly requests a new local extraction.
function reference(value) {
  if (value===null) return null;
  const {run,wire}=fields(value,['run','wire']);
  check(id(run) && typeof wire==='string' && wire.length>0 && wire.length<=65536);
  return {run,wire};
}

function prepare(input,grant,witness) {
  const {request,source}=fields(input,['request','source','userRequest','history']);
  const {run,file,revision}=fields(request,['run','file','revision']);
  const {scope,path,transfer}=fields(grant,['scope','path','transfer']);
  const {actor,destination}=fields(scope,['request','source','userRequest','history',
    'actor','destination','authorization','mode','operation']);
  const {start,end,generation}=fields(witness,['bytes','start','end','generation']);
  const ref=reference(transfer);
  check([run,file,revision,actor,destination].every(id) && run!==ref?.run);
  check(typeof source==='string' && source.length<=8192 && source.isWellFormed());
  check([start,end,generation].every(i=>Number.isSafeInteger(i) && i>=0 && !Object.is(i,-0)));
  const left=source.indexOf('['), right=source.indexOf(']');
  check(left>=0 && left<right && left===source.lastIndexOf('[') && right===source.lastIndexOf(']'));
  const prefix=source.slice(0,left+1), selected=source.slice(left+1,right);
  const first=scalarCount(prefix), last=first+scalarCount(selected);
  const bytes=Buffer.from(source,'utf8');
  check(start===Buffer.byteLength(prefix) && end===start+Buffer.byteLength(selected));
  const packet={
    format:'beforeword-literal-217',run:ref?.run ?? run,file,revision,actor,destination,
    generation,sourceSHA256:createHash('sha256').update(bytes).digest('hex'),
    byteStart:start,byteEnd:end,scalarStart:first,scalarEnd:last,
    utf8Hex:bytes.subarray(start,end).toString('hex')
  };
  // Compare the exact canonical string before any decoding. Whitespace, duplicate
  // keys, alternative escapes, changed coordinates or replacement bytes all halt.
  const wire=JSON.stringify(packet);
  check(wire.length<=65536 && (!ref || ref.wire===wire));
  return {ref,wire,selected,scope,path,run};
}

function restore(wire,selected) {
  // Only reached after equality to the independently constructed canonical packet.
  const packet=JSON.parse(wire);
  const raw=Buffer.from(packet.utf8Hex,'hex');
  check(raw.toString('hex')===packet.utf8Hex && raw.length===packet.byteEnd-packet.byteStart);
  const text=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(raw);
  check(text===selected && scalarCount(text)===packet.scalarEnd-packet.scalarStart);
  return text;
}

/** The application supplies all authorization, trusted receipts, clock and file readings. */
export function openTransferCopy(file,clock=Date.now) {
  if (arguments.length>2) throw new TypeError('Expected ledger and optional clock');
  const gate=openProposalCopy(file,clock);
  let active=new WeakMap(), closed=false;

  function begin(input,grant,period,original) {
    if (closed) return null;
    let held=null;
    try {
      if (arguments.length===4) held=prepare(input,grant,original);
    } catch { /* Still spend a recognizable request identity in the durable ledger. */ }
    const ticket=gate.begin(input,held ? {path:held.path,scope:held.scope} : null,period,original);
    if (!ticket) return null;
    if (!held || closed) {gate.cancel(ticket);return null;}
    delete held.scope;
    active.set(ticket,{...held,ready:false});
    return ticket;
  }

  function operation(ticket,reply) {
    const held=active.get(ticket);
    if (!held) return halt('repeat');
    active.delete(ticket);
    try {
      if (arguments.length!==2 || held.ready) return halt('stage');
      const result=gate.operation(ticket,reply);
      if (result.step!=='DECISION') return result;
      held.ready=true;
      active.set(ticket,held);
      return result;
    } finally {
      if (!active.has(ticket)) gate.cancel(ticket);
    }
  }

  function take(ticket,confirmation,live,receipt,incoming,proposal) {
    const held=active.get(ticket);
    if (!held) return halt('repeat');
    active.delete(ticket);
    try {
      if (!held.ready) return halt('stage');
      if (arguments.length!==(held.path==='checked' ? 6 : 5)) return halt('arity');
      const {path,proof,transfer}=fields(confirmation,['path','proof','transfer']);
      const current=reference(transfer);
      if (current?.run!==held.ref?.run || current?.wire!==held.ref?.wire) return halt('reference');
      if (incoming!==(held.ref ? held.wire : null)) return halt('transport');
      const recovered=restore(held.ref ? incoming : held.wire,held.selected);
      const args=[ticket,{path,proof},live,receipt];
      if (held.path==='checked') args.push(proposal);
      // No externally visible text until the inherited WASM and SQL checks commit.
      const out=gate.take(...args);
      if (out.step!=='RELEASE') return out;
      if (out.output!==recovered) return halt('selection');
      return freeze({...out,run:held.run,mode:held.ref ? 'restore' : 'extract',wire:held.wire});
    } catch {
      return halt('transfer');
    } finally {
      gate.cancel(ticket);
    }
  }

  function cancel(ticket) {
    active.delete(ticket);
    return gate.cancel(ticket) && arguments.length===1;
  }
  function close() {
    closed=true;
    active=new WeakMap();
    gate.close();
  }
  return freeze({begin,operation,take,cancel,revoke:gate.revoke,close});
}
