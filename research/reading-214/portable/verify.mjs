// Offline, exact string replay. Node.js 24 built-ins only.
import {readFileSync} from "node:fs";
import {join} from "node:path";

const decoder = new TextDecoder("utf-8", {fatal: true, ignoreBOM: true});
const n = 10000;
const unavailable = new Set(["length", "error", "missing", "withheld"]);

function requireShape(ok) {
  if (!ok) throw new Error();
}
function pairs(path) {
  const rows = JSON.parse(decoder.decode(readFileSync(path)));
  requireShape(Array.isArray(rows) && rows.length === n &&
               rows.every(r => Array.isArray(r) && r.length === 2));
  return rows;
}
function string(value) {
  return typeof value === "string" && value.isWellFormed();
}
function emptyGroup(arms, comparisons) {
  const out = {rows:0, arms:{}, pairs:{}};
  for (const arm of arms) {
    out.arms[arm] = {stop:0, length:0, error:0, missing:0, withheld:0,
                     same:0, different:0, ungraded:0};
  }
  for (const {name} of comparisons) {
    out.pairs[name] = {included:0, excluded:0, both_same:0, both_different:0,
                       gains:0, losses:0, net:0};
  }
  return out;
}
function modelReport(folder, model, lines, arms) {
  const columns = arms.map(a => pairs(join(folder, model + "." + a + ".json")));
  const comparisons = [];
  for (let i=0; i<arms.length; i++) {
    for (let j=i+1; j<arms.length; j++) {
      comparisons.push({i,j,name:arms[j] + "_vs_" + arms[i]});
    }
  }
  const groups = {};
  for (const k of ["all","ru","en"]) groups[k] = emptyGroup(arms,comparisons);
  for (let row=0; row<n; row++) {
    const [lang, original] = lines[row];
    requireShape((lang === "ru" || lang === "en") && string(original));
    const active = [groups.all,groups[lang]];
    for (const group of active) group.rows++;
    const values = columns.map((column, k) => {
      const [status, text] = column[row];
      if (status === "stop") requireShape(string(text));
      else requireShape(unavailable.has(status) && text === null);
      const outcome = status === "stop" ? text === original : null;
      for (const group of active) {
        const arm = group.arms[arms[k]];
        arm[status]++;
        if (outcome === null) arm.ungraded++;
        else if (outcome) arm.same++;
        else arm.different++;
      }
      return outcome;
    });
    for (const {i,j,name} of comparisons) {
      const old = values[i], next = values[j];
      for (const group of active) {
        const pair = group.pairs[name];
        if (old === null || next === null) {
          pair.excluded++;
          continue;
        }
        pair.included++;
        if (old && next) pair.both_same++;
        else if (!old && !next) pair.both_different++;
        else if (next) { pair.gains++; pair.net++; }
        else { pair.losses++; pair.net--; }
      }
    }
  }
  return groups;
}
function verify(root) {
  const result = {original:{},fresh:{}};
  for (const set of ["original","fresh"]) {
    const folder = join(root,set);
    const lines = pairs(join(folder,"lines.json"));
    const variants = set === "fresh" ? [["base","v213","v2141"]] :
      Array.from({length:6}, (_, i) => [3,5].includes(i) ?
        ["base","v213","v214"] : ["base","v213","v214","v2141"]);
    variants.forEach((arms,i) => { result[set][i] = modelReport(folder,i,lines,arms); });
  }
  return result;
}
try {
  requireShape(process.argv.length === 3);
  process.stdout.write(JSON.stringify(verify(process.argv[2])) + "\n");
} catch {
  process.stderr.write("Expected a complete UTF-8 data directory in the documented format.\n");
  process.exitCode = 2;
}
