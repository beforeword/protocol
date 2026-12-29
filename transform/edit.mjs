import { apply, openBytes, originalBytes, project } from "../core/dist/index.js"

// Keep the session private. Only the displayed text is needed for a plain copy.
export function editCopy(bytes, ...edits) {
  const session = apply(openBytes(bytes), ...edits)
  return Object.freeze({
    text: project(session).text,
    restore: () => originalBytes(session)
  })
}
