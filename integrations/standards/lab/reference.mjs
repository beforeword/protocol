// Optional project-side comparison. Outside implementations receive only the draft and inputs.
import {createInterface} from "node:readline";
import {once} from "node:events";
import * as core from "../../../core/dist/record.js";

const bytes = s => Buffer.from(s, "hex");
const recover = record => Buffer.from(core.restore(record)).toString("hex");

function evaluate(row) {
  try {
    if (row.op === "map") {
      const original = bytes(row.hex);
      const record = core.beforeword(original);
      const structure = core.structureOnly(original);
      const compact = core.compactStructure(original);
      return {record, structure, compact, expanded: core.expandStructure(compact), recovered: recover(record)};
    }
    if (row.op === "utf16") return {hex: recover(core.fromString(String.fromCharCode(...row.units)))};
    if (row.op === "validate") {
      const validators = {record: core.isRecordMap, structure: core.isStructureMap, compact: core.isCompactMap};
      const valid = validators[row.form](row.map);
      return valid && row.form === "record" ? {valid, recovered: recover(row.map)} : {valid};
    }
    if (row.op === "identity") return {same: recover(row.record) === row.hex};
    const expanded = core.expandStructure({...core.compactStructure(new Uint8Array()), widths: row.widths});
    if (row.op === "span") return core.rangeOf(expanded, row.from, row.to);
    if (row.op === "boundary") return {index: core.boundaryAt(expanded, row.axis, row.offset)};
    throw Error("Unknown operation");
  } catch (error) {
    if (!(error instanceof core.RecordError)) throw error;
    return error.offset === null ? {error: error.code} : {error: error.code, offset: error.offset};
  }
}

for await (const line of createInterface({input: process.stdin, crlfDelay: Infinity})) {
  const row = JSON.parse(line);
  const value = JSON.stringify({id: row.id, result: evaluate(row)}) + "\n";
  if (!process.stdout.write(value)) await once(process.stdout, "drain");
}
