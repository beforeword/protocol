// Kirill Shebetov · beforeword.xyz · choose a single draft origin before issue.
import {types} from "node:util";
import {openDurableHost} from "../durable/index.mjs";
export {initializeLedger} from "../durable/index.mjs";

const freeze=Object.freeze;
const halt=reason=>freeze({step:"HALT",output:null,reason});
const draft=freeze({step:"DRAFT"});
const decision=freeze({step:"DECISION"});

function evidence(value) {
  if (!value || typeof value!=="object" || types.isProxy(value) ||
      ![Object.prototype,null].includes(Object.getPrototypeOf(value)) ||
      Reflect.ownKeys(value).length!==4) return null;
  const data=Object.create(null);
  for (const key of ["operator","host","decision","source"]) {
    const field=Object.getOwnPropertyDescriptor(value,key);
    if (!field?.enumerable || !Object.hasOwn(field,"value")) return null;
    data[key]=field.value;
  }
  return data;
}

export function openLiteralHost(file,mode) {
  if (arguments.length!==2 || (mode!=="free" && mode!=="local"))
    throw new TypeError("Select free or local before issuing a request");
  const app=openDurableHost(file);
  const active=new WeakMap(), spent=new WeakSet();

  function begin(input,authorization) {
    const grant=arguments.length===2 ? authorization : null;
    const ticket=app.issue(input,"model-bound-once",grant);
    if (!ticket) return null;
    const started=app.start(ticket);
    if (started.step!=="OPERATION") return null;
    const handle=freeze(Object.create(null));
    // The host has validated exactly one ordered pair of ASCII delimiters.
    // Select before the first model turn. Keep the result private until take.
    const source=started.context.source;
    const literal=mode==="local" ? source.slice(source.indexOf("[")+1,source.indexOf("]")) : null;
    active.set(handle,{ticket,source,literal,phase:"operation"});
    return handle;
  }

  function step(handle,method,value,arity) {
    const state=active.get(handle);
    if (!state) return halt(spent.has(handle) ? "repeat" : "ticket");
    active.delete(handle);
    const {ticket,source}=state;
    function next(phase,result) {
      state.phase=phase;
      active.set(handle,state);
      return result;
    }
    try {
      if (arity!==2) return halt("input");
      if (state.phase!==method) return halt("stage");
      if (method==="operation") {
        const result=app.operation(ticket,value);
        if (result.step!=="DRAFT") return result;
        if (mode==="free") return next("draft",draft);
        // The bound host has already checked the unique ordered ASCII pair.
        // This private envelope marks completion of the local slice only.
        // No provider draft is requested or substituted in this mode.
        const text=state.literal;
        const prepared=app.draft(ticket,{text,finish:"stop"});
        return prepared.step==="DECISION" ? next("take",decision) : prepared;
      }
      if (method==="draft") {
        const result=app.draft(ticket,value);
        return result.step==="DECISION" ? next("take",decision) : result;
      }
      const current=evidence(value);
      if (!current) return halt("input");
      if (current.source!==source) return halt("source");
      return app.take(ticket,{
        operator:current.operator,host:current.host,decision:current.decision
      });
    } catch { return halt("storage"); }
    finally {
      if (!active.has(handle)) {
        spent.add(handle);
        app.cancel(ticket);
      }
    }
  }

  function cancel(handle) {
    const state=active.get(handle);
    if (!state) return false;
    active.delete(handle);
    spent.add(handle);
    return app.cancel(state.ticket) && arguments.length===1;
  }

  return freeze({
    mode,begin,
    operation(ticket,reply) { return step(ticket,"operation",reply,arguments.length); },
    draft(ticket,reply) { return step(ticket,"draft",reply,arguments.length); },
    take(ticket,proof) { return step(ticket,"take",proof,arguments.length); },
    cancel,revoke:app.revoke,close:app.close
  });
}
