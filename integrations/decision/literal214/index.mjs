// Kirill Shebetov · beforeword.xyz · exact source bytes and selection generation.
import {types} from "node:util";
import {openTimedCopy} from "../literal213/index.mjs";
export {initializeLedger} from "../literal213/index.mjs";

const halt = reason => Object.freeze({step:"HALT", output:null, reason});
const integer = n => Number.isSafeInteger(n) && n >= 0;
const typedArray = Object.getPrototypeOf(Uint8Array.prototype);
const read = (proto,key) => Object.getOwnPropertyDescriptor(proto,key).get;
const getBuffer = read(typedArray,"buffer"), getSize = read(typedArray,"byteLength");
const resizable = read(ArrayBuffer.prototype,"resizable");

function plain(x) {
  return !!x && typeof x === "object" && !types.isProxy(x) &&
    [Object.prototype,null].includes(Object.getPrototypeOf(x)) && !Array.isArray(x);
}

function field(x,key) {
  const d = Object.getOwnPropertyDescriptor(x,key);
  if (!d?.enumerable || !Object.hasOwn(d,"value")) throw new TypeError();
  return d.value;
}

// Strict UTF-8 is injective for well-formed input. Preserve U+FEFF, NUL,
// combining marks, CRLF and the exact view boundaries. Never read properties
// through a user getter or retain a mutable buffer after this call.
function snapshot(value) {
  if (!plain(value) || Reflect.ownKeys(value).length !== 4) throw new TypeError();
  const bytes=field(value,"bytes"), start=field(value,"start"), end=field(value,"end");
  const generation=field(value,"generation");
  if (!integer(start) || !integer(end) || !integer(generation) ||
      !types.isUint8Array(bytes) || getSize.call(bytes)>16384) throw new TypeError();
  const buffer=getBuffer.call(bytes);
  if (types.isSharedArrayBuffer(buffer) || resizable.call(buffer)) throw new TypeError();
  const raw=new Uint8Array(bytes);
  if (start<1 || start>end || end>=raw.length || raw.indexOf(0x5b)!==start-1 ||
      raw.indexOf(0x5d)!==end || raw.lastIndexOf(0x5b)!==start-1 ||
      raw.lastIndexOf(0x5d)!==end) throw new TypeError();
  const source=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(raw);
  return Object.freeze({source,start,end,generation});
}

function agrees(held,x) {
  return held.generation===x.generation && held.start===x.start &&
         held.end===x.end && held.source===x.source;
}

/** Only the trusted host supplies grants, readings, receipt and clock. */
export function openByteCopy(file,clock=Date.now) {
  if (arguments.length>2) throw new TypeError("Expected ledger and optional clock");
  const host=openTimedCopy(file,clock);
  let active=new WeakMap(), closed=false;
  function begin(input,grant,period,witness) {
    if (closed) return null;
    let held=null;
    try {
      if (arguments.length===4 && plain(input)) {
        const snap=snapshot(witness);
        if (snap.source===field(input,"source")) held=snap;
      }
    } catch { /* A recognizable request still goes through the durable ledger. */ }
    const ticket=host.begin(input,held ? grant : null,period);
    if (!ticket) return null;
    if (closed || !held) {host.cancel(ticket);return null;}
    active.set(ticket,held);
    return ticket;
  }

  function operation(ticket,reply) {
    if (!active.has(ticket)) return halt("repeat");
    const out=arguments.length===2 ? host.operation(ticket,reply) : host.operation(ticket);
    if (out.step!=="DECISION") {active.delete(ticket);host.cancel(ticket);}
    return out;
  }

  function take(ticket,proof,live,receipt) {
    const held=active.get(ticket);
    if (!held) return halt("repeat");
    active.delete(ticket);
    let reason="witness";
    try {
      if (arguments.length===4) {
        if (!agrees(held,snapshot(live))) reason="live_bytes";
        else if (!agrees(held,snapshot(receipt))) reason="receipt_bytes";
        else reason=null;
      }
    } catch { /* Malformed encodings and incomplete values stop here. */ }
    if (reason) {host.cancel(ticket);return halt(reason);}
    // The independent 2.13 verifier still owns all earlier checks, including
    // time, full receipt, scope, literal extraction, revocation and SQL commit.
    return host.take(ticket,proof);
  }

  return Object.freeze({
    begin,operation,take,
    cancel(ticket) {active.delete(ticket);return host.cancel(ticket) && arguments.length===1;},
    revoke:host.revoke,
    close() {closed=true;active=new WeakMap();host.close();}
  });
}
