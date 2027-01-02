// Kirill Shebetov · beforeword.xyz · literal comparison, no release authority.
import {types} from "node:util";

const same = Object.freeze({match:true, reason:"exact"});
const refused = reason => Object.freeze({match:false, reason});
const different = refused("different");
const invalid = refused("invalid");
const unfinished = refused("unfinished");

// Accept only plain data records. No user iterators, accessors or coercion.
export function fields(value, keys) {
  if (!value || typeof value !== "object" || types.isProxy(value) || Array.isArray(value) ||
      ![Object.prototype,null].includes(Object.getPrototypeOf(value)) ||
      Reflect.ownKeys(value).length !== keys.length) throw new TypeError("Expected a data record");
  const copy = Object.create(null);
  for (const key of keys) {
    const desc = Object.getOwnPropertyDescriptor(value,key);
    if (!desc?.enumerable || !Object.hasOwn(desc,"value")) throw new TypeError("Expected an own data field");
    copy[key] = desc.value;
  }
  return copy;
}

// For well-formed scalar strings exact equality is equivalent to equality of
// their strict UTF-8 encodings. No trimming, case folding or normalization.
export function compareProposal(selection, reply) {
  if (arguments.length !== 2 || typeof selection !== "string" || !selection.isWellFormed()) return invalid;
  try {
    const {finish,text} = fields(reply,["finish","text"]);
    if (finish !== "stop") return unfinished;
    if (typeof text !== "string" || !text.isWellFormed()) return invalid;
    return selection === text ? same : different;
  } catch { return invalid; }
}
