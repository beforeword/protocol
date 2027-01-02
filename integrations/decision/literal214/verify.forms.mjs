// Aggregate-only audit. Do not print a source line, a submitted string or an answer key.
import {readFileSync} from "node:fs";
import {isDeepStrictEqual} from "node:util";
import {compareForms,fromHex,toHex} from "./forms.mjs";

function tally() {
  const original=new Set(),normalized=new Map();
  let records=0,roundtrips=0,changed=0;
  return {
    add(text,copy,control) {
      records++;
      if(copy===text) roundtrips++;
      if(control!==text) changed++;
      if(!original.has(text)) {
        original.add(text);
        normalized.set(control,(normalized.get(control)??0)+1);
      }
    },
    report() {
      const collisions=[...normalized.values()].filter(n=>n>1);
      return {records,exact_hex_roundtrips:roundtrips,changed_by_nfc:changed,
        distinct_originals:original.size,distinct_after_nfc:normalized.size,
        distinct_lost:original.size-normalized.size,
        collision_groups:collisions.length,
        originals_in_collision_groups:collisions.reduce((a,b)=>a+b,0)};
    }
  };
}
function audit(path) {
  const decoder=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true});
  const rows=decoder.decode(readFileSync(path)).split("\n");
  if(rows.at(-1)==="") rows.pop();
  if(rows.length!==10000) throw Error("Expected 10000 records");
  const groups={prompt:tally(),probe:tally(),combined:tally()};
  for(const line of rows) {
    let row;
    try {row=JSON.parse(line);} catch {throw Error("Invalid JSONL");}
    for(const field of ["prompt","probe"]) {
      if(!row || !Object.hasOwn(row,field)) throw Error("Missing field");
      const text=row[field];
      const hex=toHex(text),copy=fromHex(hex);
      if(copy!==text || !compareForms(text,copy).equal || toHex(copy)!==hex)
        throw Error("Round trip mismatch");
      // Only this control branch applies NFC to a separate string.
      const control=text.normalize("NFC");
      const diff=compareForms(text,control);
      if(diff.equal!==(text===control)) throw Error("Comparison mismatch");
      groups[field].add(text,copy,control);
      groups.combined.add(text,copy,control);
    }
  }
  return Object.fromEntries(Object.entries(groups).map(([k,v])=>[k,v.report()]));
}
try {
  const args=process.argv.slice(2);
  if(args.length<1 || args.length>2 || (args.length===2 && args[1]!=="--check"))
    throw Error("Expected path and optional --check");
  const result=audit(args[0]);
  if(args[1]==="--check") {
    const stored=JSON.parse(readFileSync(new URL("forms.summary.json",import.meta.url),"utf8"));
    if(!isDeepStrictEqual(result,stored)) throw Error("Aggregate mismatch");
  }
  process.stdout.write(JSON.stringify(result,null,2)+"\n");
} catch {
  console.error("Audit failed. Check the 10000-row UTF-8 JSONL input and optional stored totals.");
  process.exitCode=1;
}
