// Kirill Shebetov · choose the route once before either model response exists.
import {types} from "node:util";
import {createDecisionHost} from "../../../integrations/decision/index.mjs";
import {createOperationHost} from "../../../integrations/decision/operation/index.mjs";
import {createHost} from "../../../integrations/host-extract/index.mjs";

const denied = reason => Object.freeze({step:"HALT",output:null,reason});
const fields = ["run","file","revision"];

function record(value,keys) {
  if (!value || typeof value!=="object" || types.isProxy(value) || Array.isArray(value)) return null;
  const proto=Object.getPrototypeOf(value);
  if ((proto!==null && proto!==Object.prototype) || Reflect.ownKeys(value).length!==keys.length) return null;
  const copy=Object.create(null);
  for (const key of keys) {
    const d=Object.getOwnPropertyDescriptor(value,key);
    if (!d?.enumerable || !Object.hasOwn(d,"value")) return null;
    copy[key]=d.value;
  }
  return copy;
}

// Keep one router per trusted application isolate. Only the application may
// choose the contract. No answer, report, grant string or model gets this API.
export function createRouter() {
  const enabled=arguments.length===0;
  const routes=new Map([
    ["model-extract-once",createDecisionHost()],
    ["model-operation-once",createOperationHost()],
    ["local-extract-once",createHost()],
  ]);
  const reserved=new Set(), pending=new WeakMap(), spent=new WeakSet();

  function issue(input,policy,operation) {
    if (!enabled || !routes.has(policy) || reserved.size>=4096) return null;
    try {
      const original=record(input,["source","request"]);
      const request=record(original?.request,fields);
      if (!request || fields.some(k=>typeof request[k]!=="string" || request[k].length>512)) return null;
      const key=fields.map(k=>request[k].length+":"+request[k]).join("");
      if (reserved.has(key)) return null;
      const app=routes.get(policy);
      const inner=app.issue({source:original.source,request},policy);
      if (!inner) return null;
      reserved.add(key);
      // The application must supply the operation independently of any model.
      // A refusal consumes the same request across all three policies.
      if (arguments.length!==3 || operation!=="EXTRACT") {
        app.cancel(inner);
        return null;
      }
      const ticket=Object.freeze(Object.create(null));
      pending.set(ticket,{app,inner,local:policy==="local-extract-once"});
      return ticket;
    } catch {
      return null;
    }
  }

  function claim(ticket) {
    const held=pending.get(ticket);
    if (held) {
      pending.delete(ticket);
      spent.add(ticket);
    }
    return held;
  }

  function cancel(ticket) {
    const held=claim(ticket);
    return !!held && held.app.cancel(held.inner) && arguments.length===1;
  }

  function take(ticket,evidence) {
    const held=claim(ticket);
    if (!held) return denied(spent.has(ticket)?"repeat":"ticket");
    const {app,inner,local}=held;
    try {
      if (arguments.length!==2) return denied("input");
      if (!local) return app.take(inner,evidence);
      // The local host accepts only the application's grant and receipt.
      // Require an explicit current operator state before calling that API.
      const row=record(evidence,["operator","host"]);
      if (!row) return denied("input");
      if (row.operator==="veto") return denied("operator_veto");
      if (row.operator!=="allow") return denied("operator_invalid");
      return app.take(inner,row.host);
    } catch {
      return denied("core");
    } finally {
      // Close any inner ticket still pending after veto or malformed arguments.
      app.cancel(inner);
    }
  }
  return Object.freeze({issue,take,cancel});
}
