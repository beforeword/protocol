// Kirill Shebetov · beforeword.xyz · pure comparison shared by stdio and the local gateway.
import {Buffer} from "node:buffer";

function scalarText(s) {
  return typeof s === "string" && s.length <= 8192 && s.isWellFormed() && [...s].length <= 4096;
}

export function inspectCopy(source, candidate) {
  if (!scalarText(source) || !scalarText(candidate)) throw new TypeError("Expected scalar text");
  const left = source.indexOf("["), right = source.indexOf("]");
  if (left<0 || left>=right || left!==source.lastIndexOf("[") || right!==source.lastIndexOf("]"))
    throw new RangeError("Expected one bracket pair");
  const original = source.slice(left+1,right);
  return Object.freeze({
    authority:"none", equal:original===candidate,
    fieldBytes:Buffer.byteLength(original), candidateBytes:Buffer.byteLength(candidate)
  });
}
