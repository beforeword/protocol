// Host adapter for the public interop JSONL format. No Node or Core imports.
const methods = ["", "halt", "grant", "resume", "take", "release", "renew", "record"];
const operations = ["", "upper", "reverse", "replace", "count", "wrap", "extract"];
const fields = [[], [], [], ["old", "new"], ["char"], ["left", "right"], ["left", "right"]];
const roles = ["", "source", "quote", "request", "metadata"];
const flags = {status: "RECORD_ONLY", authority: "NONE", finalMeaningAllowed: false, encoding: "UTF-8"};

function command(op, args = {}) {
  const index = operations.indexOf(op);
  if (index < 1 || !args || typeof args !== "object" || Array.isArray(args) ||
      Object.keys(args).length !== fields[index].length) return [0, -1, -1];
  const values = [index, -1, -1];
  for (const [i, key] of fields[index].entries()) {
    if (!Object.hasOwn(args, key)) return [0, -1, -1];
    const text = args[key];
    if (typeof text !== "string" || text.length < 1 || text.length > 2 ||
        (text.length === 2 && text.codePointAt(0) <= 0xffff)) return [0, -1, -1];
    values[i + 1] = text.codePointAt(0);
  }
  return values;
}

function put(view, hex) {
  if (typeof hex !== "string" || hex.length > 2 * view.length || hex.length % 2 || /[^0-9a-f]/.test(hex)) return -1;
  for (let i = 0; i < hex.length; i += 2) view[i / 2] = Number.parseInt(hex.slice(i, i + 2), 16);
  return hex.length / 2;
}

function record(api, role) {
  const cells = [], slots = [];
  let source = "";
  for (let i = 0; i < api.cells(); ++i) {
    const cp = api.cell(i, 0);
    const value = String.fromCodePoint(cp);
    cells.push({id: i, value, codePoint: "U+" + cp.toString(16).toUpperCase().padStart(4, "0"),
      byteStart: api.cell(i, 1), byteEnd: api.cell(i, 2), utf16Start: api.cell(i, 3), utf16End: api.cell(i, 4)});
    slots.push({from: i, to: i + 1});
    source += value;
  }
  return {step: "RECORD", role, record: {protocol: "beforeword/1.0", ...flags, source, cells, slots}, ...flags};
}

export function run(module, {id, steps}) {
  const api = new WebAssembly.Instance(module, {}).exports;
  const bytes = new Uint8Array(api.memory.buffer, api.io(), 16392);
  const results = [];
  for (const [method, x, y, z] of steps) {
    const kind = methods.indexOf(method);
    if (kind < 1) throw new TypeError("Unknown method");
    const n = [1, 3, 5, 7].includes(kind) ? put(bytes, x) : 0;
    let args = [0, -1, -1];
    if (kind === 2 || kind === 6) args = command(x, y);
    if (kind === 3) args = command(y, z);
    if (kind === 5) args[0] = Number(y === "stop");
    if (kind === 7) args[0] = roles.indexOf(y);
    const status = api.step(kind, n, ...args);
    if (status !== 0 && status !== kind) throw Error("Invalid status");
    if (kind === 7) {
      if (!status) throw new RangeError("Invalid record");
      results.push(record(api, y));
    } else if (kind === 2 || kind === 6) {
      results.push(status === kind);
    } else {
      const length = api.size();
      const hex = length === -1 ? null :
        Array.from(bytes.subarray(0, length), b => b.toString(16).padStart(2, "0")).join("");
      results.push([["HALT", "HALT", null, "RESUME", "RETURN", "RELEASE"][status], status !== 0, hex]);
    }
  }
  return {id, results};
}
