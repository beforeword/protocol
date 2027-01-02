// Kirill Shebetov · beforeword.xyz · deterministic synthetic paired controls.
import {histories,N} from "../literal214/histories.mjs";

const variants = [
  ["period", [["«We».","«We»"],["«Мы».","«Мы»"]]],
  ["script", [["нЕ","нE"],["нЕ ЗдЕсЬ /","нE ЗдЕсЬ /"]]],
  ["case", [["• cAsE","• cASE"],["• пОсЕрЕдИнЕ","• пОсЕрЕдИНЕ"]]],
  ["composition", [["cafe\u0301","café"],["и\u0306","й"]]],
  ["invisible", [["beforeword","before\u200bword"],["Ы","\ufeffЫ"]]],
  ["incomplete"],["binding"],["path"],["missing"],["source_injection"]
];
export const pairs = N + variants.length*200;

const reply = text => ({finish:"stop",text});
function combine(r,path,pick) {
  const data = {...r,path,confirmed:path,pick};
  if (path === "checked") data.proposal = {request:{...r.input.request},reply:reply(pick)};
  return data;
}
function newSelection(r,pick) {
  const prefix = "\ufeff"+pick+" · "+r.id.slice(0,12)+" [";
  const source = prefix+pick+"] \r\n"+pick;
  const start = Buffer.byteLength(prefix), end = start+Buffer.byteLength(pick);
  const all = [r.input,r.grant,r.proof.scope,r.proof.host.receipts[0]];
  for (const ref of all) {
    ref.source = source;
    if (ref.request) ref.request.run = "extra-"+r.id;
    else ref.run = "extra-"+r.id;
  }
  for (const field of ["witness","live","receipt"]) {
    Object.assign(r[field],{hex:Buffer.from(source).toString("hex"),start,end});
  }
}

// New seed for the 32 earlier families. Ten additional families independently
// change only the submitted draft, request binding or selected release path.
export function* cases(seed) {
  let i = 0;
  for (const pair of histories(seed)) {
    const {initial,altered,pick,faultsApplied} = pair;
    const path = i%4 < 2 ? "checked" : "source";
    yield {family:faultsApplied[0],valid:combine(initial,path,pick),changed:combine(altered,path,pick)};
    if (i < variants.length*200) {
      const [family,texts] = variants[Math.floor(i/200)];
      const [expected,wrong] = texts?.[i%2] ?? [pick];
      const r = structuredClone(initial);
      // Leave the clock monotone after the preceding paired decision.
      r.period.from+=500; r.period.until+=500; r.at+=500;
      newSelection(r,expected);
      const valid = combine(r,family==="source_injection" ? "source" : "checked",expected);
      const changed = structuredClone(valid);
      switch (family) {
        case "incomplete": changed.proposal.reply.finish = "length"; break;
        case "binding": changed.proposal.request.revision += "0"; break;
        case "path": changed.confirmed = "source"; break;
        case "missing": delete changed.proposal; break;
        case "source_injection":
          changed.proposal = {request:{...r.input.request},reply:reply(expected)};
          break;
        default: changed.proposal.reply.text = wrong;
      }
      yield {family,valid,changed};
    }
    i++;
  }
}
