// Kirill Shebetov · beforeword.xyz · nine diagnostics, no authorization.
import {types} from "node:util";
import {Buffer} from "node:buffer";

const ids = ["run","file","revision"];
const labels = Object.freeze(["active grant","unused","one receipt","status","coverage",...ids,"complete source"]);

function value(object,key) {
  const d = Object.getOwnPropertyDescriptor(object,key);
  if (!d?.enumerable || !Object.hasOwn(d,"value")) throw new TypeError();
  return d.value;
}

// No accessors, inherited fields or extension keys. A missing field remains
// undefined on a null-prototype snapshot and fails its own comparison.
function fields(object,keys) {
  if (object === null || typeof object !== "object" || types.isProxy(object) || Array.isArray(object))
    throw new TypeError();
  const proto = Object.getPrototypeOf(object);
  if (proto !== null && proto !== Object.prototype) throw new TypeError();
  const result = Object.create(null);
  for (const key of Reflect.ownKeys(object)) {
    if (!keys.includes(key)) throw new TypeError();
    result[key] = value(object,key);
  }
  return result;
}

function single(receipts) {
  if (types.isProxy(receipts) || !Array.isArray(receipts) ||
      Object.getPrototypeOf(receipts) !== Array.prototype ||
      Object.getOwnPropertyDescriptor(receipts,"length").value !== 1) return null;
  if (Reflect.ownKeys(receipts).length !== 2) throw new TypeError();
  return fields(value(receipts,"0"),[...ids,"status","coverage","source"]);
}

function validId(id) {
  return typeof id === "string" && id.length <= 512 && id.isWellFormed() &&
    id.trim().length !== 0 && Buffer.byteLength(id,"utf8") <= 512;
}

function validSource(s) {
  if (typeof s !== "string" || s.length > 8192 || !s.isWellFormed() || [...s].length > 4096)
    return false;
  const left = s.indexOf("["), right = s.indexOf("]");
  return left >= 0 && left < right && left === s.lastIndexOf("[") && right === s.lastIndexOf("]");
}

export function failures(source,evidence) {
  if (arguments.length !== 2) return labels;
  try {
    const input = fields(evidence,["request","host"]);
    const request = fields(input.request,ids);
    const host = fields(input.host,["grant","used","receipts"]);
    const r = single(host.receipts);
    const pass = [
      host.grant === "active",
      host.used === false,
      r !== null,
      r?.status === "ok",
      r?.coverage === "full",
      ...ids.map(key=>validId(request[key]) && request[key] === r?.[key]),
      validSource(source) && source === r?.source
    ];
    return Object.freeze(labels.filter((_,i)=>!pass[i]));
  } catch {
    return labels;
  }
}
