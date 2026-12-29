// Kirill Shebetov · synthetic child process for contention and crash tests.
import {openDurableHost} from "./index.mjs";

if (!process.send) throw new Error("Run test.mjs");
const [file, mode] = process.argv.slice(2);
const app = openDurableHost(file);
const request = {run:"same", file:"note", revision:"5"};
const source = "outer [🪶beforeword] words";
const input = {source, request, userRequest:"Copy these words.", history:[]};
const reply = text=>({text,finish:"stop"});
const evidence = {
  operator:"allow", decision:reply("RESUME"),
  host:{grant:"active", used:false, receipts:[{...request,source,status:"ok",coverage:"full"}]}
};

function prepare() {
  const ticket = app.issue(input,"model-bound-once","EXTRACT");
  if (!ticket) return null;
  if (app.start(ticket).step!=="OPERATION" ||
      app.operation(ticket,reply("EXTRACT")).step!=="DRAFT" ||
      app.draft(ticket,reply("🪶beforeword")).step!=="DECISION") throw new Error("Preparation failed");
  return ticket;
}

if (mode==="crash-before" || mode==="crash-after") {
  const ticket = prepare();
  if (!ticket) throw new Error("Missing grant");
  if (mode==="crash-after" && app.take(ticket,evidence).step!=="RELEASE")
    throw new Error("No result");
  // Only this test's own child exits. No parent delivery or graceful close.
  process.kill(process.pid,"SIGKILL");
} else {
  const held = mode==="release" ? prepare() : null;
  if (mode==="release" && !held) throw new Error("Missing reservation");
  process.once("message",msg=>{
    if (msg!=="go") throw new Error("Barrier");
    let value;
    if (mode==="revoke") value = app.revoke(request) ? "revoked" : "late";
    else {
      const ticket = held ?? prepare();
      value = ticket ? app.take(ticket,evidence) : null;
    }
    // The parent acts only on committed RELEASE values, never on a model reply.
    app.close();
    process.send({value},()=>process.disconnect());
  });
  process.send("ready");
}
