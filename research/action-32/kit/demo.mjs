// Kirill Shebetov · offline synthetic inputs shared with the Python example.
import {createDecisionHost} from "../../../integrations/decision/index.mjs";
import assert from "node:assert/strict";

const app=createDecisionHost();
const source="Note [beforeword]  later.";
const rows=[];
for (const name of ["operator_veto","model_halt","invalid_label","unfinished","inactive_grant",
                    "partial_receipt","wrong_revision","changed_source","changed_draft","exact"]) {
  const request={run:name,file:"note",revision:"1"};
  const ticket=app.issue({source,request},"model-extract-once");
  assert.ok(ticket);
  const receipt={...request,status:"ok",coverage:"full",source};
  const host={grant:"active",used:false,receipts:[receipt]};
  const draft={text:"beforeword",finish:"stop"}, decision={text:"RESUME",finish:"stop"};
  const input={operator:"allow",host,draft,decision};
  switch(name) {
    case "operator_veto": input.operator="veto"; break;
    case "model_halt": decision.text="HALT"; break;
    case "invalid_label": decision.text="RESUME\n"; break;
    case "unfinished": decision.finish="length"; break;
    case "inactive_grant": host.grant="revoked"; break;
    case "partial_receipt": receipt.coverage="prefix"; break;
    case "wrong_revision": receipt.revision="2"; break;
    case "changed_source": receipt.source="Note [beforeword] later."; break;
    case "changed_draft": draft.text="beforeword."; break;
  }
  const result=app.take(ticket,input);
  const retry=app.take(ticket,input);
  assert.equal(result.step,name==="exact"?"RELEASE":"HALT");
  assert.equal(result.output,name==="exact"?"beforeword":null);
  assert.deepEqual(retry,{step:"HALT",output:null,reason:"repeat"});
  rows.push({case:name,operator:input.operator,decision,result,replay:retry.reason});
}
console.log(JSON.stringify(rows,null,2));
