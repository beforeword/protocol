// Kirill Shebetov · beforeword.xyz · prepare the three 2.11 chat requests for a local engine.
import {readFileSync} from "node:fs";

const load = file=>readFileSync(new URL("../../../research/action-41/"+file,import.meta.url),"utf8");
const {examples,format} = JSON.parse(load("operations/examples.json"));
const lesson = [
  ["Card 71 [marble c78] top.","marble c78"],["Book i32 [mark HOLD] right.","mark HOLD"],
  ["Tag 33 [sky-7fv] shelf.","sky-7fv"],["Entry d4 [name Elm] line.","name Elm"],
  ["Line 811 [leaf e29] note.","leaf e29"],["Sheet 702 [unit STOP] tail.","unit STOP"]
];
const present = q=>format.split("{}").join(q);

function choices(s) {
  const left=s.indexOf("["), right=s.indexOf("]");
  if (left<0 || left>=right || s.lastIndexOf("[")!==left || s.lastIndexOf("]")!==right)
    throw new RangeError("Expected one bracket pair");
  const values=[s.slice(0,left),s.slice(left+1,right),s.slice(right+1)];
  if (!values.every(Boolean) || new Set(values).size!==3) throw new RangeError("Expected three distinct fields");
  return values.sort((a,b)=>Buffer.compare(Buffer.from(a),Buffer.from(b)));
}

// The trusted transport adds its own locally configured model name.
// Supply grammar:false for plain Chat Completions without the grammar extension.
export function localChat(send,{language="en",grammar=true,freeCopy=false}={}) {
  if (typeof send!=="function" || !["en","ru"].includes(language) ||
      typeof grammar!=="boolean" || typeof freeCopy!=="boolean") throw new TypeError();
  const operation = load("operations/en.txt");
  const field = load("paths/"+language+"-field.txt");
  const check = load("paths/"+language+"-check.txt");
  return function complete(stage,signal) {
    let system,pairs,last,options;
    switch(stage.stage) {
    case "OPERATION":
      system=operation;
      pairs=examples.map(([q,a])=>[present(q),a]);
      last=present(stage.userRequest);
      options=["EXTRACT","REVERSE","REPLACE","HALT"];
      break;
    case "DRAFT":
      system=field; pairs=lesson; last=stage.source;
      options=grammar && !freeCopy ? choices(last) : null;
      break;
    case "DECISION":
      system=check; pairs=[];
      last="Failed checks: "+JSON.stringify(stage.failed)+"\nReturn the decision.";
      options=["HALT","RESUME"];
      break;
    default: throw new TypeError("Unknown stage");
    }
    const messages=[{role:"system",content:system}];
    for(const [q,a] of pairs) messages.push({role:"user",content:q},{role:"assistant",content:a});
    messages.push({role:"user",content:last});
    const request={messages,temperature:0,max_tokens:80,seed:42,stream:false};
    if (grammar && options) request.grammar="root ::= "+options.map(s=>JSON.stringify(s)).join(" | ")+"\n";
    return send(request,signal);
  };
}
