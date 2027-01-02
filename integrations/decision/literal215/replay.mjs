// Kirill Shebetov · beforeword.xyz · offline comparison only, no local release.
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {compareProposal} from "./comparison.mjs";

const digest = bytes => createHash("sha256").update(bytes).digest("hex");
const blank = () => ({rows:0,same:0,different:0,stop:0,ungraded:0,length:0,error:0,missing:0,withheld:0});
const decode = bytes => JSON.parse(new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(bytes));
const pair = row => Array.isArray(row) && row.length === 2;
const literal = x => typeof x === "string" && x.isWellFormed();
const unavailable = new Set(["length","error","missing","withheld"]);

function replay(inputs,outputs) {
  const lines = decode(inputs), replies = decode(outputs);
  if (!Array.isArray(lines) || !Array.isArray(replies) || !lines.length ||
      lines.length !== replies.length) throw new TypeError();
  const result = {
    scope:"comparison-only",lines_sha256:digest(inputs),replies_sha256:digest(outputs),
    all:blank(),ru:blank(),en:blank()
  };
  for (let i=0;i<lines.length;i++) {
    if (!pair(lines[i]) || !pair(replies[i])) throw new TypeError();
    const [lang,source] = lines[i], [finish,text] = replies[i];
    if ((lang!=="ru" && lang!=="en") || !literal(source) ||
        !(finish==="stop" ? literal(text) : unavailable.has(finish) && text===null)) throw new TypeError();
    const comparison = compareProposal(source,{text,finish});
    for (const bucket of [result.all,result[lang]]) {
      bucket.rows++;
      bucket[finish]++;
      if (finish !== "stop") bucket.ungraded++;
      else if (comparison.match) bucket.same++;
      else if (comparison.reason==="different") bucket.different++;
      else throw new TypeError();
    }
  }
  return result;
}

try {
  if (process.argv.length!==4) throw new TypeError();
  const report = replay(readFileSync(process.argv[2]),readFileSync(process.argv[3]));
  process.stdout.write(JSON.stringify(report)+"\n");
} catch {
  process.stderr.write("Expected two aligned, nonempty UTF-8 arrays. Run node replay.mjs lines.json replies.json\n");
  process.exitCode = 2;
}
