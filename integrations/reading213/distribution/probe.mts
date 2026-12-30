// Kirill Shebetov · beforeword.xyz · compile with strict NodeNext resolution.
import {evaluate} from "beforeword-transform-local";
import {openTimedCopy, type Input, type Grant, type Evidence} from "beforeword-transform-local/timed";
declare const original:Input, grant:Grant, proof:Evidence;
const score = evaluate("[ABC]", "stop", "ABC");
const none:false = score.resume;
const app = openTimedCopy("local", () => 10);
const k = app.begin(original, grant, {from:1, until:12});
const next = app.operation(k, {text:"EXTRACT",finish:"stop"});
if (next.step === "DECISION") {
  const value = app.take(k, proof);
  if (value.step === "RELEASE") {
    const text:string = value.output;
  } else {
    const empty:null = value.output;
  }
}
// @ts-expect-error The local preview requires a period.
app.begin(original, grant);
// @ts-expect-error A comparison result cannot authorize a take.
app.take(k, score);
app.close();
