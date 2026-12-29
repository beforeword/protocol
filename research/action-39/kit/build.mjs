// Kirill Shebetov · deterministic offline kit. No dependency installation.
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {existsSync, lstatSync, mkdirSync, readFileSync, realpathSync, writeFileSync} from "node:fs";
import {dirname, isAbsolute, join, posix, relative, resolve, sep} from "node:path";
import {fileURLToPath, pathToFileURL} from "node:url";
import {crc32} from "node:zlib";

export const root = fileURLToPath(new URL("../../../", import.meta.url));
const folder = "research/action-39/kit";
const name = "beforeword-revision-5";
const digest = bytes => createHash("sha256").update(bytes).digest("hex");
const instructions = ["read.txt","operation.txt","field.txt","check.txt"];
const list = {
  "core": ["LICENSE"],
  "integrations/decision/bound": ["index.mjs","index.d.mts","test.mjs","README.md",
                                   "failures.mjs","failures.test.mjs","failures.md"],
  "integrations/decision/operation": ["index.mjs","index.d.mts","scope.mjs","scope.d.mts"],
  "integrations/wasm": ["beforeword.wasm","bridge.mjs"],
  "research/action-36/fields": ["choices.mjs","test.mjs"],
  "research/action-36/kit": ["roles.mjs"],
  "research/action-39/en": instructions,
  "research/action-39/ru": instructions,
  "research/action-39": ["examples.json"],
  [folder]: ["copies.json","scope.json","chat.mjs","chat.test.mjs","verify.mjs","build.mjs"],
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
  assert.equal(digest(inputs.get(folder+"/copies.json")),
    "1ef2ca13a75b481d2ac3a4a44d7ec21c249a7891c911f6a4d7b00850d26d5f8f");
  assert.equal(digest(inputs.get("research/action-39/examples.json")),
    "f3c8903a776ddc4b4f8f6cd1af01ebdda26c4fb98377017b7ed325d5508653c4");
  assert.equal(digest(inputs.get(folder+"/scope.json")),
    "4cf0d2ea4a969eeed8872483bca9f0c0c3be56aa3844c58bc30de2e378e20d64");
  const meta=Buffer.from(JSON.stringify({name,author:"Kirill Shebetov",homepage:"https://beforeword.xyz/",
    description:"Revision 5 · three chat adapters, bilingual instructions and a one-use application host"},null,2)+"\n");
  inputs.set("metadata.json",meta);
  const checkout=existsSync(join(root,folder,"README.md"));
  if(!checkout)assert.deepEqual(source("metadata.json"),meta);
  // The optional public comparison belongs to the checkout. Retain the
  // entire module, test code and API guide in the standalone distribution.
  if(checkout){
    const guide="integrations/decision/bound/failures.md";
    const parts=inputs.get(guide).toString("utf8").split("\nIn the checkout, add the public comparison");
    assert.equal(parts.length,2);
    inputs.set(guide,Buffer.from(parts[0]));
  }
  for(const file of ["README.md","README.ru.md"]){
    const doc=source(checkout?folder+"/"+file:file).toString("utf8");
    inputs.set(file,Buffer.from(checkout?doc.replaceAll("](../../../","]("):doc));
  }
  for(const [file,body] of inputs) if(file.endsWith(".md")){
    for(const [,url] of body.toString().matchAll(/\]\(([^)]+)\)/g))
      if(!url.startsWith("https://"))
        assert.ok(inputs.has(posix.join(posix.dirname(file),url)),"Broken local link "+url);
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
