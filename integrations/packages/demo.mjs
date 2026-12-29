// Place this file beside the consumer project's package.json.
import { ByteReading } from "beforeword-transform/reading";

const source = "Note  [key beforeword] for later.";
const changed = source.slice(0, -1) + "!";
const bytes = s => new TextEncoder().encode(s);
const bounds = {left: "[", right: "]"};

function edit(reader, submitted) {
  const p = reader.resume(bytes(submitted), "extract", bounds);
  return p.accepted ? reader.take() : p;
}

const paths = {};
for (const path of ["same", "changed", "grant", "quoted", "renewed", "spent"]) {
  const r = new ByteReading();
  if (r.halt(bytes(source)).record.source !== source) throw Error("Source mismatch");
  if (path !== "quoted" && !r.grant("extract", bounds)) throw Error("Initial grant failed");
  if (path === "renewed" || path === "spent") {
    if (edit(r, source).record.source !== "key beforeword") throw Error("Initial edit failed");
    if (path === "renewed" && !r.renew("extract", bounds)) throw Error("Fresh grant failed");
  }
  const {step, accepted, record} = edit(r, path === "changed" ? changed : source);
  paths[path] = {step, accepted, output: record?.source ?? null};
}
console.log(JSON.stringify({original: source, changed, paths}, null, 2));
