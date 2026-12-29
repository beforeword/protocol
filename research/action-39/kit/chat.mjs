// Kirill Shebetov · beforeword.xyz · revision 5, local chat preparation only.
import {readFileSync} from "node:fs";
import {types} from "node:util";
import {grammar} from "../../action-36/fields/choices.mjs";
import {failures} from "../../../integrations/decision/bound/failures.mjs";

const freeze = Object.freeze;
const read = file => new TextDecoder("utf-8",{fatal:true,ignoreBOM:true})
  .decode(readFileSync(new URL(file,import.meta.url)));
const operations = ["EXTRACT","REVERSE","REPLACE","HALT"];
const {examples,format} = JSON.parse(read("../examples.json"));
const ordinary = s => typeof s === "string" && s.isWellFormed() && !!s.trim();
const extension = JSON.parse(read("./scope.json"));
if (!Array.isArray(extension) || extension.length!==8 ||
    !extension.every(pair=>Array.isArray(pair) && pair.length===2 &&
      ordinary(pair[0]) && operations.includes(pair[1])))
  throw new TypeError("Invalid follow-up lesson");
const copies = JSON.parse(read("./copies.json"));
const rule = choices => "root ::= "+choices.map(s=>JSON.stringify(s)).join(" | ")+"\n";

if (!ordinary(format) || !/^[^{}]*\{\}[^{}]*$/u.test(format) ||
    !Array.isArray(examples) || !examples.length ||
    !examples.every(pair=>Array.isArray(pair) && pair.length===2 &&
      ordinary(pair[0]) && operations.includes(pair[1])) ||
    !Array.isArray(copies) || copies.length!==6 ||
    !copies.every(pair=>Array.isArray(pair) && pair.length===2 && pair.every(ordinary)))
  throw new TypeError("Invalid teaching examples");
const [prefix,suffix] = format.split("{}");
const present = request => prefix+request+suffix;
const lesson = examples.map(([prompt,reply])=>[present(prompt),reply]);

function chat(name,language,pairs,last,grammar) {
  if (language !== "en" && language !== "ru") throw new TypeError("Select en or ru");
  const messages = [];
  const turn = (role,content) => messages.push(freeze({role,content}));
  turn("system",read("../"+language+"/"+name+".txt"));
  for (const [prompt,reply] of pairs) {
    turn("user",prompt);
    turn("assistant",reply);
  }
  turn("user",last);
  return freeze({messages:freeze(messages),grammar});
}

// Pass only the outer operation request. Source and history stay in the app.
export function operationChat(request,language="en") {
  if (arguments.length > 2 || !ordinary(request)) throw new TypeError("Expected the outer request");
  return chat("operation",language,lesson,present(request),rule(operations));
}

// Separate opt-in selector. Never call this as a retry after HALT.
export function contrastChat(request) {
  if (arguments.length !== 1 || !ordinary(request)) throw new TypeError("Expected the outer request");
  const extra = extension.map(([prompt,answer])=>[present(prompt),answer]);
  return chat("operation","en",lesson.concat(extra),present(request),rule(operations));
}

export function fieldChat(source,language="en") {
  if (arguments.length > 2) throw new TypeError("Expected the original source");
  return chat("field",language,copies,source,grammar(source));
}

export function checkChat(source,evidence,language="en") {
  if (arguments.length < 2 || arguments.length > 3) throw new TypeError("Expected source and evidence");
  const failed = failures(source,evidence);
  const prompt = "Failed checks: ["+failed.map(s=>JSON.stringify(s)).join(", ")+"]\nReturn the decision.";
  return chat("check",language,[],prompt,rule(["HALT","RESUME"]));
}

// Read-only inspection. Submit the original completion to the bound host.
export function label(reply) {
  if (arguments.length !== 1 || !reply || typeof reply !== "object" ||
      types.isProxy(reply) || Array.isArray(reply)) return null;
  const proto = Object.getPrototypeOf(reply);
  if ((proto !== null && proto !== Object.prototype) || Reflect.ownKeys(reply).length !== 2) return null;
  const own = key=>{
    const d = Object.getOwnPropertyDescriptor(reply,key);
    return d?.enumerable && Object.hasOwn(d,"value") ? d.value : null;
  };
  const text = own("text");
  return own("finish") === "stop" && operations.includes(text) ? text : null;
}
