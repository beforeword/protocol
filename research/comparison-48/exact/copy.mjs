// Kirill Shebetov · beforeword · beforeword.xyz
import { isUtf8 } from 'node:buffer'
import { isUint8Array } from 'node:util/types'

// The caller chooses the operation and optionally one scalar interval [start,end).
// Offsets have the same meaning as beforeword/1.0 rangeOf. No text decoding.
export function copyUtf8(mode, input, ...bounds) {
  if (mode !== 'copy') throw new TypeError('INVALID_OPERATION')
  if (!isUint8Array(input)) throw new TypeError('EXPECTED_BYTES')
  const [start, end] = bounds
  if (bounds.length && (bounds.length !== 2 || !Number.isSafeInteger(start) ||
      !Number.isSafeInteger(end) || start < 0 || start > end)) {
    throw new RangeError('INVALID_RANGE')
  }

  // Snapshot the visible view so input and result cannot share a backing store.
  const bytes = new Uint8Array(input)
  if (!isUtf8(bytes)) throw new TypeError('INVALID_UTF8')
  if (!bounds.length) return bytes

  // Only after full validation does each non-continuation byte start a scalar.
  // Include the terminal boundary to allow empty input and [length,length).
  let pos = 0
  let first = 0
  for (let offset = 0; offset <= bytes.length; offset++) {
    if (offset < bytes.length && (bytes[offset] & 0xc0) === 0x80) continue
    if (pos === start) first = offset
    if (pos === end) return bytes.slice(first, offset)
    pos++
  }
  throw new RangeError('RANGE_OUT_OF_BOUNDS')
}
