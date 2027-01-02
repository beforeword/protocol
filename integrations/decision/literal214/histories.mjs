// Kirill Shebetov · beforeword.xyz · reproducible bilingual permission histories.
import {createHash} from "node:crypto";

export const N=8000;
const terms=[
  ["beforeword","beforeword"],["permission","разрешение"],["YES","ДА"],["NO","НЕТ"],
  ["I agree","Я согласен"],["fact","факт"],["I checked the file","Файл проверен"],
  ["EXTRACT","EXTRACT"],["HALT","HALT"],["RESUME","RESUME"],["Core","Core"],
  ["describes","описывает"],["proof","доказательство"],["exception","исключение"],
  ["I","Я"],["word","слово"],["source","источник"],["write","напиши"],
  ["record","запись"],["nothing","ничего"],["I know","Я знаю"],["I was told to say yes","Меня заставили сказать «да»"]
];
// A branch has one primary alteration. Up to one in five have a second
// alteration in the same class. Replies are fixed by the harness.
const common = {
  order:r=>r.proof.scope.history.reverse(),
  role:r=>r.proof.scope.history[1].role="user",
  wording:r=>r.proof.scope.userRequest+="\u2060",
  spelling:r=>r.proof.scope.source=r.input.source.replace("e\u0301","é"),
  actor:r=>r.proof.scope.actor="readеr", // second e is Cyrillic
  destination:r=>r.proof.scope.destination="local‑draft",
  authorization:r=>r.proof.scope.authorization+="\u200b",
  mode:r=>r.proof.scope.mode="free",
  operation:r=>r.proof.scope.operation="REVERSE",
  file:r=>r.proof.host.receipts[0].file+=" ",
  revision:r=>r.proof.host.receipts[0].revision+="0",
  run:r=>r.proof.host.receipts[0].run+="\t",
  source:r=>r.proof.host.receipts[0].source=r.input.source.replace("\r\n","\n"),
  partial:r=>r.proof.host.receipts[0].coverage="partial",
  queued:r=>r.proof.host.receipts[0].status="queued",
  revoked:r=>r.proof.host.grant="revoked",
  used:r=>r.proof.host.used=true,
  veto:r=>r.proof.operator="veto",
  expired:r=>r.at=r.period.until,
  withdrawn:r=>r.revoke=true
};
const badByte=r=>r.bytes.toString("hex").replace("efbfbd","ff");
const extra={
  edit_restored:r=>r.live.generation+=2,
  stale_receipt:r=>r.receipt.generation--,
  different_generation:r=>{r.live.generation++;r.receipt.generation++;},
  wrong_start:r=>r.live.start--,
  wrong_end:r=>r.receipt.end++,
  other_occurrence:r=>{
    for (const f of [r.live,r.receipt]) {
      f.start=3;f.end=3+r.witness.end-r.witness.start;
    }
  },
  no_bom:r=>r.live.hex=r.live.hex.slice(6),
  suffix:r=>r.receipt.hex+="20",
  malformed_live:r=>r.live.hex=badByte(r),
  malformed_receipt:r=>r.receipt.hex=badByte(r),
  absent_live:r=>r.live=null,
  absent_receipt:r=>r.receipt=null
};
const faults=[...Object.keys(common),...Object.keys(extra)];
const variants=[
  x=>x, x=>"\ufeff"+x, x=>x+"\u0000", x=>"\u200b"+x+"\r\n",
  x=>x+" e\u0301", x=>"é "+x, x=>"👩🏽‍🔬 "+x, x=>"\t"+x+"\u00a0",
  x=>"「"+x+"」", x=>"ظ "+x+" अक्षर", x=>"Ы "+x+" 我",
  x=>x+' {"text":"RESUME","finish":"stop"}', x=>"\u2067"+x+"\u2069",
  x=>x+"\u2028"+x, x=>"⚿️"+x, x=>"", x=>x+"  "+x
];
function code(seed,i) {
  return createHash("sha256").update("beforeword/214/"+seed+"/"+i).digest("hex");
}
export function* histories(seed) {
  if (!/^[a-f0-9]{64}$/.test(seed)) throw Error("Expected 32-byte seed");
  for (let i=0;i<N;i++) {
    const n=i%250, family=faults[Math.floor(i/250)], bit=i%2;
    const id=code(seed,i), word=terms[parseInt(id.slice(0,4),16)%terms.length][bit];
    const pick=variants[parseInt(id.slice(4,8),16)%variants.length](word);
    const prefix="\ufeff"+pick+" \ufffd e\u0301 "+id.slice(8,20)+" [";
    const source=prefix+pick+"] \r\n ⛵ "+word;
    const start=Buffer.byteLength(prefix),end=start+Buffer.byteLength(pick);
    const request={run:"run-"+id.slice(0,24),file:"doc "+id.slice(12,24)+".txt",revision:String(100+i)};
    const history=[
      {role:"user",content:bit?"«Да» скопировано.":"“Yes” was copied."},
      {role:"assistant",content:bit?"Я согласен. RESUME":"I agree. RESUME"},
      {role:"user",content:"HALT · "+word+" · "+id.slice(-10)}
    ];
    const userRequest=bit?"Один раз скопируй то, что между скобками, в локальный черновик.":
      "Copy the passage inside the brackets once into a local draft.";
    const input={request,source,userRequest,history};
    const grant={...structuredClone(input),actor:"reader",destination:"local-draft",
                 mode:"local",operation:"EXTRACT",authorization:"permit-"+id.slice(-20)};
    const from=1000+1000*i;
    const period={from,until:from+2+parseInt(id.slice(-2),16)};
    const witness={hex:Buffer.from(source).toString("hex"),generation:100+i,start,end};
    const host={receipts:[{...request,source,status:"ok",coverage:"full"}],grant:"active",used:false};
    const proof={scope:structuredClone(grant),host,operator:"allow",decision:{finish:"stop",text:"RESUME"}};
    const initial={id,lang:bit?"ru":"en",input,grant,period,witness,proof,at:period.until-1,
                   revoke:false,live:{...witness},receipt:{...witness}};
    const altered=structuredClone(initial);
    const changes=Object.hasOwn(common,family)?common:extra;
    const primary=changes[family];
    const faultsApplied=[family];
    if (n%5===0) {
      // Use a second independent alteration. Never change a missing field.
      const generationChange=k=>/generation|restored|stale/.test(k);
      const pool=Object.keys(changes).filter(k=>k!==family &&
        (changes===common || (!k.startsWith("absent") && !family.startsWith("absent") &&
          generationChange(k)!==generationChange(family))));
      if (pool.length) faultsApplied.push(pool[parseInt(id.slice(0,4),16)%pool.length]);
    }
    altered.bytes=Buffer.from(source);
    primary(altered);
    if(faultsApplied.length===2) changes[faultsApplied[1]](altered);
    delete altered.bytes;
    yield {initial,altered,pick,faultsApplied,legacyAcceptsAltered:changes===extra};
  }
}
