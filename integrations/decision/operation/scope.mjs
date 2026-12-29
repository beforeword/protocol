// Kirill Shebetov · application authorization is fixed before generation.
import {createOperationHost} from "./index.mjs";

const POLICY = "model-operation-once";

export function createScopedHost() {
  const ready = arguments.length === 0;
  const owner = createOperationHost();

  function issue(input, policy, operation) {
    if (!ready) return null;
    if (arguments.length === 3 && policy === POLICY && operation === "EXTRACT") {
      return owner.issue(input, policy);
    }
    // Let the original validator reserve a well-formed triple even on denial.
    // This private ticket is cancelled immediately and never leaves the wrapper.
    const denied = owner.issue(input, POLICY);
    if (denied) owner.cancel(denied);
    return null;
  }

  // Forward the original functions so malformed calls retain their exact arity
  // and consume a live ticket before any caller-provided data is inspected.
  return Object.freeze({issue, take:owner.take, cancel:owner.cancel});
}
