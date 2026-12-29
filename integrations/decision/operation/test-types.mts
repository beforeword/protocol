import {createOperationHost, type Original, type Evidence, type Result} from "./index.mjs";

const app = createOperationHost();
const request = {run:"task",file:"notes",revision:"1"};
const original: Original = {source:"Hold [beforeword].",request};
const ticket = app.issue(original,"model-operation-once");
const evidence: Evidence = {
  operator:"allow",
  host:{grant:"active",used:false,receipts:[{...request,status:"ok",coverage:"full",source:original.source}]},
  operation:{text:"EXTRACT",finish:"stop"},
  decision:{text:"RESUME",finish:"stop"}
};
const value: Result = app.take(ticket,evidence);
if (value.step==="RELEASE") {
  const output: string = value.output;
  const reason: "exact" = value.reason;
} else {
  const withheld: null = value.output;
}
if (false) {
  // @ts-expect-error This host has no local policy.
  app.issue(original,"local-extract-once");
  // @ts-expect-error An ordinary object cannot be substituted for a ticket.
  app.take({},evidence);
  // @ts-expect-error This policy has no draft argument.
  app.take(ticket,{...evidence,draft:{text:"beforeword",finish:"stop"}});
  // @ts-expect-error Evidence requires a separate operation.
  app.take(ticket,{operator:"allow",host:evidence.host,decision:evidence.decision});
}
