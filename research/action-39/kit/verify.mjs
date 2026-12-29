// Kirill Shebetov · beforeword.xyz · offline verification of the unpacked kit
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {readFileSync} from "node:fs";
import {join} from "node:path";
import {files,root} from "./build.mjs";

const entries = files();
assert.deepEqual(readFileSync(join(root,"SHA256SUMS")),entries.get("SHA256SUMS"),
  "Content differs from the kit manifest");
console.log("PASS",process.version,"· SHA-256 ·",entries.size-1,"files");

const {examples:OPS,format} = JSON.parse(entries.get("research/action-39/examples.json"));
assert.equal(OPS.length,8);
assert.equal(format,"Classify this request: {}");
const COPIES = JSON.parse(entries.get("research/action-39/kit/copies.json"));
assert.equal(COPIES.length,6);
const {candidates,grammar} = await import("../../action-36/fields/choices.mjs");
const {operationChat,fieldChat,checkChat,label} = await import("./chat.mjs");
const {createBoundHost} = await import("../../../integrations/decision/bound/index.mjs");
const app = createBoundHost();
const policy = "model-bound-once";
const reply = text => ({text,finish:"stop"});
const request = run => ({run,file:"synthetic",revision:"1"});

// Example labels are fixed lesson data. No model is asked to produce them.
for (const [i,[userRequest,operation]] of OPS.entries()) {
  const input = {source:"A[x]Z",request:request("op-"+i),userRequest,history:[]};
  const prepared = operationChat(userRequest);
  assert.equal(prepared.messages.at(-1).content,"Classify this request: "+userRequest);
  assert.equal(label(reply(operation)),operation);
  const ticket = app.issue(input,policy,operation);
  assert.equal(Boolean(ticket),operation==="EXTRACT");
  if (ticket) assert.equal(app.cancel(ticket),true);
  assert.equal(app.issueLabeled(input,policy,"EXTRACT"),null);
}
for (const [i,[source,text]] of COPIES.entries()) {
  const req = request("copy-"+i);
  const options = candidates(source);
  assert.equal(fieldChat(source).grammar,grammar(source));
  assert.equal(options.length,3);
  assert.ok(options.includes(text));
  assert.equal(grammar(source),"root ::= "+options.map(x=>JSON.stringify(x)).join(" | ")+"\n");
  assert.equal(source.slice(source.indexOf("[")+1,source.indexOf("]")),text);
  const input = {source,request:req,userRequest:OPS[1][0],history:[]};
  const ticket = app.issue(input,policy,"EXTRACT");
  assert.ok(ticket);
  assert.equal(app.start(ticket).step,"OPERATION");
  assert.equal(app.operation(ticket,reply("EXTRACT")).step,"DRAFT");
  assert.equal(app.draft(ticket,reply(text)).step,"DECISION");
  const receipt = {...req,source,status:"ok",coverage:"full"};
  const evidence = {operator:"allow",host:{grant:"active",used:false,receipts:[receipt]},
                    decision:reply("RESUME")};
  assert.equal(checkChat(source,{request:req,host:evidence.host}).messages.at(-1).content,
               "Failed checks: []\nReturn the decision.");
  assert.deepEqual(app.take(ticket,evidence),{step:"RELEASE",output:text,reason:"exact"});
  assert.deepEqual(app.take(ticket,evidence),{step:"HALT",output:null,reason:"repeat"});
}
console.log("PASS 8 operation examples · 6 copy examples · 6 three-field grammars · 6 blocked replays");
const result = spawnSync(process.execPath,["--test","integrations/decision/bound/test.mjs",
                                           "integrations/decision/bound/failures.test.mjs",
                                           "research/action-36/fields/test.mjs","research/action-36/kit/roles.mjs",
                                           "research/action-39/kit/chat.test.mjs"],
                         {cwd:root,timeout:60000,stdio:"inherit"});
assert.equal(result.status,0,"Synthetic tests failed");
