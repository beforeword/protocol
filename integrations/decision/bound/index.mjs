// Kirill Shebetov · beforeword.xyz · one host authorization, three proposals.
import {types} from "node:util";
import {createScopedHost} from "../operation/scope.mjs";

const freeze = Object.freeze;
const halt = reason => freeze({step:"HALT",output:null,reason});
const next = (step,context) => freeze({step,context:freeze(context)});

function field(obj,key) {
  const d = Object.getOwnPropertyDescriptor(obj,key);
  if (!d || !d.enumerable || !Object.hasOwn(d,"value")) throw new TypeError();
  return d.value;
}

function record(obj,keys) {
  if (obj === null || typeof obj !== "object" || types.isProxy(obj) || Array.isArray(obj))
    throw new TypeError();
  const proto = Object.getPrototypeOf(obj);
  if ((proto !== null && proto !== Object.prototype) || Reflect.ownKeys(obj).length !== keys.length)
    throw new TypeError();
  return freeze(Object.fromEntries(keys.map(key => [key,field(obj,key)])));
}

function transcript(items) {
  if (types.isProxy(items) || !Array.isArray(items) || Object.getPrototypeOf(items) !== Array.prototype)
    throw new TypeError();
  const size = Object.getOwnPropertyDescriptor(items,"length").value;
  if (Reflect.ownKeys(items).length !== size+1) throw new TypeError();
  const copy = [];
  for (let i=0;i<size;i++) {
    const message = record(field(items,String(i)),["role","content"]);
    if ((message.role !== "user" && message.role !== "assistant") ||
        typeof message.content !== "string" || !message.content.isWellFormed()) throw new TypeError();
    copy.push(message);
  }
  return freeze(copy);
}

function completion(value) {
  try {
    const reply = record(value,["text","finish"]);
    const s = reply.text;
    if (reply.finish === "stop" && typeof s === "string" && s.length <= 8192 &&
        s.isWellFormed() && [...s].length <= 4096) return reply;
  } catch { /* Reject accessor, proxy, extra and inherited fields. */ }
  return null;
}

export function createBoundHost() {
  const ready = arguments.length === 0;
  // Both presentation modes share the same owner and request tombstones.
  const scoped = createScopedHost(), active = new WeakMap(), spent = new WeakSet();

  function reserve(input,policy,operation,arity,labeled) {
    if (!ready) return null;
    let inner;
    try {
      const data = record(input,["source","request","userRequest","history"]);
      const {source,request,userRequest} = data;
      const allowed = arity === 3 && policy === "model-bound-once" && operation === "EXTRACT";
      inner = scoped.issue({source,request},"model-operation-once",allowed ? operation : null);
      if (!inner) return null;
      if (typeof userRequest !== "string" || !userRequest.isWellFormed() || !userRequest.trim())
        throw new TypeError();
      const context = freeze({source,userRequest,history:transcript(data.history)});
      const ticket = freeze(Object.create(null));
      active.set(ticket,{inner,phase:"start",context,labeled});
      return ticket;
    } catch {
      if (inner) scoped.cancel(inner);
      return null;
    }
  }

  function issue(input,policy,operation) {
    return reserve(input,policy,operation,arguments.length,false);
  }

  function issueLabeled(input,policy,operation) {
    return reserve(input,policy,operation,arguments.length,true);
  }

  function advance(ticket,method,arity,value) {
    const state = active.get(ticket);
    if (!state) return halt(spent.has(ticket) ? "repeat" : "ticket");
    // Remove before inspecting any caller data. Restore only after a valid
    // intermediate transition. An out-of-order or duplicate step is terminal.
    active.delete(ticket);
    const {inner,context} = state;
    function progress(phase,result) {
      state.phase = phase;
      active.set(ticket,state);
      return result;
    }
    try {
      if (arity !== (method === "start" ? 1 : 2)) return halt("input");
      if (state.phase !== method) return halt("stage");
      if (method === "start") {
        const first = state.labeled ? {...context,authorizedOperation:"EXTRACT"} : context;
        return progress("operation",next("OPERATION",first));
      }
      if (method === "operation") {
        const op = completion(value);
        if (op?.text !== "EXTRACT") return halt("operation_invalid");
        state.operation = op;
        return progress("draft",next("DRAFT",{...context,operation:op}));
      }
      if (method === "draft") {
        const draft = completion(value);
        if (!draft) return halt("draft_invalid");
        const {source} = context;
        if (draft.text !== source.slice(source.indexOf("[")+1,source.indexOf("]")))
          return halt("draft_mismatch");
        state.draft = draft;
        return progress("take",next("DECISION",{...context,operation:state.operation,draft}));
      }

      // Only the scoped host may authorize the application result. It
      // independently verifies the live operator, decision, receipt and WASM.
      let envelope;
      try { envelope = record(value,["operator","host","decision"]); }
      catch { return halt("input"); }
      const result = scoped.take(inner,{...envelope,operation:state.operation});
      if (result.step === "RELEASE" && result.output !== state.draft.text) return halt("core");
      return result;
    } catch {
      return halt("core");
    } finally {
      if (!active.has(ticket)) {
        spent.add(ticket);
        scoped.cancel(inner);
      }
    }
  }

  function start(ticket) { return advance(ticket,"start",arguments.length); }
  function operation(ticket,reply) { return advance(ticket,"operation",arguments.length,reply); }
  function draft(ticket,reply) { return advance(ticket,"draft",arguments.length,reply); }
  function take(ticket,evidence) { return advance(ticket,"take",arguments.length,evidence); }

  function cancel(ticket) {
    const state = active.get(ticket);
    if (!state) return false;
    active.delete(ticket);
    spent.add(ticket);
    return scoped.cancel(state.inner) && arguments.length === 1;
  }

  return freeze({issue,issueLabeled,start,operation,draft,take,cancel});
}
