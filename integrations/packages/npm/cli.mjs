#!/usr/bin/env node
if (process.argv[2] === "wasm") {
  const {run} = await import("beforeword/wasm");
  const {once} = await import("node:events");
  const {stdin, stdout} = process;
  const decoder = new TextDecoder("utf-8", {fatal:true, ignoreBOM:true});
  const emit = async bytes => {
    const line = decoder.decode(bytes);
    const result = run(JSON.parse(line));
    if (!stdout.write(JSON.stringify(result) + "\n")) await once(stdout, "drain");
  };
  try {
    const line = Buffer.alloc(262144);
    let used = 0;
    for await (const chunk of stdin) {
      let start = 0;
      while (start < chunk.length) {
        const end = chunk.indexOf(10, start);
        const to = end === -1 ? chunk.length : end;
        if (used + to - start > line.length) throw new RangeError("Line too long");
        used += chunk.copy(line, used, start, to);
        if (end === -1) break;
        await emit(line.subarray(0, used));
        used = 0;
        start = end + 1;
      }
    }
    if (used) await emit(line.subarray(0, used));
  } catch {
    console.error("Invalid beforeword JSONL input or unavailable WebAssembly runtime.");
    process.exitCode = 2;
  }
} else {
  await import("./integrations/mcp/cli.mjs");
  if (process.argv[2] === "--help") console.error("beforeword wasm < trusted-host-steps.jsonl");
}
