// Read synthetic cases only. Never transfer tickets between runtimes.
import {readFileSync} from "node:fs";
import {createDecisionHost} from "../index.mjs";

const host = createDecisionHost();
const rows = JSON.parse(readFileSync(0, "utf8"));
const results = rows.map(({original, policy, evidence}) => {
  const ticket = host.issue(original, policy);
  if (!ticket) return null;
  return [host.take(ticket, evidence), host.take(ticket, evidence)];
});
process.stdout.write(JSON.stringify(results));
