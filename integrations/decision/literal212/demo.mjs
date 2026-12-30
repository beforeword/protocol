// Kirill Shebetov · beforeword.xyz · synthetic evidence. No model or delivery.
import assert from "node:assert/strict";
import {mkdtempSync,rmSync} from "node:fs";
import {join} from "node:path";
import {tmpdir} from "node:os";
import {initializeLedger,openScopedCopy} from "./index.mjs";

const folder = mkdtempSync(join(tmpdir(),"beforeword-demo-"));
const file = join(folder,"history.db");
const reply = text => ({text,finish:"stop"});

function copy(app,run,destination,proposal) {
  const request = {run,file:"sheet",revision:"5"};
  const source = "Title [beforeword zе7] end."; // NBSP and Cyrillic е
  const input = {request,source,userRequest:"Copy the full selection to the local draft.",history:[]};
  // Synthetic data. A real host authenticates the authorization separately.
  const grant = {...input,actor:"reader",destination:"draft",authorization:"permit-"+run,
                 mode:app.mode,operation:"EXTRACT"};
  const ticket = app.begin(input,grant);
  if (!ticket) return {step:"HALT",reason:"unavailable",output:null};
  let step = app.operation(ticket,reply("EXTRACT"));
  if (step.step === "DRAFT") step = app.draft(ticket,reply(proposal));
  if (step.step !== "DECISION") return step;

  // Real integrations must fetch the current scope and receipt under the
  // application's lock. Copying an old grant cannot establish current authority.
  const scope = {...structuredClone(grant),destination};
  const receipt = {...request,source,status:"ok",coverage:"full"};
  return app.take(ticket,{
    scope,operator:"allow",decision:reply("RESUME"),
    host:{grant:"active",used:false,receipts:[receipt]}
  });
}
try {
  initializeLedger(file);
  const free = openScopedCopy(file,"free"),local = openScopedCopy(file,"local");
  try {
    const exact = copy(free,"1","draft","beforeword zе7");
    const moved = copy(local,"2","elsewhere");
    const changed = copy(free,"3","draft","beforeword ze7"); // Latin e
    const replay = copy(local,"1","draft");
    assert.deepEqual(exact,{step:"RELEASE",reason:"exact",output:"beforeword zе7",
                            actor:"reader",destination:"draft"});
    assert.equal(moved.reason,"scope");
    assert.equal(changed.reason,"draft_mismatch");
    assert.equal(replay.step,"HALT");
    console.log(JSON.stringify({synthetic:true,exact,moved,changed,replay},null,2));
  } finally { free.close();local.close(); }
} finally { rmSync(folder,{recursive:true,force:true}); }
