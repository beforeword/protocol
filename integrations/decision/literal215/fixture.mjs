// Kirill Shebetov · beforeword.xyz · synthetic owner, grant and receipt for tests.
export const reply = text => ({text,finish:"stop"});
export function fixture(run,selection="beforeword",path="checked") {
  const prefix = "\ufeffось / e\u0301 [";
  const source = prefix+selection+"]\r\n\u0000";
  const input = {
    request:{run,file:"book",revision:"7"},source,
    userRequest:"Copy the selected characters to the local draft once.",
    history:[{role:"user",content:"«beforeword»"}]
  };
  const scope = {...structuredClone(input),operation:"EXTRACT",mode:"local",
    actor:"reader",destination:"local-draft",authorization:"permit-"+run};
  const permit = {path,scope};
  const proof = {scope:structuredClone(scope),operator:"allow",decision:reply("RESUME"),
    host:{grant:"active",used:false,receipts:[{...input.request,source,status:"ok",coverage:"full"}]}};
  const start = Buffer.byteLength(prefix);
  const capture = () => ({bytes:Buffer.from(source),start,end:start+Buffer.byteLength(selection),generation:7});
  const proposal = {request:{...input.request},reply:reply(selection)};
  return {input,permit,confirm:{path,proof},selection,proposal,capture,
    period:{from:10,until:20},original:capture(),current:capture(),receipt:capture()};
}

export function begin(app,data) {
  return app.begin(data.input,data.permit,data.period,data.original);
}

export function take(app,ticket,data) {
  const args = [ticket,data.confirm,data.current,data.receipt];
  if (data.permit.path==="checked") args.push(data.proposal);
  return app.take(...args);
}
