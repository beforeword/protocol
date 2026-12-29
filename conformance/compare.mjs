// Compare bytes and offsets in two implementations of the beforeword/1.0 record layer.
// Run from any directory with Node 18+ and Cargo on PATH. No network access required.
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import * as js from '../core/dist/record.js';

const file = path => fileURLToPath(new URL(path, import.meta.url));
const vectors = JSON.parse(readFileSync(file('../core/vectors.json')));
assert.equal(vectors.format, 1);
assert.equal(vectors.protocol, js.PROTOCOL);
const locales = [
  'ar', 'cs', 'de', 'el', 'en', 'es', 'fr', 'he', 'hi', 'id', 'it', 'ja', 'ko',
  'nl', 'pl', 'pt-BR', 'pt-PT', 'ru', 'sv', 'th', 'tr', 'uk', 'vi', 'zh-Hans', 'zh-Hant'
];
const stats = {
  validFixtures: 0, invalidUTF8: 0, otherRecordErrors: 0, localeFiles: 0,
  validBytes: 0, scalars: 0, spans: 0, lookups: 0
};

function run(command, args, input) {
  const result = spawnSync(command, args, { input, maxBuffer: 32 * 1024 * 1024 });
  if (result.error) throw result.error;
  if (result.status !== 0) throw Error(result.stderr.toString() || String(result.signal));
  return new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(result.stdout);
}

// Ask Cargo for the executable path so custom target directories also work.
const build = run('cargo', [
  'build', '--offline', '--locked', '--manifest-path', file('../core/rust/Cargo.toml'),
  '--example', 'conformance', '--message-format=json-render-diagnostics'
]);
const artifact = build.trimEnd().split('\n').map(line => JSON.parse(line))
  .find(event => event.target?.name === 'conformance' && event.executable);
assert(artifact, 'Missing Rust conformance executable');

function errorText({ code, offset }) {
  return offset === null ? code : code + '@' + offset;
}

function rejects(fn, expected, id) {
  assert.throws(fn, e => e instanceof js.RecordError && e.name === expected.name &&
    e.code === expected.code && e.offset === expected.offset, id);
}

function checkBytes(id, input, fixture) {
  const rust = run(artifact.executable, [], input);
  if (fixture?.error) {
    for (const adapter of [js.beforeword, js.structureOnly, js.compactStructure]) {
      rejects(() => adapter(input), fixture.error, id);
    }
    assert.equal(rust, errorText(fixture.error) + '\n', id);
    stats.invalidUTF8++;
    return;
  }

  const record = js.beforeword(input);
  const structure = js.structureOnly(input);
  const compact = js.compactStructure(input);
  const maps = { record, structure, compact };
  if (fixture) {
    assert.equal(JSON.stringify(maps), JSON.stringify(fixture.expected), id);
    stats.validFixtures++;
  } else {
    stats.localeFiles++;
  }
  const lines = rust.split('\n');
  let cursor = 0;
  for (const [name, map] of Object.entries(maps)) {
    // Strict UTF-8 decoding above and identity here also check key order and escapes.
    assert.equal(lines[cursor++], JSON.stringify(map), id + ' / ' + name);
  }
  assert.deepEqual(js.expandStructure(JSON.parse(lines[2])), structure, id);
  assert.deepEqual(Buffer.from(js.restore(JSON.parse(lines[0]))), input, id);

  const n = record.cells.length;
  stats.validBytes += input.length;
  stats.scalars += n;
  function span(from, to) {
    const expected = js.rangeOf(record, from, to);
    assert.equal(lines[cursor++], JSON.stringify(expected), id + ' / span ' + from + ',' + to);
    stats.spans++;
  }
  span(0, n);
  for (let i = 0; i <= n; i++) {
    span(i, i);
    if (i < n) span(i, i + 1);
  }
  for (const [axis, limit] of [['byte', input.length], ['utf16', record.source.length]]) {
    for (let i = 0; i <= limit + 1; i++) {
      let expected;
      try {
        expected = String(js.boundaryAt(structure, axis, i));
      } catch (error) {
        if (!(error instanceof js.RecordError)) throw error;
        expected = errorText(error);
      }
      assert.equal(lines[cursor++], expected, id + ' / ' + axis + ' ' + i);
      stats.lookups++;
    }
  }
  assert.equal(cursor + 1, lines.length, id + ' / line count');
  assert.equal(lines[cursor], '', id + ' / missing final LF');
}

for (const fixture of vectors.records) {
  assert.match(fixture.hex, /^(?:[0-9a-f]{2})*$/);
  checkBytes(fixture.id, Buffer.from(fixture.hex, 'hex'), fixture);
}

// Invalid JavaScript types and shared buffers are specific to the JS adapter.
// Check all remaining record-layer errors, including corrupt canonical maps.
for (const { id, method, args, source, error } of vectors.errors) {
  let input, params;
  const command = [method];
  if (method === 'fromString' && args[0]?.utf16Units) {
    const text = String.fromCharCode(...args[0].utf16Units);
    params = [text];
    input = Buffer.from(text, 'utf16le');
  } else if (method === 'boundaryAt' || method === 'rangeOf') {
    input = Buffer.from(source);
    params = [js.beforeword(input), ...args];
    command.push(...args.map(String));
  } else if (method === 'restore' || method === 'expandStructure') {
    input = Buffer.from(JSON.stringify(args[0]));
    params = args;
  } else {
    continue;
  }
  rejects(() => js[method](...params), error, id);
  assert.equal(run(artifact.executable, command, input), errorText(error) + '\n', id);
  stats.otherRecordErrors++;
}

for (const locale of locales) {
  const path = 'protocol/' + locale + '.md';
  const input = readFileSync(file('../' + path));
  assert(input.length > 0, path);
  checkBytes(path, input);
}
assert.deepEqual([stats.validFixtures, stats.invalidUTF8, stats.otherRecordErrors,
  stats.localeFiles, new Set(locales).size], [31, 34, 7, 25, 25]);
console.log(JSON.stringify({ passed: true, protocol: js.PROTOCOL, ...stats }));
