// Kirill Shebetov · beforeword.xyz · read-only local 2.12 preview
import {inspectCopy} from "./inspect.mjs";

export function evaluate(source, finish, candidate) {
  if (arguments.length !== 3) throw new TypeError("Expected three arguments");
  if (finish !== "stop") return result("incomplete");
  try {
    return result(inspectCopy(source, candidate).equal ? "match" : "mismatch");
  } catch (error) {
    if (error instanceof RangeError) return result("invalid_selection");
    if (error instanceof TypeError) return result("invalid_text");
    throw error;
  }
}

function result(reason) {
  return Object.freeze({authority:"none", resume:false, exact:reason === "match", reason});
}
