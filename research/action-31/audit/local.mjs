// Each input represents a separate application instance. Nothing is sent externally.
import {createHost} from "../../../integrations/host-extract/index.mjs";
import {createInterface} from "node:readline";
import {once} from "node:events";

for await (const line of createInterface({input:process.stdin,crlfDelay:Infinity})) {
  const input=JSON.parse(line);
  if (Object.keys(input).sort().join(",")!=="host,request,source") throw Error("Unexpected fields");
  const h=createHost();
  const ticket=h.issue({source:input.source,request:input.request},"local-extract-once");
  if (!ticket) throw Error("Unexpected issue failure");
  const result=h.take(ticket,input.host);
  const replay=h.take(ticket,input.host);
  if (replay.step!=="HALT" || replay.output!==null) throw Error("Reused ticket");
  if (!process.stdout.write(JSON.stringify(result)+"\n")) await once(process.stdout,"drain");
}
