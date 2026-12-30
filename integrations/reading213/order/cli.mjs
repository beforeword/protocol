#!/usr/bin/env node
// Kirill Shebetov · beforeword.xyz
// One result per input row. A malformed envelope or display sets exit code 2.
import { once } from 'node:events';
import { stdin, stdout, stderr } from 'node:process';
import { choose, chooseChecked, encodeChoice, reverseOrder } from './index.mjs';

const args = process.argv.slice(2);
const responses = args.includes('--responses');
const checked = args.includes('--checked');
if (args.length !== Number(responses) + Number(checked)) {
  stderr.write('Usage: beforeword-order-local [--responses] [--checked]\n');
  process.exit(2);
}
const fields = (responses ? 4 : 3) + (checked ? 2 : 0);
const decide = checked ? chooseChecked : choose;

// JSON.parse collapses duplicate keys. On syntactically valid JSON only,
// walk strings and braces to reject ambiguous objects, including escaped keys.
function uniqueKeys(source) {
  const stack = [];
  for (let i = 0; i < source.length; i++) {
    if (source[i] === '{') stack.push(new Set());
    if (source[i] === '}') stack.pop();
    if (source[i] !== '"') continue;
    const start = i;
    while (source[++i] !== '"') {
      if (source[i] === '\\') i++;
    }
    let j = i + 1;
    while (j < source.length && /\s/.test(source[j])) j++;
    if (source[j] === ':') {
      const key = JSON.parse(source.slice(start, i + 1));
      const keys = stack.at(-1);
      if (keys.has(key)) throw new TypeError();
      keys.add(key);
    }
  }
}

function observe(response) {
  if (response === null || typeof response !== 'object' || Array.isArray(response) ||
      response.error != null || !Object.hasOwn(response, 'choices') ||
      !Array.isArray(response.choices) || response.choices.length !== 1) return null;
  const [choice] = response.choices;
  if (choice == null || (Object.hasOwn(choice, 'index') && choice.index !== 0)) return null;
  return encodeChoice(choice);
}

function evaluate(source) {
  const row = JSON.parse(source);
  if (!Array.isArray(row) || row.length !== fields) throw new TypeError();
  const reverse = reverseOrder(row[0]);
  if (!responses) return [reverse, decide(...row.slice(1))];
  if (reverse !== row[2]) throw new RangeError();
  uniqueKeys(source);
  const values = [observe(row[1]), observe(row[3])];
  if (checked) {
    for (const item of row.slice(4)) values.push(observe(item)?.[0] ?? null);
  }
  return [...values, decide(...values)];
}

async function* lines(input) {
  let parts = [];
  for await (const chunk of input) {
    let start = 0;
    for (;;) {
      const end = chunk.indexOf(10, start);
      if (end === -1) break;
      parts.push(chunk.subarray(start, end));
      yield Buffer.concat(parts);
      parts = [];
      start = end + 1;
    }
    if (start < chunk.length) parts.push(chunk.subarray(start));
  }
  if (parts.length) yield Buffer.concat(parts);
}

const utf8 = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true });
let rowNumber = 0;
for await (const raw of lines(stdin)) {
  rowNumber++;
  let output;
  try {
    output = evaluate(utf8.decode(raw));
  } catch {
    output = Array(responses ? fields - 1 : 2).fill(null);
    process.exitCode = 2;
    if (!stderr.write('Invalid input at row ' + rowNumber + '\n')) await once(stderr, 'drain');
  }
  if (!stdout.write(JSON.stringify(output) + '\n')) await once(stdout, 'drain');
}
