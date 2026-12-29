// Kirill Shebetov · deterministic offline kit. No dependency installation.
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {existsSync, lstatSync, mkdirSync, readFileSync, realpathSync, writeFileSync} from "node:fs";
import {dirname, isAbsolute, join, relative, resolve, sep} from "node:path";
import {fileURLToPath, pathToFileURL} from "node:url";
import {crc32} from "node:zlib";

export const root = fileURLToPath(new URL("../../../", import.meta.url));
const folder = "research/action-36/kit";
const name = "beforeword-bound";
const digest = bytes => createHash("sha256").update(bytes).digest("hex");
const instructions = ["read.txt","operation.txt","draft.txt","framed.txt","check.txt"];
const list = {
  "core": ["LICENSE"],
  "integrations/decision/bound": ["index.mjs","index.d.mts","test.mjs","README.md"],
  "integrations/decision/operation": ["index.mjs","index.d.mts","scope.mjs","scope.d.mts"],
  "integrations/wasm": ["beforeword.wasm","bridge.mjs"],
  "research/action-36/en": instructions,
  "research/action-36/ru": instructions,
  "research/action-36/fields": ["operation.txt","operation-ru.txt","field.txt","field-ru.txt",
                                "choices.mjs","test.mjs"],
  [folder]: ["examples.json","additional.json","roles.mjs","verify.mjs","build.mjs"],
};

function source(file) {
  const path = join(root,file);
  assert.ok(lstatSync(path).isFile() && realpathSync(path)===path,"Expected a regular file");
  return readFileSync(path);
}

export function files() {
  const inputs = new Map();
  for (const [dir,names] of Object.entries(list)) for (const item of names) {
    const key=dir+"/"+item;
    const bytes=source(key);
    assert.ok(bytes.length);
    if (item.endsWith(".txt")) assert.ok(new TextDecoder("utf8",{fatal:true}).decode(bytes).trim());
    inputs.set(key,bytes);
  }
  assert.equal(digest(inputs.get("integrations/wasm/beforeword.wasm")),
    "cbee3a8492f9ff14d5589c6f39bc6b0a7ec562c5504f0767c251f69d222e9d2f");
  assert.equal(digest(inputs.get(folder+"/examples.json")),
    "46b2fd147a2d16584ddde378d060de8bd40ad9e5b7e319ad65a75fa8757a6a90");
  const meta=Buffer.from(JSON.stringify({name,author:"Kirill Shebetov",homepage:"https://beforeword.xyz/",
    description:"One-use application host, teaching examples, three-field grammar and bilingual instructions for three ordered proposals"},null,2)+"\n");
  inputs.set("metadata.json",meta);
  const checkout=existsSync(join(root,folder,"README.md"));
  if(!checkout)assert.deepEqual(source("metadata.json"),meta);
  for(const file of ["README.md","README.ru.md"]){
    const doc=source(checkout?folder+"/"+file:file).toString("utf8");
    inputs.set(file,Buffer.from(checkout?doc.replaceAll("](../../../","]("):doc));
  }
  for(const file of ["README.md","README.ru.md"]){
    for(const [,url] of inputs.get(file).toString().matchAll(/\]\(([^)]+)\)/g))
      if(!url.startsWith("https://"))assert.ok(inputs.has(url),"Broken local link "+url);
  }
  const lines=[...inputs.keys()].sort().map(path=>digest(inputs.get(path))+"  "+path+"\n");
  inputs.set("SHA256SUMS",Buffer.from(lines.join("")));
  return inputs;
}

// ZIP32, stored entries, 1980-01-01 00:00, mode 0644, no extra fields.
// Fixed ASCII names and stable byte order also make output independent of locale.
function zip(inputs) {
  const parts=[],index=[];
  let offset=0;
  for(const key of [...inputs.keys()].sort()){
    assert.match(key,/^[A-Za-z0-9_.\/-]+$/);
    const path=Buffer.from(name+"/"+key,"ascii"),data=inputs.get(key);
    const local=Buffer.alloc(30),central=Buffer.alloc(46);
    local.writeUInt32LE(0x04034b50,0);
    local.writeUInt16LE(20,4);
    local.writeUInt16LE(33,12);
    local.writeUInt32LE(crc32(data),14);
    local.writeUInt32LE(data.length,18);
    local.writeUInt32LE(data.length,22);
    local.writeUInt16LE(path.length,26);
    central.writeUInt32LE(0x02014b50,0);
    central.writeUInt16LE(0x0314,4);
    local.copy(central,6,4,30);
    central.writeUInt32LE(0o100644 * 65536,38);
    central.writeUInt32LE(offset,42);
    parts.push(local,path,data);
    index.push(central,path);
    offset+=local.length+path.length+data.length;
  }
  const directory=Buffer.concat(index),end=Buffer.alloc(22);
  end.writeUInt32LE(0x06054b50,0);
  end.writeUInt16LE(inputs.size,8);
  end.writeUInt16LE(inputs.size,10);
  end.writeUInt32LE(directory.length,12);
  end.writeUInt32LE(offset,16);
  return Buffer.concat([...parts,directory,end]);
}

if (process.argv[1] && pathToFileURL(realpathSync(process.argv[1])).href===import.meta.url) {
  assert.equal(process.argv.length,3,"Supply one output ZIP path");
  const output=resolve(process.argv[2]),diff=relative(root,output);
  assert.ok(diff.startsWith(".."+sep)||isAbsolute(diff),"Use a destination outside the checkout or kit");
  const entries=files(),bytes=zip(entries);
  assert.deepEqual(bytes,zip(files()));
  mkdirSync(dirname(output),{recursive:true});
  if(existsSync(output)){
    assert.ok(lstatSync(output).isFile());
    assert.ok(readFileSync(output).equals(bytes),"Refusing to replace a different file");
  } else writeFileSync(output,bytes,{flag:"wx"});
  console.log(entries.size+" files · "+bytes.length+" bytes · SHA-256 "+digest(bytes));
}
