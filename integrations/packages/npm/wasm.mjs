// The package builder embeds the repository module, so imports never fetch a URL.
import {run as invoke} from "./bridge.mjs";
const encoded = "__WASM_BASE64__";
let compiled;

export function run(request) {
  if (!compiled) {
    const module = new WebAssembly.Module(Uint8Array.from(atob(encoded), c => c.charCodeAt(0)));
    if (WebAssembly.Module.imports(module).length) throw Error("Expected a module without imports");
    compiled = module;
  }
  return invoke(compiled, request);
}
