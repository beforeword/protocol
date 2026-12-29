// One local host decision per process. See README.md for the positional contract.
import { Reading } from "../operations/operations.mjs";

// Only the trusted operation determines the argument layout.
const ops = new Map([
  ["deny", []], ["copy", []], ["extract", ["left", "right"]], ["upper", []],
  ["wrap", ["left", "right"]], ["count", ["char"]], ["reverse", []],
  ["replace", ["old", "new"]],
]);
const codes = new Map(Array.from(ops.keys(), (op, i) => [String(i), op]));

function run(argv) {
  const r = new Reading();
  const reject = () => r.resume(null, "{}");
  const [source, op, ...tail] = argv;
  const fields = ops.get(op);
  if (!fields || ![fields.length + 1, fields.length + 3].includes(tail.length)) return reject();
  const args = Object.fromEntries(fields.map((name, i) => [name, tail[i]]));
  const [code, ...candidate] = tail.slice(fields.length);
  const held = r.halt(source);
  if (!JSON.parse(held).accepted || op === "deny" || code === "0") return reject();
  if (op === "copy") {
    if (code !== "1" || (candidate.length && (candidate[0] !== "stop" || candidate[1] !== source))) {
      return reject();
    }
    return held;
  }

  const ticket = r.grant(JSON.stringify({ source, op, args }));
  if (ticket === null) return reject();
  const proposal = JSON.stringify({ source, op: codes.get(code) ?? "invalid", args });
  const resumed = r.resume(ticket, proposal);
  if (!JSON.parse(resumed).accepted) return resumed;
  const result = r.take();
  if (!candidate.length || !JSON.parse(result).accepted) return result;
  const [finish_reason, content] = candidate;
  return r.release(ticket, JSON.stringify({ finish_reason, content }));
}

// A missing Unicode API is a setup error, not a rejection of the request.
if (typeof String.prototype.isWellFormed !== "function") {
  console.error("Use Node.js 22+ with String.prototype.isWellFormed.");
  process.exitCode = 2;
} else {
  process.stdout.write(run(process.argv.slice(2)) + "\n");
}
