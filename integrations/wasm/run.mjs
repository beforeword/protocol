import {readFileSync} from "node:fs";
import {once} from "node:events";
import {run} from "./bridge.mjs";

const module = new WebAssembly.Module(readFileSync(new URL("./beforeword.wasm", import.meta.url)));
if (WebAssembly.Module.imports(module).length) throw Error("Unexpected WebAssembly imports");
const line = Buffer.alloc(262144);
const decoder = new TextDecoder("utf-8", {fatal: true, ignoreBOM: true});
let size = 0;
async function writeRow() {
  const result = run(module, JSON.parse(decoder.decode(line.subarray(0, size))));
  if (!process.stdout.write(JSON.stringify(result) + "\n")) await once(process.stdout, "drain");
  size = 0;
}
for await (const chunk of process.stdin) {
  let start = 0;
  while (start < chunk.length) {
    const newline = chunk.indexOf(10, start);
    const end = newline < 0 ? chunk.length : newline;
    if (size + end - start > line.length) throw RangeError("Oversized input row");
    size += chunk.copy(line, size, start, end);
    if (newline >= 0) await writeRow();
    start = end + 1;
  }
}
if (size) await writeRow();
