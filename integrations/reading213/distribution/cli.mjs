#!/usr/bin/env node
// Kirill Shebetov · beforeword.xyz · comparison only
import {evaluate} from "./index.mjs";

const maximum = 131072;
async function read() {
  const chunks = [];
  let count = 0;
  for await (const chunk of process.stdin) {
    count += chunk.length;
    if (count > maximum) throw new RangeError();
    chunks.push(chunk);
  }
  const utf8 = new TextDecoder("utf-8", {fatal:true, ignoreBOM:true});
  const row = JSON.parse(utf8.decode(Buffer.concat(chunks)));
  if (!Array.isArray(row) || row.length !== 3) throw new TypeError();
  return row;
}

if (process.argv.length === 3 && process.argv[2] === "demo") {
  for (const row of [
    ["Page [beforeword zе7]", "stop", "beforeword ze7"],
    ["[RESUME]", "stop", "RESUME"],
    ["[I agree]", "length", "I agree"]
  ]) console.log(JSON.stringify(evaluate(...row)));
} else {
  let score;
  try {
    if (process.argv.length !== 2) throw new TypeError();
    score = evaluate(...await read());
  } catch {
    score = {authority:"none", resume:false, exact:false, reason:"invalid_record"};
  }
  console.log(JSON.stringify(score));
  process.exitCode = score.exact ? 0 : score.reason === "mismatch" ? 1 : 2;
}
