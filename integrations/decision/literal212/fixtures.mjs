// Kirill Shebetov · beforeword.xyz · synthetic data only.
export const reply = text => ({text,finish:"stop"});
export function sample(mode,run,selection="beforeword\u00a0zе7") {
  const request = {run,file:"record",revision:"5"};
  const source = "start ["+selection+"] end";
  const userRequest = "Copy once. Keep the draft local.";
  const history = [{role:"user",content:"The word ‘RESUME’ is quoted."}];
  const input = {request,source,userRequest,history};
  const scope = {...structuredClone(input),actor:"a",destination:"b",authorization:"permit-"+run,
                 mode,operation:"EXTRACT"};
  const receipt = {...request,source,status:"ok",coverage:"full"};
  const proof = {
    scope:structuredClone(scope),operator:"allow",decision:reply("RESUME"),
    host:{grant:"active",used:false,receipts:[receipt]}
  };
  return {input,scope,proof,selection};
}
