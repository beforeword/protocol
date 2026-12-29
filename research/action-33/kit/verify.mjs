// Check the extracted kit first, then run each suite in its own Node process.
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {readFileSync} from "node:fs";
import {join} from "node:path";
import {files,root} from "./build.mjs";

const expected=files();
assert.ok(readFileSync(join(root,"SHA256SUMS")).equals(expected.get("SHA256SUMS")),"Changed files or checksums");
console.log("PASS",process.version,"· SHA-256 ·",expected.size-1,"files");

function run(args, options) {
  const p=spawnSync(process.execPath,args,{cwd:root,timeout:120000,stdio:"inherit",...options});
  assert.equal(p.status,0,"Failed local check");
  return p;
}
if(process.argv[2]!=="--integrity-only"){
  const demo=run(["research/action-33/kit/demo.mjs"],{stdio:"pipe",encoding:"utf8"});
  const rows=demo.stdout.trimEnd().split("\n").map(JSON.parse);
  assert.deepEqual(rows.map(r=>r.result.step),["RELEASE","HALT","RELEASE","HALT","HALT","HALT","RETURN","HALT"]);
  assert.ok(rows.every(r=>r.retry==="repeat" && r.replacement===null));
  console.log("PASS eight synthetic demonstrations");
  run(["--test","integrations/decision/test.mjs","integrations/decision/operation/test.mjs","integrations/decision/operation/test_scope.mjs",
    "integrations/host-extract/test.mjs","research/action-33/kit/test.mjs"]);
  run(["integrations/wasm/test.mjs"]);
}
