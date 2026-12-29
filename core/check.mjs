#!/usr/bin/env node
// Offline conformance checks. Run from any directory with Node 18 or newer.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import * as api from './dist/index.js';
import * as record from './dist/record.js';

const options = process.argv.slice(2);
if (options.length && !(options.length === 1 && options[0] === '--full')) {
  throw Error('Usage: node check.mjs [--full]');
}
const read = path => readFileSync(new URL(path, import.meta.url));
const vectors = JSON.parse(read('./vectors.json'));
assert.equal(vectors.format, 1);
assert.equal(vectors.protocol, record.PROTOCOL);
assert.equal(vectors.transformProtocol, api.TRANSFORM);
for (const [name, value] of Object.entries(record)) assert.equal(api[name], value, name);
const stats = { cases: 0, validUTF8: 0, invalidUTF8: 0, scenarios: 0, states: 0,
  boundaries: 0, otherErrors: 0 };
const seen = new Set();
function run(rows, check) {
  for (const row of rows) {
    assert(row.id && !seen.has(row.id), 'Missing or duplicate ID: ' + row.id);
    seen.add(row.id);
    try {
      check(row);
    } catch (err) {
      console.error('Failed case: ' + row.id);
      throw err;
    }
    stats.cases++;
  }
}

function bytes(hex) {
  assert.match(hex, /^(?:[0-9a-f]{2})*$/);
  return Uint8Array.from(Buffer.from(hex, 'hex'));
}

function compare(actual, expected) {
  assert.deepEqual(actual, expected);
  assert.equal(JSON.stringify(actual), JSON.stringify(expected), 'wire member order');
}

function rejects(call, expected) {
  assert.throws(call, e => {
    assert(e instanceof api[expected.name]);
    assert.equal(e.name, expected.name);
    assert.equal(e.code, expected.code);
    assert.equal(e.offset, expected.offset);
    return true;
  });
}

run(vectors.records, ({ hex, expected, error }) => {
  const input = bytes(hex);
  if (error) {
    assert.equal(expected, undefined);
    for (const adapt of [api.beforeword, api.structureOnly, api.compactStructure, api.openBytes]) {
      rejects(() => adapt(input), error);
    }
    stats.invalidUTF8++;
    return;
  }
  const full = api.beforeword(input);
  const coordinates = api.structureOnly(input);
  const compact = api.compactStructure(input);
  compare(full, expected.record);
  compare(api.fromString(expected.record.source), expected.record);
  compare(coordinates, expected.structure);
  compare(compact, expected.compact);
  compare(api.expandStructure(compact), expected.structure);
  assert(api.isRecordMap(expected.record) && api.isStructureMap(expected.structure) &&
         api.isCompactMap(expected.compact));
  assert.deepEqual(api.restore(JSON.parse(JSON.stringify(full))), input);
  for (const map of [full, coordinates]) {
    for (let n = 0; n <= map.cells.length; n++) {
      const cell = expected.record.cells[n - 1];
      const b = cell?.byteEnd ?? 0;
      const u = cell?.utf16End ?? 0;
      assert.equal(api.boundaryAt(map, 'byte', b), n);
      assert.equal(api.boundaryAt(map, 'utf16', u), n);
      compare(api.rangeOf(map, n, n), {from:n, to:n, byteStart:b, byteEnd:b, utf16Start:u, utf16End:u});
    }
  }
  stats.validUTF8++;
});

run(vectors.transforms, ({ source, hex, actions }) => {
  const original = bytes(hex);
  let session = api.openBytes(original);
  compare(session.record, api.fromString(source));
  assert.equal(actions[0].method, 'open');
  for (const [index, { method, args, expected }] of actions.entries()) {
    const before = session;
    const previous = api.serialize(before);
    if (method === 'open') assert.equal(index, 0);
    else if (method === 'reload') session = api.deserialize(previous);
    else {
      assert(['apply','commit','reset','revert','undo','redo'].includes(method));
      session = api[method](before, ...args);
    }
    assert.equal(api.serialize(before), previous);
    const p = api.project(session);
    compare(p, expected.projection);
    const wire = api.serialize(session);
    assert.equal(wire, JSON.stringify(expected.history));
    assert.equal(session.undoCount, expected.history.cursor);
    assert.equal(session.redoCount, expected.history.steps.length - expected.history.cursor);
    const reopened = api.deserialize(wire);
    assert.equal(api.serialize(reopened), wire);
    compare(api.project(reopened), p);
    assert.deepEqual(api.originalBytes(session), original);
    assert.deepEqual(api.originalBytes(reopened), original);
    for (const axis of ['source', 'view']) {
      const bounds = expected.boundaries[axis];
      assert.equal(bounds.length, [...(axis === 'source' ? source : p.text)].length + 1);
      for (const [offset, value] of bounds.entries()) {
        compare(api.mapBoundary(p, axis, offset), value);
        stats.boundaries++;
      }
    }
    stats.states++;
  }
  stats.scenarios++;
});

// Invalid UTF-16 is represented as explicit code units so vectors.json itself
// contains only Unicode scalar strings. Shared storage has a separate byte tag.
function decode(value) {
  if (Array.isArray(value)) return value.map(decode);
  if (value === null || typeof value !== 'object') return value;
  if (Object.hasOwn(value, 'utf16Units')) return String.fromCharCode(...value.utf16Units);
  if (Object.hasOwn(value, 'sharedHex')) {
    const input = bytes(value.sharedHex);
    const shared = new Uint8Array(new SharedArrayBuffer(input.length));
    shared.set(input);
    return shared;
  }
  return Object.fromEntries(Object.entries(value).map(([k, v]) => [k, decode(v)]));
}

run(vectors.errors, ({ source, setup, method, args, error }) => {
  let s = source === undefined ? null : api.openText(source);
  if (setup) s = api.apply(s, ...setup);
  const previous = s && api.serialize(s);
  const params = decode(args);
  if (s) {
    if (method === 'mapBoundary') params.unshift(api.project(s));
    else if (method === 'boundaryAt' || method === 'rangeOf') params.unshift(s.record);
    else params.unshift(s);
  }
  rejects(() => api[method](...params), error);
  if (s) assert.equal(api.serialize(s), previous);
  stats.otherErrors++;
});

assert.deepEqual([stats.cases, stats.validUTF8, stats.invalidUTF8, stats.scenarios, stats.states,
  stats.otherErrors], [100, 31, 34, 7, 48, 28], 'incomplete fixture set');
console.log(JSON.stringify({ passed: true, ...stats }));

if (options.includes('--full')) {
  if (Number(process.versions.node.split('.')[0]) < 20) {
    throw Error('The original tests require Node 20+ for Array.prototype.toReversed and Web Crypto.');
  }
  for (const [a, b] of [
    ['dist/index.js','dist/record.js'], ['dist/index.d.ts','dist/record.d.ts'], ['src/index.ts','src/record.ts']
  ]) assert.deepEqual(read('./wave64/' + a), read('./' + b), 'Wave 64 copy differs: ' + b);
  const tests = ['wave64/test/compact.test.mjs','wave64/test/contract.test.mjs',
    'wave64/test/unicode.test.mjs','test/history.test.mjs','test/transform.test.mjs'];
  const outcome = spawnSync(process.execPath, ['--test', '--test-concurrency=1', ...tests], {
    cwd: fileURLToPath(new URL('.', import.meta.url)), stdio: 'inherit'
  });
  if (outcome.error) throw outcome.error;
  if (outcome.status !== 0) throw Error('Original suites failed: ' + (outcome.signal ?? outcome.status));
}
