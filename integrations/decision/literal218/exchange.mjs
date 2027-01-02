// beforeword 2.18 · local record encoder and exact comparison only. No authorization.
import {createHash} from 'node:crypto';
import {isProxy} from 'node:util/types';

const keys=['run','file','revision','actor','destination','generation','source','attribution','context','path'];
function requireValue(ok) { if(!ok) throw new TypeError('Invalid local record'); }

function plain(input) {
  requireValue(typeof input==='object' && input!==null && !isProxy(input));
  const proto=Object.getPrototypeOf(input);
  requireValue(proto===Object.prototype || proto===null);
  requireValue(Reflect.ownKeys(input).length===keys.length);
  const result=Object.create(null);
  for(const key of keys) {
    const d=Object.getOwnPropertyDescriptor(input,key);
    requireValue(d && d.enumerable && Object.hasOwn(d,'value'));
    result[key]=d.value;
  }
  return result;
}

function label(value) {
  return typeof value==='string' && value.length<=512 && value.isWellFormed() &&
    Buffer.byteLength(value)<=512 && value.trim()!=='' && !/[\u0000-\u001f\u007f]/u.test(value);
}

/** Only encode information the caller already holds. A wire includes the selected bytes. */
export function encode(local) {
  requireValue(arguments.length===1);
  const {run,file,revision,actor,destination,generation,source,attribution,context,path}=plain(local);
  requireValue([run,file,revision,actor,destination,attribution,context].every(label));
  requireValue(path==='source' || path==='checked');
  requireValue(Number.isSafeInteger(generation) && generation>=0 && !Object.is(generation,-0));
  requireValue(typeof source==='string' && source.length<=8192 && source.isWellFormed());
  const scalars=Array.from(source);
  const open=scalars.indexOf('['), close=scalars.indexOf(']');
  requireValue(scalars.length<=4096 && open>=0 && open<close &&
    scalars.lastIndexOf('[')===open && scalars.lastIndexOf(']')===close);
  const scalarStart=open+1, scalarEnd=close;
  const byteStart=Buffer.byteLength(scalars.slice(0,scalarStart).join(''));
  const body=Buffer.from(scalars.slice(scalarStart,scalarEnd).join(''));
  const record={format:'beforeword-literal-217',run,file,revision,actor,destination,generation,
    sourceSHA256:createHash('sha256').update(source,'utf8').digest('hex'),
    byteStart,byteEnd:byteStart+body.length,scalarStart,scalarEnd,utf8Hex:body.toString('hex')};
  return JSON.stringify({format:'beforeword-literal-218',attribution,context,path,record});
}

/** Equality to a locally rebuilt record is never a decision to release a copy. */
export function matches(local,incoming) {
  if(arguments.length!==2 || typeof incoming!=='string' || incoming.length>65536) return false;
  try {return encode(local)===incoming;} catch {return false;}
}
