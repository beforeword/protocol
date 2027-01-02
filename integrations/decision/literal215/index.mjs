// Kirill Shebetov · beforeword.xyz · two explicit local copy contracts.
import {openByteCopy} from "../literal214/index.mjs";
import {compareProposal,fields} from "./comparison.mjs";
export {initializeLedger} from "../literal214/index.mjs";
export {compareProposal} from "./comparison.mjs";

const freeze = Object.freeze;
const halt = reason => freeze({step:"HALT", output:null, reason});
const ids = ["run","file","revision"];
const operationOnly = freeze({step:"DECISION"});

/**
 * begin(input, {path, scope}, period, original)
 * operation(ticket, reply)
 * take(ticket, {path, proof}, live, receipt [, {request, reply}])
 *
 * Path "checked" requires the proposal. Path "source" forbids a proposal.
 * Both release an authorized source selection, never a rewritten reply.
 */
export function openProposalCopy(file,clock=Date.now) {
  if (arguments.length > 2) throw new TypeError("Expected a ledger and optional clock");
  const app = openByteCopy(file,clock);
  let closed = false, active = new WeakMap();

  function begin(input,grant,period,original) {
    if (closed) return null;
    let state = null, scope = null;
    try {
      const permit = fields(grant,["path","scope"]);
      const data = fields(input,["request","source","userRequest","history"]);
      if (arguments.length === 4 && (permit.path === "checked" || permit.path === "source")) {
        state = {path:permit.path, request:fields(data.request,ids), source:data.source, ready:false};
        scope = permit.scope;
      }
    } catch { /* Reserve a recognizable identity on malformed grants too. */ }
    const ticket = app.begin(input,scope,period,original);
    if (!ticket) return null;
    if (closed || !state) { app.cancel(ticket); return null; }
    // Core 2.14 has checked the single ordered ASCII pair and full UTF-8 range.
    const s = state.source;
    state.selection = s.slice(s.indexOf("[")+1,s.indexOf("]"));
    delete state.source;
    active.set(ticket,state);
    return ticket;
  }

  function operation(ticket,reply) {
    const state = active.get(ticket);
    if (!state) return halt("repeat");
    active.delete(ticket);
    try {
      if (arguments.length !== 2 || state.ready) return halt("stage");
      const result = app.operation(ticket,reply);
      if (result.step !== "DECISION") return result;
      state.ready = true;
      active.set(ticket,state);
      return operationOnly;
    } finally {
      if (!active.has(ticket)) app.cancel(ticket);
    }
  }

  function take(ticket,confirmation,live,receipt,proposal) {
    const state = active.get(ticket);
    if (!state) return halt("repeat");
    active.delete(ticket);
    try {
      if (!state.ready) return halt("stage");
      const checked = state.path === "checked";
      if (arguments.length !== (checked ? 5 : 4)) return halt("arity");
      let current;
      try { current = fields(confirmation,["path","proof"]); }
      catch { return halt("confirmation"); }
      if (current.path !== state.path) return halt("path");
      if (checked) {
        let envelope, request;
        try {
          envelope = fields(proposal,["request","reply"]);
          request = fields(envelope.request,ids);
        } catch { return halt("proposal"); }
        if (!ids.every(k => request[k] === state.request[k])) return halt("request");
        const test = compareProposal(state.selection,envelope.reply);
        if (!test.match) return halt("proposal_"+test.reason);
      }
      // The earlier contract independently checks fresh scope, time, receipts,
      // generation, veto, revocation, WASM and the durable commit.
      const result = app.take(ticket,current.proof,live,receipt);
      if (result.step !== "RELEASE") return result;
      if (result.output !== state.selection) return halt("selection");
      return freeze({...result,origin:"source",path:state.path});
    } finally {
      // Also consumes the lower-layer ticket on every rejected proposal.
      app.cancel(ticket);
    }
  }

  function cancel(ticket) {
    active.delete(ticket);
    return app.cancel(ticket) && arguments.length === 1;
  }
  function close() {
    closed = true;
    active = new WeakMap();
    app.close();
  }
  return freeze({begin,operation,take,cancel,revoke:app.revoke,close});
}
