// Kirill Shebetov · beforeword.xyz · host-only API. Never expose this module through MCP.
import {types} from "node:util";
import {openDurableHost} from "../durable/index.mjs";
import {failures} from "../bound/failures.mjs";
import {inspectCopy} from "./inspect.mjs";

const halt = Object.freeze({step:"HALT",output:null});
const freeze = Object.freeze;

// Accept one complete text choice. Reject accessors and extensions on the decision path.
function record(value, keys) {
  if (value===null || typeof value!=="object" || types.isProxy(value) ||
      ![Object.prototype,null].includes(Object.getPrototypeOf(value))) throw new TypeError();
  const out = Object.create(null);
  for (const key of Reflect.ownKeys(value)) {
    if (!keys.includes(key)) throw new TypeError();
    const d = Object.getOwnPropertyDescriptor(value,key);
    if (!d.enumerable || !Object.hasOwn(d,"value")) throw new TypeError();
    out[key]=d.value;
  }
  return out;
}

function completion(raw) {
  const response = record(raw,["choices","model","created","id","object","usage","system_fingerprint","service_tier","timings"]);
  const rows = response.choices;
  if (Object.hasOwn(response,"object") && response.object!=="chat.completion") throw new TypeError();
  if (types.isProxy(rows) || !Array.isArray(rows) || Object.getPrototypeOf(rows)!==Array.prototype ||
      rows.length!==1 || Reflect.ownKeys(rows).length!==2) throw new TypeError();
  const entry = Object.getOwnPropertyDescriptor(rows,"0");
  if (!entry?.enumerable || !Object.hasOwn(entry,"value")) throw new TypeError();
  const choice = record(entry.value,["index","message","finish_reason","logprobs"]);
  const message = record(choice.message,["content","role","refusal","tool_calls","function_call"]);
  const text = message.content;
  if (choice.index!==0 || choice.finish_reason!=="stop" || message.role!=="assistant" ||
      message.refusal!=null || message.tool_calls!=null || message.function_call!=null ||
      typeof text!=="string" || text.length>8192 || !text.isWellFormed() || [...text].length>4096) throw new TypeError();
  return freeze({text,finish:"stop"});
}

// The trusted application constructs the request, grant and evidence callbacks.
// The completion adapter sees no database, ticket, request identity or receipt.
export function openLocalGateway(file,{authorize,evidence}) {
  if (typeof authorize!=="function" || typeof evidence!=="function") throw new TypeError("Expected host callbacks");
  const db = openDurableHost(file);
  async function copy(input, complete, signal) {
    let ticket;
    try {
      // Hold one immutable snapshot while waiting for the provider.
      const original = record(input,["request","source","userRequest"]);
      const request = freeze({...record(original.request,["run","file","revision"])});
      const source = original.source, userRequest = original.userRequest;
      const context = freeze({request,source,userRequest});
      let granted = false;
      try { granted=authorize(context)==="EXTRACT"; } catch { /* reserve a denial */ }
      ticket = db.issue({...context,history:[]},"model-bound-once",granted?"EXTRACT":null);
      if (!ticket || db.start(ticket).step!=="OPERATION") return halt;
      async function ask(stage, fields) {
        signal?.throwIfAborted();
        let abort;
        try {
          const work = [complete(freeze({stage,...fields}),signal)];
          if (signal) work.push(new Promise((_,reject)=>{
            abort=()=>reject(new Error("Cancelled"));
            if (signal.aborted) abort();
            else signal.addEventListener("abort",abort,{once:true});
          }));
          const raw = await Promise.race(work);
          signal?.throwIfAborted();
          return completion(raw);
        } finally {
          if (abort) signal.removeEventListener("abort",abort);
        }
      }
      const op = await ask("OPERATION",{userRequest});
      signal?.throwIfAborted();
      if (db.operation(ticket,op).step!=="DRAFT") return halt;
      const draft = await ask("DRAFT",{source});
      signal?.throwIfAborted();
      if (db.draft(ticket,draft).step!=="DECISION" || !inspectCopy(source,draft.text).equal) return halt;
      const first = record(evidence(context),["operator","host"]);
      if (first.operator!=="allow") return halt;
      const failed = failures(source,{request,host:first.host});
      if (failed.length) return halt;
      const decision = await ask("DECISION",{failed});
      signal?.throwIfAborted();
      if (decision.text!=="RESUME") return halt;
      // Obtain a fresh operator decision and receipt after the asynchronous call.
      const live = record(evidence(context),["operator","host"]);
      signal?.throwIfAborted();
      const result = db.take(ticket,{operator:live.operator,host:live.host,decision});
      return result.step==="RELEASE" ? result : halt;
    } catch {
      return halt;
    } finally {
      // Failure to finish never makes a reservation reusable. Storage errors fail closed.
      if (ticket) try { db.cancel(ticket); } catch { /* already committed or unavailable */ }
    }
  }
  return freeze({copy,revoke:db.revoke,close:db.close});
}
