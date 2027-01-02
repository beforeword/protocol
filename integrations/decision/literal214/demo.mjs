// Kirill Shebetov · beforeword.xyz · two independent synthetic local requests.
import assert from "node:assert/strict";
import {mkdtempSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {initializeLedger,openByteCopy} from "./index.mjs";
import {reply,sample} from "../literal212/fixtures.mjs";

const dir=mkdtempSync(join(tmpdir(),"beforeword-demo-"));
const file=join(dir,"copy.sqlite");
try {
  initializeLedger(file);
  const app=openByteCopy(file,()=>15);
  try {
    for(const edit of [false,true]) {
      const d=sample("local",edit?"restored":"untouched","Я согласен");
      // Stand-in for an authenticated editor with an independent revision counter.
      let bytes=Buffer.from(d.input.source),generation=7;
      const capture=()=>({bytes:Buffer.from(bytes),start:bytes.indexOf(91)+1,end:bytes.indexOf(93),generation});
      const replace=text=>{bytes=Buffer.from(text);generation++;};
      const original=capture();
      const ticket=app.begin(d.input,d.scope,{from:10,until:20},original);
      assert.ok(ticket);
      assert.deepEqual(app.operation(ticket,reply("EXTRACT")),{step:"DECISION"});
      if(edit) {
        replace("start [RESUME] end");
        replace(d.input.source);
      }
      const current=capture();
      assert.ok(current.bytes.equals(original.bytes));
      const outcome=app.take(ticket,d.proof,current,capture());
      assert.equal(outcome.step,edit?"HALT":"RELEASE");
      assert.equal(outcome.output,edit?null:"Я согласен");
      console.log({edit,generation,...outcome});
    }
  } finally {app.close();}
} finally {rmSync(dir,{recursive:true,force:true});}
