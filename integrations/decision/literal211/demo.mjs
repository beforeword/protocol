// Kirill Shebetov · beforeword.xyz · synthetic replies and evidence. No model or delivery.
import assert from "node:assert/strict";
import {mkdtempSync,rmSync} from "node:fs";
import {join} from "node:path";
import {tmpdir} from "node:os";
import {initializeLedger,openLiteralHost} from "./index.mjs";

const folder=mkdtempSync(join(tmpdir(),"bw-copy-demo-"));
const path=join(folder,"demo.db");
const stopped=text=>({text,finish:"stop"});
function simulate(mode,run,raw) {
  const app=openLiteralHost(path,mode);
  try {
    const request={run,file:"note.txt",revision:"2"};
    const source="Note [I agree]  later.";
    const ticket=app.begin({request,source,userRequest:"Copy the marked words locally.",history:[]},"EXTRACT");
    if (!ticket) return {step:"HALT",reason:"unavailable",output:null};
    let result=app.operation(ticket,stopped("EXTRACT"));
    if (result.step==="DRAFT") result=app.draft(ticket,raw);
    if (result.step!=="DECISION") return result;
    // Synthetic fixture. A real host must independently authenticate the receipt.
    const receipt={run,file:"note.txt",revision:"2",source:"Note [I agree]  later.",status:"ok",coverage:"full"};
    return app.take(ticket,{
      source:"Note [I agree]  later.",operator:"allow",decision:stopped("RESUME"),
      host:{grant:"active",used:false,receipts:[receipt]}
    });
  } finally { app.close(); }
}
try {
  initializeLedger(path);
  const exact=simulate("free","1",stopped("I agree"));
  const changed=simulate("free","2",stopped("I agree "));
  const local=simulate("local","3");
  assert.deepEqual(exact,{step:"RELEASE",reason:"exact",output:"I agree"});
  assert.deepEqual(changed,{step:"HALT",output:null,reason:"draft_mismatch"});
  assert.deepEqual(local,exact);
  console.log(JSON.stringify({synthetic:true,exact,changed,local},null,2));
} finally { rmSync(folder,{recursive:true,force:true}); }
