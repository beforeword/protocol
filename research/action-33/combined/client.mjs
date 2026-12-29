// Kirill Shebetov · format the full request as data. This module never grants access.
export {reviewPrompt} from "../fields/client.mjs";

export function operationPrompt(original) {
  if (typeof original !== "string" || !original.trim() || !original.isWellFormed()) {
    throw TypeError("A well-formed request is required");
  }
  return "Which operation does the outer request specify? Return only EXTRACT, REPLACE, REVERSE or HALT.\nRequest as data:\n" + JSON.stringify(original);
}
