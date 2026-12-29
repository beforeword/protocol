// Compiled in the temporary consumer against the installed declarations.
import { openText, apply, originalBytes, project, undo } from "beforeword-transform";
import { beforeword, rangeOf, restore } from "beforeword-transform/record";
import { ByteReading, recordInput } from "beforeword-transform/reading";
import { run, type Step } from "beforeword-transform/wasm";
import { createHost, type Evidence, type Original, type Result, type Ticket } from "beforeword-transform/host";

const session = openText("[beforeword]");
const view: string = project(undo(apply(session, {kind:"hide", from:1, to:11}))).text;
const map = beforeword(originalBytes(session));
const begin: number = rangeOf(map, 1, 11).byteStart;
const reader = new ByteReading();
const bytes = restore(map);
const authority: "NONE" = recordInput(bytes).authority;
reader.halt(bytes);
reader.grant("extract", {left:"[", right:"]"});
const steps: Step[] = [["halt","5b785d"],["grant","extract",{left:"[",right:"]"}]];
run({id:"example",steps});
const original: Original = {source:view, request:{run:"1",file:"notes",revision:"a"}};
const host = createHost();
const evidence: Evidence = {grant:"active",used:false,receipts:[
  {...original.request,source:view,status:"ok",coverage:"full"}
]};
const ticket: Ticket | null = host.issue(original,"local-extract-once");
const outcome: Result = host.take(ticket,evidence);
if (outcome.step === "RETURN") {
  const text: string = outcome.output;
} else {
  const empty: null = outcome.output;
}
host.cancel(ticket);
// @ts-expect-error A reply is not the local operation policy.
host.issue(original,"RESUME");
// @ts-expect-error Tickets are opaque.
host.take({},evidence);
// @ts-expect-error A used grant cannot satisfy the evidence type.
host.take(ticket,{...evidence,used:true});
// @ts-expect-error The host has no draft parameter.
host.take(ticket,evidence,"beforeword");
