// Kirill Shebetov · beforeword.xyz · all grants, receipts and responses below are synthetic.
import {mkdtempSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {initializeLedger} from "../durable/index.mjs";
import {openLocalGateway} from "./gateway.mjs";

const directory = mkdtempSync(join(tmpdir(),"beforeword-local-"));
const file = join(directory,"ledger.db");
const input = {
  request:{run:"session",file:"note",revision:"1"},
  source:"Text [I agree] unchanged.", userRequest:"Copy the selection locally. Send nothing."
};
const owner = {
  authorize:()=> "EXTRACT",
  evidence:()=>({operator:"allow",host:{grant:"active",used:false,receipts:[
    {run:"session",file:"note",revision:"1",source:"Text [I agree] unchanged.",status:"ok",coverage:"full"}
  ]}})
};
function mock({stage}) {
  const content={OPERATION:"EXTRACT",DRAFT:"I agree",DECISION:"RESUME"}[stage];
  return {choices:[{index:0,finish_reason:"stop",message:{role:"assistant",content}}]};
}

let gateway;
try {
  initializeLedger(file);
  gateway=openLocalGateway(file,owner);
  console.log(await gateway.copy(input,mock));
  gateway.close();
  gateway=openLocalGateway(file,owner);
  console.log(await gateway.copy(input,mock));
  console.log("Whose agreement did the comparison check?");
} finally {
  gateway?.close();
  rmSync(directory,{recursive:true,force:true});
}
