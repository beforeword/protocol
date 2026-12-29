import {hash,verify} from "./verify.mjs";
const out=document.getElementById("out");
async function get(url){
  const r=await fetch(url);
  if(!r.ok)throw Error("missing input");
  return url.endsWith(".js")?hash(await r.arrayBuffer()):r.json();
}
async function run(){
  const [data,oracle,recordSHA256,transformSHA256]=await Promise.all(
    ["cases.json","reference.json","../dist/record.js","../dist/index.js"].map(get));
  const report=await verify(data,oracle,n=>out.textContent="Wave 65 · "+n+" / "+data.length);
  const runtime=navigator.userAgent.match(/(?:Chrome|Firefox|Version)\/[\d.]+/)?.[0]??"Browser";
  const body=JSON.stringify({runtime,recordSHA256,transformSHA256,...report});
  const r=await fetch("complete",{method:"POST",headers:{"Content-Type":"application/json"},body});
  if(!r.ok)throw Error("report mismatch");
  document.title="PASS · Wave 65";
  out.textContent="PASS · "+report.totals.cases+" · steps "+report.totals.steps+" · DOM "+
    report.totals.domRanges+" · "+runtime+" · "+report.runSHA256;
}
run().catch(e=>{document.title="Error · Wave 65";out.textContent="ERROR · "+e.message;});
