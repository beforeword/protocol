import assert from 'node:assert/strict';
import { openText, apply, project, undo, redo, serialize, deserialize,
         originalBytes, compactStructure, rangeOf } from '../dist/index.js';

const source = "Я 🌊\r\n";
const initial = openText(source);
const bytes = originalBytes(initial);
const wave = rangeOf(initial.record, 2, 3);
const edited = apply(initial, {kind:"replace", from:2, to:3, value:"字"});
const saved = serialize(undo(edited));
const reopened = deserialize(saved);
const replayed = redo(reopened);

assert.equal(project(reopened).text, source);
assert.equal(project(replayed).text, "Я 字\r\n");
assert.deepEqual(originalBytes(replayed), new TextEncoder().encode(source));
console.log(JSON.stringify({
  source,
  widths: compactStructure(bytes).widths,
  wave,
  variant: project(replayed).text,
  originalHex: Buffer.from(originalBytes(replayed)).toString("hex")
}, null, 2));
