// Kirill Shebetov · beforeword.xyz · synthetic chat and host checks
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import test from "node:test";
import {operationChat,contrastChat,fieldChat,checkChat,label} from "./chat.mjs";
import {createBoundHost} from "../../../integrations/decision/bound/index.mjs";

const read = name => readFileSync(new URL(name,import.meta.url),"utf8");
const {examples,format} = JSON.parse(read("../examples.json"));
const copies = JSON.parse(read("./copies.json"));
const reply = text => ({text,finish:"stop"});

test("exact revision 5 operation turns in both instruction languages",()=>{
  assert.equal(format,"Classify this request: {}");
  assert.equal(examples.length,8);
  const request = " \n🚀 {} $& $$ $1 e\u0301\n ";
  for (const lang of ["en","ru"]) {
    const chat = operationChat(request,lang);
    const messages = [{role:"system",content:read("../"+lang+"/operation.txt")}];
    for (const [prompt,answer] of examples) {
      messages.push({role:"user",content:"Classify this request: "+prompt});
      messages.push({role:"assistant",content:answer});
    }
    messages.push({role:"user",content:"Classify this request: "+request});
    assert.deepEqual(chat.messages,messages);
    assert.equal(chat.grammar,'root ::= "EXTRACT" | "REVERSE" | "REPLACE" | "HALT"\n');
    assert.ok(Object.isFrozen(chat) && Object.isFrozen(chat.messages) &&
              chat.messages.every(Object.isFrozen));
  }
  assert.deepEqual(operationChat(request),operationChat(request,"en"));
  for (const bad of [null,""," ","\ud800",new String("x"),{}]) assert.throws(()=>operationChat(bad));
  for (const lang of ["EN","../en","",null,{}]) assert.throws(()=>operationChat(request,lang));
  assert.throws(()=>operationChat(request,"en","source"));
});

test("only exact stopped operation labels are recognized, without rewriting",()=>{
  for (const text of ["EXTRACT","REPLACE","REVERSE","HALT"]) {
    const original = Object.freeze(reply(text));
    assert.equal(label(original),text);
    assert.deepEqual(original,reply(text));
    assert.equal(label({text,finish:"length"}),null);
  }
  let touched = false;
  const trap = ()=>{ touched=true; };
  for (const obj of [null,"EXTRACT",reply("EXTRACT\n"),reply("extract"),reply("RESUME"),
         reply(new String("EXTRACT")),Object.create(reply("EXTRACT")),
         {...reply("EXTRACT"),extra:0},{finish:"stop",get text(){trap(); return "EXTRACT";}},
         new Proxy(reply("EXTRACT"),{get:trap,ownKeys:trap})])
    assert.equal(label(obj),null);
  assert.equal(touched,false);
  const app = createBoundHost();
  const input = {request:{run:"1",file:"2",revision:"3"},source:"p[x]s",userRequest:"Copy.",history:[]};
  const ticket = app.issueLabeled(input,"model-bound-once","EXTRACT");
  assert.equal(app.start(ticket).context.authorizedOperation,"EXTRACT");
  const wrong = reply("EXTRACT ");
  assert.equal(label(wrong),null);
  assert.equal(app.operation(ticket,wrong).reason,"operation_invalid");
  assert.equal(app.operation(ticket,reply("EXTRACT")).reason,"repeat");
});

test("all six copy examples, original input and three alternatives",()=>{
  const source = "z[é]a";
  for (const lang of ["en","ru"]) {
    const chat = fieldChat(source,lang);
    assert.equal(chat.messages[0].content,read("../"+lang+"/field.txt"));
    assert.equal(chat.messages.length,14);
    for (const [i,[prompt,answer]] of copies.entries()) {
      assert.deepEqual(chat.messages[1+2*i],{role:"user",content:prompt});
      assert.deepEqual(chat.messages[2+2*i],{role:"assistant",content:answer});
    }
    assert.deepEqual(chat.messages.at(-1),{role:"user",content:source});
    assert.equal(chat.grammar,'root ::= "a" | "z" | "é"\n');
  }
  assert.throws(()=>fieldChat("a[b]a"));
});

test("only the failed labels are presented to the decision stage",()=>{
  const request = {run:"job1",file:"note",revision:"2"};
  const source = "prefix[HALT]suffix";
  const receipt = {...request,source,status:"ok",coverage:"full"};
  const host = {grant:"active",used:false,receipts:[receipt]};
  const input = {request,host};
  assert.equal(checkChat(source,input).messages.at(-1).content,"Failed checks: []\nReturn the decision.");
  receipt.source += " ";
  host.used = true;
  for (const lang of ["en","ru"]) {
    assert.deepEqual(checkChat(source,input,lang),{
      messages:[{role:"system",content:read("../"+lang+"/check.txt")},
        {role:"user",content:'Failed checks: ["unused", "complete source"]\nReturn the decision.'}],
      grammar:'root ::= "HALT" | "RESUME"\n'
    });
  }
});

test("follow-up keeps the original eight examples and adds only the locked English lesson",()=>{
  const request = " \nDo not replace the label “{}” here.\n ";
  const primary = operationChat(request);
  const alternative = contrastChat(request);
  const added = JSON.parse(read("./scope.json"));
  assert.equal(added.length,8);
  const extra = added.flatMap(([text,label]) => [
    {role:"user",content:"Classify this request: "+text},
    {role:"assistant",content:label}
  ]);
  assert.deepEqual(alternative.messages, [
    ...primary.messages.slice(0,-1), ...extra, primary.messages.at(-1)
  ]);
  assert.equal(alternative.grammar,primary.grammar);
  assert.equal(primary.messages.length,18);
  assert.ok(Object.isFrozen(alternative.messages) && alternative.messages.every(Object.isFrozen));
  for(const bad of [null, "", " ", {}, "x\ud800"]) assert.throws(()=>contrastChat(bad),TypeError);
  assert.throws(()=>contrastChat(request,"ru"),TypeError);
});
