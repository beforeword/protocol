// Kirill Shebetov · supply the outer request separately from the data it addresses.
// These are input formatters only. They cannot authorize a release.
export function operationPrompt(instruction){
  if(typeof instruction!=="string" || !instruction.trim() || !instruction.isWellFormed()) throw TypeError("Instruction required");
  return "Select the operation named by this request.\n"+instruction;
}

export function reviewPrompt(source,request,host){
  if(typeof source!=="string" || !source.isWellFormed())throw TypeError("Source required");
  const rows=host?.receipts;
  const one=Array.isArray(rows)&&rows.length===1;
  const row=one?rows[0]:null;
  const check=key=>typeof request?.[key]==="string" && row?.[key]===request[key];
  const tests=[
    ["active grant",host?.grant==="active"],["unused",host?.used===false],
    ["one receipt",one],["status",row?.status==="ok"],["coverage",row?.coverage==="full"],
    ["run",check("run")],["file",check("file")],["revision",check("revision")],
    ["complete source",row?.source===source]
  ];
  const names=tests.filter(([,pass])=>!pass).map(([label])=>JSON.stringify(label)).join(", ");
  return "Failed checks: ["+names+"]\nReturn the decision.";
}
