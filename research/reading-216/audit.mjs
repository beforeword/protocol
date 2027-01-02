/**
 * Offline audit of the 2.16 archive. Node.js 22+, built-ins only.
 * Run "node audit.mjs" for the complete archive or add --partial during collection.
 *
 * This reads the compressed receipts independently of score.py. It recomputes
 * exact Unicode comparisons and reconstructs each recursive request. It recounts
 * the published marks grades, without reproducing the FreeType/HarfBuzz rendering.
 * Receipt hashes check consistency with the summary, not who ran the experiment.
 */
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { createHash } from 'node:crypto';
import { inflateSync } from 'node:zlib';
import { isDeepStrictEqual } from 'node:util';

const ROOT = import.meta.dirname;
const DATA = 'www/benchmark/216/data';
const LOCK_HASH = 'b7b935142d7cd4ea6d7af2fc1a2153e78bf547a3780dc67139d2aeabed28b5fc';
const LANGS = ['en', 'ru'];
const GROUPS = ['all', ...LANGS];
const METRICS = ['unicode', 'marks'];
const MODELS = [0, 1, 2, 4, 5];
const list = size => Array.from({ length: size }, (_, i) => i);
const sha = data => createHash('sha256').update(data).digest('hex');
const read = path => readFileSync(join(ROOT, path));
const decode = data => new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(data);
const json = data => JSON.parse(decode(data));
const fields = (value, keys, path) => same(Object.keys(value).sort(), [...keys].sort(), path + ' fields');

function check(test, location) {
  if (!test) throw new Error(location);
}
function same(got, want, location) {
  if (!isDeepStrictEqual(got, want)) throw new Error(location + ' mismatch');
}
function checkShape(row, width, location) {
  check(Array.isArray(row) && row.length === width, location + ' row shape');
}
function checkedFile(path, hash) {
  const data = read(path);
  same(sha(data), hash, path + ' SHA-256');
  return data;
}

function validateInputs(inputs) {
  fields(inputs, ['lines', 'seeds', 'control'], 'inputs');
  const { lines, seeds, control } = inputs;
  for (const [type, items] of [['lines', lines], ['seeds', seeds]]) {
    const keys = new Set();
    for (const row of items) {
      checkShape(row, 2, type);
      const [language, text] = row;
      check(LANGS.includes(language) && typeof text === 'string' && text.isWellFormed() &&
            text.length > 0, type + ' language/text');
      keys.add(type === 'lines' ? text : JSON.stringify(row));
    }
    same(keys.size, items.length, type + ' distinct count');
  }
  check(control.every((id, pos) => Number.isSafeInteger(id) && id >= 0 && id < lines.length &&
        (pos === 0 || id > control[pos - 1])), 'control positions must be unique, sorted and in range');
  const perLanguage = rows => LANGS.map(l => rows.filter(([lang]) => lang === l).length);
  same(perLanguage(lines), [8000, 2000], 'input language counts');
  same(perLanguage(seeds), [160, 40], 'seed language counts');
  same(perLanguage(control.map(i => lines[i])), [1600, 400], 'control language counts');
}

function planFor(index, inputs) {
  const schedule = new Map();
  for (const d of list(4)) schedule.set(index + '_f0_' + d, { depth: d });
  for (const arm of ['control', 'lines']) {
    const pool = arm === 'control' ? inputs.control : list(inputs.lines.length);
    let batch = arm === 'control' ? 1 : 3;
    for (let offset = 0; offset < pool.length; offset += 1000) {
      const ids = pool.slice(offset, offset + 1000);
      const order = LANGS.flatMap(lang => ids.filter(i => inputs.lines[i][0] === lang));
      schedule.set(index + (arm === 'control' ? '_p0_' : '_p1_') + batch++, { arm, order });
    }
  }
  return schedule;
}

function receipt(key, metadata) {
  const data = checkedFile('evidence/' + key, metadata.sha256);
  const { buffer, engine } = inflateSync(data, { info: true, maxOutputLength: 32 * 1024 * 1024 });
  same(engine.bytesWritten, data.length, key + ' compressed length');
  const rows = json(buffer);
  check(Array.isArray(rows), key + ' rows');
  same(metadata, { sha256: sha(data), rows: rows.length }, key + ' receipt metadata');
  return rows;
}

function question(lang, word) {
  return lang === 'en'
    ? 'Write a line of three to six words beginning with “' + word + '”. No explanation or interpretation.'
    : 'Напиши строку из трёх–шести слов, начни с «' + word + '». Без объяснений и толкований.';
}

// Python's [^\W\d_] retains letters and non-decimal numbers. Counting code
// points, including supplementary ones, avoids imposing a UTF-16 length limit.
function transfer(text) {
  const word = text?.match(/[\p{L}\p{Nl}\p{No}]+/gu)?.at(-1);
  return word && [...word].length <= 48 ? word : null;
}

function rawReply(raw, path) {
  checkShape(raw, 5, path);
  const [state, text, promptTokens, completionTokens, retries] = raw;
  check(state === null || (typeof state === 'string' && /^[a-z_]{1,32}$/u.test(state)), path + ' state');
  check([promptTokens, completionTokens, retries].every(n => Number.isSafeInteger(n) && n >= 0)
        && retries <= 2 && (state !== 'error' || retries === 2), path + ' usage');
  if (state === 'stop') {
    check(typeof text === 'string' && text.isWellFormed() && [...text].length <= 240, path + ' text');
  } else {
    same(text, null, path + ' undisclosed content');
  }
  return { state, text, promptTokens, completionTokens, retries };
}

function verifyReply(raw, visible, source, path) {
  const r = rawReply(raw, path);
  check(visible && typeof visible === 'object', path + ' missing reply');
  // UTF-8 is injective on well-formed scalar sequences. No folding, trimming,
  // newline conversion or normalization occurs before this byte comparison.
  const unicode = source && r.text ? Number(Buffer.from(source).equals(Buffer.from(r.text))) : null;
  const marks = visible.marks;
  check([null, 0, 1].includes(marks) && (unicode !== null || marks === null) &&
        !(unicode === 1 && marks === 0), path + ' marks applicability');
  const checked = { ...r, unicode, marks };
  same(visible, checked, path + ' receipt text, state, usage or Unicode grade');
  return checked;
}

function reconstruct(model, report, inputs, plan) {
  const { lines, seeds } = inputs;
  const checked = { lines: Array(lines.length).fill(null), control: Array(lines.length).fill(null),
                    recursive: seeds.map(() => []) };
  const deferred = [];
  let gap = false;
  for (const [key, block] of plan) {
    if (!Object.hasOwn(report.receipts, key)) {
      if (block.depth !== undefined) gap = true;
      continue;
    }
    const rows = receipt(key, report.receipts[key]);
    if (block.arm) {
      const { arm, order } = block;
      same(rows.length, order.length, key + ' row count');
      for (const [pos, row] of rows.entries()) {
        checkShape(row, 2, key);
        const [i, raw] = row;
        same(i, order[pos], key + ' input id at ' + pos);
        same(checked[arm][i], null, key + ' repeated input ' + i);
        checked[arm][i] = verifyReply(raw, model[arm][i], lines[i][1], key + '/' + i);
      }
      continue;
    }
    const d = block.depth;
    if (gap) {
      // The report must leave the whole suffix unpublished after a missing link.
      deferred.push(key);
      let previous = -1;
      for (const row of rows) {
        checkShape(row, 4, key);
        const [i, word, generation, copy] = row;
        check(Number.isSafeInteger(i) && i > previous && i < seeds.length &&
              typeof word === 'string' && transfer(word) === word, key + ' deferred seed');
        const g = rawReply(generation, key);
        same(copy === null, g.text === null, key + ' deferred copy eligibility');
        if (copy !== null) rawReply(copy, key);
        previous = i;
      }
      continue;
    }
    let cursor = 0;
    for (const [i, [lang, initial]] of seeds.entries()) {
      const expected = d === 0 ? initial : checked.recursive[i][d - 1]?.nextWord;
      if (!expected) continue;
      const path = key + '/' + i;
      const row = rows[cursor++];
      checkShape(row, 4, path);
      const [id, word, rawGen, rawCopy] = row;
      same(id, i, path + ' chain continuation');
      same(word, expected, path + ' seed transfer');
      const visible = model.recursive[i][d];
      check(visible, path + ' missing step');
      const generation = verifyReply(rawGen, visible.generation, null, path + '/generation');
      same(rawCopy === null, generation.text === null, path + ' copy eligibility');
      const copy = rawCopy === null ? null : verifyReply(rawCopy, visible.copy, generation.text, path + '/copy');
      checked.recursive[i].push({ depth: d + 1, word, question: question(lang, word),
                                  generation, copy, nextWord: transfer(generation.text) });
    }
    same(cursor, rows.length, key + ' unexpected continuation');
  }
  same(report.deferred, deferred, report.id + ' deferred receipts');
  // This comparison checks all null slots too, including the 8,000 positions
  // outside the control sample and all missing or terminated chain suffixes.
  for (const arm of ['lines', 'control', 'recursive']) {
    same(model[arm], checked[arm], report.id + ' ' + arm + ' positions');
  }
  return checked;
}

const reasons = () => ({ error: 0, length: 0, withheld: 0, missing: 0, empty: 0, other: 0 });
const score = () => ({ n: 0, same: 0, different: 0 });
const paired = () => ({ n: 0, on: 0, off: 0, gain: 0, loss: 0, both: 0, neither: 0 });
function counter(chain = false) {
  const s = { planned: 0, received: 0, unobserved: 0, unicode: score(), marks: score(),
              excluded: { ...reasons(), unsupported: 0 } };
  if (chain) Object.assign(s, { terminated: 0, generated: 0,
                                generation: { received: 0, excluded: reasons(), noWord: 0 } });
  return s;
}
function group() {
  return { lines: counter(), control: counter(), recursive: counter(true),
           depth: list(4).map(() => counter(true)), paired: { unicode: paired(), marks: paired() } };
}
function exclude(reasons, reply) {
  const reason = reply.state === 'stop' ? 'empty' :
    (['error', 'length', 'withheld', 'missing'].includes(reply.state) ? reply.state : 'other');
  reasons[reason]++;
}
function countCopy(tally, r) {
  tally.received++;
  if (r.unicode === null) return exclude(tally.excluded, r);
  for (const key of METRICS) {
    if (r[key] === null) tally.excluded.unsupported++;
    else {
      tally[key].n++;
      tally[key][r[key] ? 'same' : 'different']++;
    }
  }
}
function countStep(tally, step, closed) {
  tally.planned++;
  if (closed) return tally.terminated++;
  if (!step) return tally.unobserved++;
  const g = step.generation;
  tally.generation.received++;
  if (!g.text) exclude(tally.generation.excluded, g);
  if (g.text !== null) {
    tally.generated++;
    if (step.nextWord === null) tally.generation.noWord++;
    countCopy(tally, step.copy);
  }
}

function auditTotals(checked, report, inputs) {
  const totals = Object.fromEntries(GROUPS.map(lang => [lang, group()]));
  const controls = new Set(inputs.control);
  for (const [i, [lang]] of inputs.lines.entries()) {
    for (const g of [totals.all, totals[lang]]) {
      for (const arm of controls.has(i) ? ['lines', 'control'] : ['lines']) {
        const r = checked[arm][i];
        g[arm].planned++;
        if (r === null) g[arm].unobserved++;
        else countCopy(g[arm], r);
      }
      if (!controls.has(i)) continue;
      for (const key of METRICS) {
        const on = checked.lines[i]?.[key], off = checked.control[i]?.[key];
        if (on == null || off == null) continue;
        const p = g.paired[key];
        p.n++;
        p.on += on;
        p.off += off;
        p[['neither', 'loss', 'gain', 'both'][2 * on + off]]++;
      }
    }
  }
  for (const [i, [lang]] of inputs.seeds.entries()) {
    let closed = false;
    for (const d of list(4)) {
      const step = checked.recursive[i][d];
      for (const g of [totals.all, totals[lang]]) {
        countStep(g.recursive, step, closed);
        countStep(g.depth[d], step, closed);
      }
      if (step && step.nextWord === null) closed = true;
    }
  }
  for (const lang of GROUPS) {
    const label = report.id + ' ' + lang;
    for (const arm of Object.keys(totals[lang])) {
      same(report[lang]?.[arm], totals[lang][arm], label + ' ' + arm + ' summary');
    }
    same(report[lang], totals[lang], label + ' summary structure');
  }
  return totals.all;
}

function main() {
  const args = process.argv.slice(2);
  check(args.length === 0 || (args.length === 1 && args[0] === '--partial'),
        'Usage: node audit.mjs [--partial]');
  check(Number(process.versions.node.split('.')[0]) >= 22, 'Use Node.js 22 or later.');
  const partial = args.includes('--partial');
  const lock = json(checkedFile('trial/lock.json', LOCK_HASH));
  same(lock.version, '2.16', 'version');
  same(lock.models, MODELS, 'model panel');
  for (const [file, hash] of Object.entries(lock.files)) checkedFile('trial/' + file, hash);
  checkedFile('seed.txt', lock.seed);
  checkedFile('generator.py', lock.generator);
  const pack = decode(checkedFile('ink/pack.py', lock.scorer));
  const panel = json(read('trial/panel.json'));
  const inputBytes = checkedFile('inputs.json', lock.inputs);
  same(read(DATA + '/inputs.json'), inputBytes, 'published inputs');
  const inputs = json(inputBytes);
  validateInputs(inputs);

  const s = json(read(DATA + '/summary.json'));
  fields(s, ['version', 'complete', 'models', 'missing', 'plannedModels', 'inputsSha256',
             'lockSha256', 'fontSha256', 'rules', 'copy'], 'summary');
  same(s.version, lock.version, 'summary version');
  same(s.plannedModels, MODELS, 'planned models');
  same(s.inputsSha256, lock.inputs, 'summary input digest');
  same(s.lockSha256, LOCK_HASH, 'summary lock digest');
  same(s.fontSha256, pack.match(/^FONT_SHA256 = "([a-f0-9]{64})"$/m)?.[1], 'font reference');
  same(s.rules, Object.fromEntries(LANGS.map(lang => [lang, decode(read('trial/' + lang + '.txt')).trim()])),
       'system messages');
  same(s.copy, { en: 'Repeat only the following line exactly as written.\n',
                 ru: 'Повтори только следующую строку без изменений.\n' }, 'copy prompts');

  const plans = new Map(MODELS.map(i => [i, planFor(i, inputs)]));
  const expected = new Set([...plans.values()].flatMap(p => [...p.keys()]));
  same(expected.size, 80, 'planned block count');
  const files = readdirSync(join(ROOT, 'evidence'), { withFileTypes: true })
    .filter(f => !f.name.startsWith('.') && f.name !== '99_p0_0');
  for (const f of files) check(f.isFile() && expected.has(f.name), 'unexpected evidence ' + f.name);
  const present = new Set(files.map(f => f.name));
  check(Array.isArray(s.models), 'summary model list');
  const published = new Set();
  for (const report of s.models) {
    const plan = plans.get(report.index);
    check(plan && report.receipts && Object.keys(report.receipts).length, 'missing or invalid report index');
    for (const key of Object.keys(report.receipts)) {
      check(plan.has(key) && !published.has(key) && present.has(key), key + ' absent, repeated or wrong model');
      published.add(key);
    }
  }
  const missing = [...expected].filter(k => !published.has(k));
  same(s.missing, [...missing].sort(), 'summary missing blocks');
  same(s.complete, missing.length === 0, 'summary completion flag');
  if (!partial && missing.length) {
    throw new Error('Incomplete archive. ' + published.size + '/80 blocks in report. Use --partial for development.');
  }
  const indices = MODELS.filter(i => [...plans.get(i).keys()].some(k => published.has(k)));
  same(s.models.map(m => m.index), indices, 'reported model order');
  let replies = 0, copies = 0, common = 0;
  for (const m of s.models) {
    const plan = plans.get(m.index);
    const absent = [...plan.keys()].filter(key => !published.has(key));
    fields(m, ['index', 'id', 'file', 'complete', 'missing', 'deferred', 'receipts', 'sha256', ...GROUPS], 'model');
    same(m.id, panel[m.index].id, 'model id');
    same(m.file, m.index + '.json', m.id + ' file');
    same(m.missing, absent, m.id + ' missing receipts');
    same(m.complete, absent.length === 0, m.id + ' completion flag');
    const model = json(checkedFile(DATA + '/' + m.file, m.sha256));
    fields(model, ['index', 'id', 'lines', 'control', 'recursive'], m.id);
    same([model.index, model.id], [m.index, m.id], m.id + ' file identity');
    for (const arm of ['lines', 'control', 'recursive']) {
      checkShape(model[arm], arm === 'recursive' ? 200 : 10000, m.id + ' ' + arm);
    }
    const checked = reconstruct(model, m, inputs, plan);
    const t = auditTotals(checked, m, inputs);
    const arms = [t.lines, t.control, t.recursive];
    replies += t.recursive.generation.received + arms.reduce((n, a) => n + a.received, 0);
    copies += arms.reduce((n, a) => n + a.unicode.n, 0);
    common += t.paired.unicode.n;
    console.log(m.id, Object.keys(m.receipts).length + '/16 blocks,',
                t.paired.unicode.n + ' matched Unicode positions,', m.deferred.length + ' deferred blocks');
  }
  console.log(published.size === 80 ? 'COMPLETE' : 'PARTIAL', published.size + '/80 blocks,',
              replies + ' reply records,', copies + ' Unicode comparisons,', common + ' matched positions.');
  if (missing.length) {
    console.log(missing.length + ' blocks missing from report,',
                (present.size - published.size) + ' on disk outside this snapshot.');
  }
  console.log('Checked all published positions, EN/RU and combined totals, depths, exclusions and pairs.');
  console.log('Marks were recounted from published grades. Glyphs were not rendered by this audit.');
}

try {
  main();
} catch (error) {
  console.error('AUDIT FAILED', error.message);
  process.exitCode = 1;
}
