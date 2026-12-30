// Kirill Shebetov · beforeword.xyz · independent SQLite connection.
import {openScopedCopy} from "./index.mjs";
import {reply,sample} from "./fixtures.mjs";
const [file,mode,task] = process.argv.slice(2);
const app = openScopedCopy(file,mode);
const data = sample(mode,"race");
process.once("message",signal=>{
  if (signal !== "start") throw new TypeError();
  try {
    if (task === "revoke") {
      process.send({revoked:app.revoke(data.input.request)});
      return;
    }
    const ticket = app.begin(data.input,data.scope);
    if (!ticket) return process.send({reserved:false});
    let result = app.operation(ticket,reply("EXTRACT"));
    if (result.step === "DRAFT") result = app.draft(ticket,reply(data.selection));
    if (result.step === "DECISION") result = app.take(ticket,data.proof);
    process.send({reserved:true,result,frozen:Object.isFrozen(result)});
  } finally { app.close();process.disconnect(); }
});
process.send("ready");
