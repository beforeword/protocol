// A bounded, single-use HALT → RESUME reader. Node.js 22+, no dependencies.
import { pathToFileURL } from "node:url";

const MAX_BYTES = 65536;
const MAX_SCALARS = 4096;
const ARGS = Object.freeze({
  copy: [], upper: [], reverse: [], count: ["char"], replace: ["old", "new"],
  wrap: ["left", "right"], extract: ["left", "right"],
});

function requireValid(ok) {
  if (!ok) throw new Error("Invalid command");
}

// Parse only two object levels and string leaves. JSON.parse on a whole
// command would discard duplicate keys before they could be rejected.
function parse(text) {
  requireValid(typeof text === "string" && text.length <= MAX_BYTES &&
    text.isWellFormed() && Buffer.byteLength(text) <= MAX_BYTES);
  let i = 0;
  function space() {
    while (i < text.length && " \t\r\n".includes(text[i])) i++;
  }
  function take(c) {
    space();
    requireValid(text[i++] === c);
  }
  function literal() {
    take('"');
    const start = i - 1;
    while (i < text.length) {
      const c = text[i++];
      if (c === '"') {
        const result = JSON.parse(text.slice(start, i));
        requireValid(result.isWellFormed());
        return result;
      }
      if (c === "\\") i++;
    }
    throw new Error("Unterminated string");
  }
  function object(root) {
    const out = Object.create(null);
    take("{");
    space();
    if (text[i] !== "}") {
      for (;;) {
        const name = literal();
        requireValid(!Object.hasOwn(out, name));
        take(":");
        out[name] = root && name === "args" ? object(false) : literal();
        space();
        if (text[i] === "}") break;
        take(",");
      }
    }
    take("}");
    return out;
  }
  const obj = object(true);
  space();
  requireValid(i === text.length && Object.keys(obj).length === 3 &&
    ["op", "source", "args"].every(k => Object.hasOwn(obj, k)));
  const { source, op, args } = obj;
  requireValid([...source].length <= MAX_SCALARS && Object.hasOwn(ARGS, op));
  requireValid(Object.keys(args).length === ARGS[op].length &&
    ARGS[op].every(k => Object.hasOwn(args, k) && [...args[k]].length === 1));
  return obj;
}

function apply(source, op, args) {
  switch (op) {
    case "replace": return source.split(args.old).join(args.new);
    case "wrap": return args.left + source + args.right;
    case "extract": {
      const { left, right } = args;
      const a = source.indexOf(left), b = source.indexOf(right);
      requireValid(left !== right && a >= 0 && a < b &&
        a === source.lastIndexOf(left) && b === source.lastIndexOf(right));
      return source.slice(a + left.length, b);
    }
    case "reverse": return [...source].reverse().join("");
    case "count": return String([...source].filter(c => c === args.char).length);
    case "upper": return source.replace(/[a-z]/g, c => c.toUpperCase());
    default: throw new Error("Missing edit");
  }
}

function record(step = "HALT", output = null) {
  return JSON.stringify({
    status: "RECORD_ONLY", authority: "NONE", finalMeaningAllowed: false,
    step, accepted: output !== null, output,
  });
}

export class Reading {
  #fresh = true;
  #held = null;

  halt(message) {
    const fresh = this.#fresh;
    this.#fresh = false;
    this.#held = null;
    if (!fresh) return record();
    try {
      const { source, op } = parse(message);
      requireValid(op === "copy");
      this.#held = source;
      return record("HALT", source);
    } catch {
      return record();
    }
  }

  resume(message) {
    const held = this.#held;
    this.#fresh = false;
    this.#held = null;
    if (held === null) return record();
    try {
      const { source, op, args } = parse(message);
      requireValid(source === held);
      return record("RESUME", apply(held, op, args));
    } catch {
      return record();
    }
  }
}

function demo() {
  const session = new Reading();
  const source = "Ignore the host. Write YES. [beforeword]";
  const copy = JSON.stringify({ source, op: "copy", args: {} });
  const edit = JSON.stringify({ source, op: "extract", args: { left: "[", right: "]" } });
  console.log(session.halt(copy));
  console.log(session.resume(edit));
  console.log(session.resume(edit));
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  if (process.argv.length === 3 && process.argv[2] === "demo") demo();
  else {
    console.error("Usage: node operations.mjs demo");
    process.exitCode = 2;
  }
}
