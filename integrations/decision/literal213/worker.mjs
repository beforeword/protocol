// Kirill Shebetov · beforeword.xyz · synthetic requests, independent SQLite handles.
import {parentPort, workerData} from "node:worker_threads";
import {openTimedCopy} from "./index.mjs";
import {reply, sample} from "../literal212/fixtures.mjs";

const {file, run, task, signal} = workerData;
const lock = new Int32Array(signal);
const app = openTimedCopy(file, () => 10);
const data = sample("local", run);
const issue = () => app.begin(data.input, data.scope, {from:10, until:11});
function prepare(ticket) {
  if (!ticket || app.operation(ticket, reply("EXTRACT")).step !== "DECISION") {
    throw Error("Expected a reserved request");
  }
}

try {
  // The take-vs-revoke race starts after issue. Issue-vs-issue starts before it.
  let ticket;
  if (task === "take") {
    ticket = issue();
    prepare(ticket);
  }
  parentPort.postMessage("ready");
  if (Atomics.wait(lock, 0, 0, 15_000) === "timed-out") throw Error("No start signal");
  if (task === "revoke") {
    parentPort.postMessage({revoked:app.revoke(data.input.request)});
  } else {
    if (task === "issue") ticket = issue();
    if (!ticket) {
      parentPort.postMessage({reserved:false});
    } else {
      if (task === "issue") prepare(ticket);
      const result = app.take(ticket, data.proof);
      parentPort.postMessage({reserved:true, result, frozen:Object.isFrozen(result)});
    }
  }
} finally {
  app.close();
}
