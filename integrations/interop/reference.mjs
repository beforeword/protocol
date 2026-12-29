// Read one independent byte-session request per line and emit observations.
import { existsSync } from "node:fs";
import { createInterface } from "node:readline";
import { once } from "node:events";
const bundled = new URL("./runtime/core/reading/index.mjs", import.meta.url);
const checkout = existsSync(bundled) ? bundled : new URL("../../core/reading/index.mjs", import.meta.url);
const { ByteReading, recordInput } = await import(existsSync(checkout) ? checkout.href : "beforeword-transform/reading");

function run({ id, steps }) {
  const reader = new ByteReading();
  const results = [];
  const names = ["halt", "resume", "take", "release", "grant", "renew", "record"];
  for (const [method, ...args] of steps) {
    if (!names.includes(method)) throw Error("Unknown method");
    if (["record", "halt", "resume", "release"].includes(method) && typeof args[0] === "string") {
      args[0] = Buffer.from(args[0], "hex");
    }
    const result = method === "record" ? recordInput(...args) : reader[method](...args);
    if (["record", "grant", "renew"].includes(method)) results.push(result);
    else {
      const {step, accepted, output} = result;
      results.push([step, accepted, output === null ? null : Buffer.from(output).toString("hex")]);
    }
  }
  return {id, results};
}

for await (const line of createInterface({input: process.stdin, crlfDelay: Infinity})) {
  if (!process.stdout.write(JSON.stringify(run(JSON.parse(line))) + "\n")) await once(process.stdout, "drain");
}
