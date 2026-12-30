// Kirill Shebetov · beforeword.xyz
// Application-owned lifetime and veto. The model never supplies the clock or grant.
import {openScopedCopy} from "../literal212/index.mjs";
import {types} from "node:util";
export {initializeLedger} from "../literal212/index.mjs";

const stopped = reason => Object.freeze({step:"HALT",output:null,reason});
const time = n => Number.isSafeInteger(n) && n >= 0;
function lifetime(record) {
  if (!record || typeof record!=="object" || types.isProxy(record) ||
      ![null,Object.prototype].includes(Object.getPrototypeOf(record)) ||
      Reflect.ownKeys(record).length!==2) return null;
  const [from,until]=["from","until"].map(key=>Object.getOwnPropertyDescriptor(record,key)?.value);
  return time(from) && time(until) && from<until ? {from,until} : null;
}
export function openTimedCopy(file,clock=Date.now) {
  if (typeof clock!=="function") throw new TypeError("clock");
  const app=openScopedCopy(file,"local");
  let live=new WeakMap(), last=-1, closed=false;
  function current(period) {
    try {
      const now=clock();
      if (!time(now) || now<last) return false;
      last=now;
      return !!period && period.from<=now && now<period.until;
    } catch { return false; }
  }
  function begin(input,grant,period) {
    if(closed) return null;
    const lease=arguments.length===3 ? lifetime(period) : null;
    const ticket=app.begin(input,grant);
    if (!ticket) return null;
    if(!current(lease)){app.cancel(ticket);return null;}
    live.set(ticket,lease);
    return ticket;
  }
  function take(ticket,proof) {
    const lease=live.get(ticket);
    if (!lease) return stopped("repeat");
    live.delete(ticket);
    if (arguments.length!==2 || !current(lease)) {
      app.cancel(ticket);return stopped("lifetime");
    }
    return app.take(ticket,proof);
  }
  return Object.freeze({begin,take,operation:app.operation,
    cancel(ticket){live.delete(ticket);return app.cancel(ticket);},
    revoke:app.revoke,close(){closed=true;live=new WeakMap();app.close();}});
}
