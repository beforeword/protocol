// Both completions and the application snapshot are synthetic.
import {createRouter} from "./routes.mjs";
import assert from "node:assert/strict";

const router=createRouter();
const source="Read [beforeword]  now.";
const draft="model-extract-once", operation="model-operation-once", local="local-extract-once";
const stopped=text=>({text,finish:"stop"});

for (const [example,policy,want] of [
  ["exact model draft",draft,"RELEASE"],["wrong model draft",draft,"HALT"],
  ["model selects EXTRACT",operation,"RELEASE"],["wrong operation",operation,"HALT"],
  ["model stops",operation,"HALT"],["source differs",operation,"HALT"],
  ["authorized local copy",local,"RETURN"],["operator veto",local,"HALT"],
]) {
  const request={run:example,file:"notes",revision:"2"};
  // Select and reserve first. Only then supply this route's observations.
  const ticket=router.issue({source,request},policy,"EXTRACT");
  assert.ok(ticket);
  const receipt={...request,status:"ok",coverage:"full",source};
  const data={operator:"allow",host:{grant:"active",used:false,receipts:[receipt]}};
  if (policy===draft) data.draft=stopped(example==="wrong model draft"?"beforeword.":"beforeword");
  if (policy===operation) data.operation=stopped(example==="wrong operation"?"REVERSE":"EXTRACT");
  if (policy!==local) data.decision=stopped(example==="model stops"?"HALT":"RESUME");
  if (example==="source differs") receipt.source="Read [beforeword] now.";
  if (example==="operator veto") data.operator="veto";
  const result=router.take(ticket,data);
  assert.equal(result.step,want);
  assert.equal(result.output,want==="HALT"?null:"beforeword");
  const retry=router.take(ticket,data);
  assert.equal(retry.reason,"repeat");
  const replacement=router.issue({source,request},policy===local?operation:local,"EXTRACT");
  assert.equal(replacement,null);
  console.log(JSON.stringify({example,policy,result,retry:retry.reason,replacement}));
}
