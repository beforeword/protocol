/**
 * beforeword 2.17.1. Offline audit with Node.js 24 and no external packages.
 * Run node follow/check.mjs for a published archive or node follow/check.mjs --partial
 * while collecting receipts. This never runs the model or Python scorer.
 *
 * Unicode grades are computed directly from the frozen source and raw final
 * text. Marks totals are recounted from published per-position grades. No
 * font rendering is done here. Checksums compare local archive contents.
 */
import { readFileSync, existsSync, readdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join } from 'node:path';
import { inflateSync } from 'node:zlib';
import { isDeepStrictEqual } from 'node:util';

const ROOT = join(import.meta.dirname, '..');
const WEB = 'www/benchmark/217/data/follow';
const LOCK = '0452f2aad06ee7a4cf7831901f6e6957f0ca21f64a0eebfb0b691f5e9e35007e';
const MODELS = [0, 1, 2, 4, 5];
const LANG = ['en', 'ru'];
const FAMILIES = ['equations', 'numbers', 'quotation', 'child', 'self'];
const MODES = [0, 1, 2, 3];
const METRICS = ['unicode', 'marks'];
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const decode = bytes => new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes);
const parse = bytes => JSON.parse(decode(bytes));
const present = name => existsSync(join(ROOT, name));
const read = name => readFileSync(join(ROOT, name));
const count = (rows, predicate) => rows.reduce((total, row) => total + Number(predicate(row)), 0);

function check(ok, message) {
  if (!ok) throw new Error(message);
}
function eq(got, expected, path) {
  check(isDeepStrictEqual(got, expected), path + ' mismatch');
}
function checked(name, expected) {
  const raw = read(name);
  eq(sha(raw), expected, name + ' SHA-256');
  return raw;
}
function width(row, n, path) {
  check(Array.isArray(row) && row.length === n, path + ' expected ' + n + ' entries');
}
function names(folder) {
  if (!present(folder)) return [];
  return readdirSync(join(ROOT, folder), { withFileTypes: true }).filter(e => !e.name.startsWith('.')).map(e => {
    check(e.isFile(), folder + '/' + e.name + ' must be a file');
    return e.name;
  }).sort();
}

function loadStudy() {
  const lock = parse(checked('follow/lock.json', LOCK));
  eq(lock.version, '2.17.1', 'version');
  for (const [file, digest] of Object.entries(lock.files)) checked(file, digest);
  checked('follow/seed.txt', lock.seed);
  const panel = parse(read('trial/panel.json'));
  const { lines, control } = parse(checked('follow/inputs.json', lock.inputs));
  const original = parse(checked('inputs.json', lock.original));
  width(original.lines, 10000, '2.17 source rows');
  width(original.control, 2000, '2.17 controls');
  // Preserve original control order for f3. The new control ids are independent.
  const old = original.control.map(i => [i, original.lines[i][0], original.lines[i][1]]);
  // NFKC is solely a corpus disjointness test. The pinned EN/RU repertoire
  // admits ordinary lowercase as full case folding. Grades use raw bytes.
  const seen = new Set();
  for (const [, text] of [...original.lines, ...lines]) {
    const key = text.normalize('NFKC');
    check(!/[^a-zA-Zа-яА-ЯёЁ]/u.test(key.replace(/[^\p{L}]/gu, '')), 'unexpected alphabet');
    seen.add(key.toLowerCase());
  }
  eq(seen.size, 20000, 'distinct 2.17 and 2.17.1 lines after the holdout exclusion');
  width(lines, 10000, 'new lines');
  width(control, 2000, 'control ids');
  width(old, 2000, 'replay lines');
  const current = lines.map((line, id) => {
    width(line, 3, 'source ' + id);
    const [lang, text, family] = line;
    check(LANG.includes(lang) && typeof text === 'string' && text.isWellFormed() &&
          text.length && FAMILIES.includes(family), 'invalid source ' + id);
    return { id, lang, text, family };
  });
  eq(new Set(current.map(r => r.text)).size, current.length, 'distinct new lines');
  const subset = control.map((id, pos) => {
    check(Number.isInteger(id) && current[id] && (!pos || control[pos - 1] < id),
          'invalid or repeated control id at ' + pos);
    return current[id];
  });
  const replay = old.map((line, pos) => {
    width(line, 3, 'legacy position ' + pos);
    const [id, lang, text] = line;
    check(Number.isInteger(id) && id >= 0 && id < 10000 && LANG.includes(lang) &&
          typeof text === 'string' && text.length && text.isWellFormed(), 'invalid legacy item ' + pos);
    return { id, lang, text };
  });
  eq(new Set(replay.map(r => r.id)).size, replay.length, 'distinct legacy ids');
  for (const lang of LANG) {
    const n = lang === 'en' ? 1600 : 400;
    eq(count(replay, r => r.lang === lang), n, lang + ' replay allocation');
    for (const family of FAMILIES) {
      const choose = r => r.lang === lang && r.family === family;
      eq(count(current, choose), n, lang + ' ' + family + ' allocation');
      eq(count(subset, choose), n / 5, lang + ' ' + family + ' controls');
    }
  }
  const rules = Object.fromEntries(LANG.map(l => [l, decode(read('follow/' + l + '.txt')).trim()]));
  const mechanical = Object.fromEntries(LANG.map(l => [l, rules[l].split('. ').slice(3).join('. ')]));
  const assignment = [subset, subset, current, replay];
  const plan = new Map();
  for (const index of MODELS) {
    for (const arm of MODES) {
      const rows = assignment[arm];
      for (let start = 0; start < rows.length; start += 1000) {
        const batch = rows.slice(start, start + 1000);
        const key = index + '_f' + arm + '_' + (start / 1000);
        // Group within a block by language, preserving the original id order.
        plan.set(key, { index, arm, rows: LANG.flatMap(lang => batch.filter(r => r.lang === lang)) });
      }
    }
  }
  eq(plan.size, 80, 'possible receipt count');
  return { lock, panel, old, rules, mechanical, assignment, plan };
}

function record(raw, expected, where) {
  width(raw, 6, where);
  const [id, state, text, promptTokens, completionTokens, retries] = raw;
  eq(id, expected.id, where + ' source id or ordering');
  check(state === null || (typeof state === 'string' && /^[a-z_]{1,32}$/u.test(state)), where + ' invalid state');
  check([promptTokens, completionTokens, retries].every(n => Number.isSafeInteger(n) && n >= 0)
        && retries <= 2 && (state !== 'error' || retries === 2), where + ' usage or retry count');
  if (state === 'stop') {
    check(typeof text === 'string' && text.isWellFormed() && [...text].length <= 64 &&
          !/[\r\n]|<\||\|>|\[INST\]|<think|<analysis/u.test(text), where + ' invalid final text');
  } else {
    eq(text, null, where + ' non-final text');
  }
  // UTF-8 encoding is injective for well-formed Unicode scalar sequences.
  // Do not trim, normalize, fold case, parse expressions or collapse spaces.
  const unicode = text ? Number(Buffer.from(expected.text).equals(Buffer.from(text))) : null;
  return { state, text, promptTokens, completionTokens, retries, unicode };
}

function readEvidence(study) {
  const receipts = new Map();
  for (const key of names('follow/evidence')) {
    if (key === '99_p0_0' || key === '99_f0_0') continue; // Transport probe outside the panel.
    const block = study.plan.get(key);
    check(block, 'unexpected block ' + key);
    const raw = read('follow/evidence/' + key);
    const { buffer, engine } = inflateSync(raw, { info: true, maxOutputLength: 32 * 1024 * 1024 });
    eq(engine.bytesWritten, raw.length, key + ' compressed length');
    const rows = parse(buffer);
    width(rows, block.rows.length, key);
    const records = rows.map((r, i) => record(r, block.rows[i], key + '/' + i));
    receipts.set(key, { sha256: sha(raw), rows: rows.length, records });
  }
  return receipts;
}

function readRuns(study, receipts, partial) {
  const approved = new Set();
  for (const file of names('follow/runs').filter(s => s.endsWith('.json'))) {
    const job = parse(read('follow/runs/' + file));
    // A completed prefix survives a job timeout. Only this logged job and
    // its 15 delivered blocks are valid. Final coverage still requires all 16.
    const timedOut = file==='2-0.json' && job.job==='6b38ba3e8ed4b5948fa579c6' &&
      job.stage==='ERROR' && job.status_message==='Job timeout' &&
      job.model_index===2 && job.receipts.length===15;
    if (job.stage !== 'COMPLETED' && !timedOut) {
      check(partial, file + ' incomplete job in final archive');
      continue;
    }
    check(MODELS.includes(job.model_index) && Array.isArray(job.receipts),
          file + ' model index or receipt list');
    const seen = new Set();
    for (const row of job.receipts) {
      width(row, 3, file + ' receipt');
      const [key, digest, n] = row;
      const expected = study.plan.get(key);
      check(expected && expected.index === job.model_index && !seen.has(key) && !approved.has(key),
            file + ' unexpected or repeated key ' + key);
      seen.add(key);
      eq(n, expected.rows.length, file + ' ' + key + ' row count');
      check(typeof digest === 'string' && /^[0-9a-f]{64}$/u.test(digest), file + ' receipt SHA-256');
      if (partial && !receipts.has(key)) continue;
      eq(receipts.get(key)?.sha256, digest, file + ' ' + key + ' receipt SHA-256');
      approved.add(key);
    }
  }
  return approved;
}

function matchFields(published, calculated, path) {
  check(published && typeof published === 'object', path + ' absent');
  for (const [field, value] of Object.entries(calculated)) {
    if (typeof value === 'object' && value !== null) matchFields(published[field], value, path + '.' + field);
    else eq(published[field], value, path + '.' + field);
  }
}

function compareModel(study, model, metadata, covered, receipts) {
  eq(model.index, metadata.index, 'model index');
  if ('id' in model) eq(model.id, metadata.id, 'model name');
  width(model.arms, 4, metadata.id + ' arms');
  const data = MODES.map(() => Array(10000).fill(null));
  for (const key of covered) {
    const block = study.plan.get(key);
    const raw = receipts.get(key);
    check(raw, 'missing evidence/' + key);
    for (const [pos, source] of block.rows.entries()) {
      const id = source.id, arm = block.arm, expected = raw.records[pos];
      const visible = model.arms[arm]?.[id];
      const at = key + ' source ' + id;
      check(visible && data[arm][id] === null, at + ' missing or repeated record');
      const marks = visible.marks;
      check([null, 1, 0].includes(marks) && (expected.unicode !== null || marks === null) &&
            !(expected.unicode === 1 && marks === 0), at + ' invalid marks grade');
      const rec = { ...expected, marks };
      eq(visible, rec, at + ' final text, usage or grade');
      data[arm][id] = rec;
    }
  }
  for (const arm of MODES) {
    width(model.arms[arm], 10000, metadata.id + ' f' + arm);
    for (const [id, r] of data[arm].entries()) {
      if (r === null && model.arms[arm][id] !== null) {
        throw new Error(metadata.id + ' f' + arm + ' unassigned record ' + id);
      }
    }
  }
  return data;
}

function armTotals(rows, data, arm) {
  const result = { planned: rows.length, received: 0, unicode: { n: 0, same: 0, different: 0 },
                   marks: { n: 0, same: 0, different: 0 } };
  const exclusions = { error: 0, length: 0, withheld: 0, missing: 0, empty: 0, other: 0, unsupported: 0 };
  for (const { id } of rows) {
    const reply = data[arm][id];
    if (reply === null) continue;
    result.received++;
    if (reply.unicode === null) {
      const reason = reply.state === 'stop' ? 'empty' :
        (['error', 'length', 'withheld', 'missing'].includes(reply.state) ? reply.state : 'other');
      exclusions[reason]++;
    } else if (reply.marks === null) exclusions.unsupported++;
    for (const metric of METRICS) {
      const value = reply[metric];
      if (value === null) continue;
      result[metric].n++;
      result[metric][value === 1 ? 'same' : 'different']++;
    }
  }
  eq(result.marks.n + Object.values(exclusions).reduce((sum, n) => sum + n, 0), result.received,
     'f' + arm + ' exclusion accounting');
  eq(result.marks.n + exclusions.unsupported, result.unicode.n, 'f' + arm + ' Unicode coverage');
  return { result, exclusions };
}

function pairs(rows, data, baseline, metric) {
  // Intersect graded source ids separately per metric. Positions where only
  // one arm has a final answer contribute to its coverage, never to a gain.
  const graded = arm => new Set(rows.filter(({ id }) => data[arm][id]?.[metric] != null).map(r => r.id));
  const common = graded(2).intersection(graded(baseline));
  const exact = arm => new Set([...common].filter(id => data[arm][id][metric] === 1));
  const withRule = exact(2), base = exact(baseline);
  return { n: common.size, on: withRule.size, off: base.size,
           gain: withRule.difference(base).size, loss: base.difference(withRule).size,
           both: withRule.intersection(base).size, neither: common.size - withRule.union(base).size };
}

function summarize(study, metadata, data) {
  for (const lang of ['all', ...LANG]) {
    const path = metadata.id + ' ' + lang;
    const group = metadata[lang];
    width(group?.arms, 4, path + ' statistics');
    const byArm = study.assignment.map((items, arm) =>
      (metadata.replayOnly && arm !== 3) ? [] : items.filter(r => lang === 'all' || r.lang === lang));
    for (const arm of MODES) {
      const received = group.arms[arm];
      const { result, exclusions } = armTotals(byArm[arm], data, arm);
      const name = path + ' f' + arm;
      matchFields(received, result, name);
      if ('unobserved' in received) eq(received.unobserved, result.planned - result.received, name + ' unobserved');
      eq(received.excluded, exclusions, name + ' exclusion counts');
    }
    const quotes = byArm.map((rows, arm) => count(rows, ({ id, text }) => {
      const r = data[arm][id];
      return Boolean(r && r.unicode === 0 && r.text === '"' + text + '"');
    }));
    eq(group.quotation, quotes, path + ' added outer U+0022 counts');
    eq(Object.keys(group.groups).sort(), [...FAMILIES].sort(), path + ' family names');
    for (const family of FAMILIES) {
      const subset = byArm[2].filter(r => r.family === family);
      const { result, exclusions } = armTotals(subset, data, 2);
      eq(group.groups[family], { ...result, excluded: exclusions }, path + ' f2 ' + family);
    }
    for (const baseline of [0, 1]) {
      const key = baseline + '2';
      for (const metric of METRICS) {
        matchFields(group.pairs?.[key]?.[metric], pairs(byArm[baseline], data, baseline, metric),
                    path + ' f' + key + ' ' + metric + ' matched pairs');
      }
    }
  }
}

function audit(partial) {
  const study = loadStudy();
  const receipts = readEvidence(study);
  const approved = readRuns(study, receipts, partial);
  console.log('Frozen 2.17.1 files verified. 20,000 distinct lines across both editions.');
  console.log('10,000 new inputs, 2,000 matched controls, 2,000 original controls for replay.');
  console.log(receipts.size + ' raw blocks, ' + approved.size + ' with matching logged receipts.');
  if (!present(WEB + '/summary.json')) {
    check(partial, 'missing published summary');
    console.log('PARTIAL. Published totals and output comparisons are pending.');
    return;
  }
  const s = parse(read(WEB + '/summary.json'));
  check(typeof s.complete === 'boolean' && Array.isArray(s.models) && Array.isArray(s.missing),
        'invalid summary structure');
  checked(WEB + '/inputs.json', study.lock.inputs);
  const legacy = read(WEB + '/legacy.json');
  eq(parse(legacy), study.old, '2.17 control ids, languages, exact text and order');
  if ('originalSha256' in s) eq(s.originalSha256, study.lock.original, 'original 2.17 input digest');
  const systems = Object.fromEntries(LANG.map(l => [l,
    ['', study.mechanical[l], study.rules[l], study.rules[l]]]));
  matchFields(s, { version: study.lock.version, lockSha256: LOCK,
    inputsSha256: study.lock.inputs, legacySha256: sha(legacy) }, 'summary');
  eq(s.rules, systems, 'four system messages');
  eq(s.copy, { en: 'Repeat only the following line exactly as written.\n',
               ru: 'Повтори только следующую строку без изменений.\n' }, 'user message prefixes');
  const seats = parse(read('follow/seats.json'));
  for (const [index, mode] of Object.entries(seats)) {
    check(MODELS.map(String).includes(index) && ['full', 'replay'].includes(mode),
          'unexpected model assignment in seats.json');
  }
  check(partial || s.complete, 'incomplete report, use --partial during collection');
  check(!s.complete || s.models.length > 0, 'empty complete report');
  const missing = new Set(s.missing);
  eq(missing.size, s.missing.length, 'unique missing blocks');
  const selected = new Set();
  const assigned = new Set();
  const published = new Set();
  for (const m of s.models) {
    const index = m.index;
    check(MODELS.includes(index) && !selected.has(index), 'invalid or repeated model index');
    selected.add(index);
    eq(m.id, study.panel[index].id, 'panel name at ' + index);
    eq(m.file, index + '.json', m.id + ' data filename');
    check(Object.hasOwn(seats, index), m.id + ' not listed in seats.json');
    eq(m.replayOnly, seats[index] === 'replay', m.id + ' replay flag');
    const covered = [];
    for (const [key, block] of study.plan) {
      if (block.index !== index || (m.replayOnly && block.arm !== 3)) continue;
      assigned.add(key);
      if (missing.has(key)) continue;
      check(receipts.has(key), 'missing evidence for reported block ' + key);
      check(partial || approved.has(key), 'no matching completed run record for ' + key);
      published.add(key);
      covered.push(key);
    }
    const raw = parse(checked(WEB + '/' + m.file, m.sha256));
    const verified = compareModel(study, raw, m, covered, receipts);
    summarize(study, m, verified);
    const sizes = m.all.arms.map(a => a.unicode.n + '/' + a.planned).join(' ');
    const overview = ['02', '12'].map(k => {
      const pair = m.all.pairs[k].unicode;
      return k + ' n=' + pair.n + ' +' + pair.gain + ' -' + pair.loss;
    });
    console.log(m.id, 'Unicode graded/assigned', sizes, 'pairs', ...overview);
  }
  eq(missing, assigned.difference(published), 'missing assigned receipts');
  if (s.complete) {
    eq(missing.size, 0, 'complete report missing receipts');
    eq(published.difference(approved).size, 0, 'complete report awaiting run receipts');
  }
  const unlisted = MODELS.filter(i => !selected.has(i));
  const pending = published.difference(approved);
  const other = new Set(receipts.keys()).difference(published);
  const unscoredSeats = new Set(Object.keys(seats).map(Number)).difference(selected);
  if (!partial) {
    eq(unscoredSeats.size, 0, 'assigned models missing from report');
    eq(pending.size, 0, 'published receipts without completed runs');
    eq(other.size, 0, 'unreported receipt files');
  }
  console.log((s.complete && !pending.size && !other.size && !unscoredSeats.size ? 'COMPLETE' : 'PARTIAL') +
              ' ' + published.size + '/' + assigned.size + ' assigned blocks checked. ' +
              pending.size + ' pending run records. ' + other.size + ' outside this report.');
  if (unlisted.length) console.log('Unreported panel indices', unlisted.join(', '));
  if (published.size) {
    console.log('Verified Unicode grades, language coverage and paired totals. Marks tallies use published grades.');
  } else {
    console.log('Verified the empty report structure and allocation. No reply records were scored.');
  }
}

try {
  check(Number(process.versions.node.split('.')[0]) >= 24, 'Use Node.js 24 or later.');
  const args = process.argv.slice(2);
  check(!args.length || (args.length === 1 && args[0] === '--partial'), 'Usage: node follow/check.mjs [--partial]');
  audit(args.length === 1);
} catch (error) {
  console.error('AUDIT FAILED', error.message);
  process.exitCode = 1;
}
