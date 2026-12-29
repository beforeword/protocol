// Kirill Shebetov · beforeword.xyz · optional disk-intensive persistence test.
import assert from "node:assert/strict";
import {mkdtempSync, rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {initializeLedger,openDurableHost} from "./index.mjs";

const folder = mkdtempSync(join(tmpdir(),"beforeword-quota-"));
const path = join(folder,"ledger.db");
const input = i=>({
  source:"[beforeword]",userRequest:"Make a local copy.",history:[],
  request:{run:String(i),file:"example",revision:"1"}
});
const policy = "model-bound-once";
const reply = text=>({text,finish:"stop"});
let host;
try {
  initializeLedger(path,4097);
  host=openDurableHost(path);
  for (let i=0;i<4096;i++) {
    const ticket=host.issue(input(i),policy,"EXTRACT");
    assert.ok(ticket);
    assert.equal(host.cancel(ticket),true);
  }
  const last=input(4096), ticket=host.issue(last,policy,"EXTRACT");
  assert.ok(ticket);
  assert.equal(host.start(ticket).step,"OPERATION");
  assert.equal(host.operation(ticket,reply("EXTRACT")).step,"DRAFT");
  assert.equal(host.draft(ticket,reply("beforeword")).step,"DECISION");
  const receipt={...last.request,source:last.source,status:"ok",coverage:"full"};
  const value=host.take(ticket,{operator:"allow",decision:reply("RESUME"),
    host:{grant:"active",used:false,receipts:[receipt]}});
  assert.deepEqual(value,{step:"RELEASE",output:"beforeword",reason:"exact"});
  assert.equal(host.issue(input(4097),policy,"EXTRACT"),null);
  host.close();
  host=openDurableHost(path);
  assert.equal(host.issue(input(4097),policy,"EXTRACT"),null);
  const db=await import("node:sqlite");
  const audit=new db.DatabaseSync(path,{readOnly:true});
  try {
    const counts=audit.prepare("SELECT state,count(*) AS n FROM requests GROUP BY state ORDER BY state").all();
    assert.deepEqual(counts.map(r=>[r.state,r.n]),[["committed",1],["denied",4096]]);
  } finally { audit.close(); }
  console.log("PASS · 4,096 cancelled, 4,097th released, 4,098th refused before and after reopen");
} finally {
  host?.close();
  rmSync(folder,{recursive:true,force:true});
}
