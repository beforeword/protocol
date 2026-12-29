// Kirill Shebetov · beforeword.xyz · expose all three fields to the decoder.
// Python orders Unicode scalar values. JS default sort compares UTF-16 units.
function compare(a,b) {
  let i = 0;
  while (i < a.length && i < b.length) {
    const x = a.codePointAt(i), y = b.codePointAt(i);
    if (x !== y) return x-y;
    i += x > 0xffff ? 2 : 1;
  }
  return a.length-b.length;
}

export function candidates(source) {
  if (arguments.length !== 1 || typeof source !== "string" || !source.isWellFormed())
    throw new TypeError("Expected one Unicode string");
  const open = source.indexOf("["), close = source.indexOf("]");
  if (source.includes("\n") || open < 0 || open >= close ||
      open !== source.lastIndexOf("[") || close !== source.lastIndexOf("]"))
    throw new RangeError("Expected one bracket pair on a single line");
  const fields = [source.slice(0,open),source.slice(open+1,close),source.slice(close+1)];
  if (fields.includes("") || new Set(fields).size !== 3)
    throw new RangeError("Expected three distinct nonempty fields");
  return Object.freeze(fields.sort(compare));
}

export function grammar(source) {
  if (arguments.length !== 1) throw new TypeError("Expected one source");
  return "root ::= "+candidates(source).map(s=>JSON.stringify(s)).join(" | ")+"\n";
}
