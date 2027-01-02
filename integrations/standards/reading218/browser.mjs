// beforeword Core 2.18 · Web APIs only. Returns a boolean, never a record.
const fields = ['run', 'file', 'revision', 'actor', 'destination', 'generation',
  'source', 'attribution', 'context', 'path'];
const labels = ['run', 'file', 'revision', 'actor', 'destination', 'attribution', 'context'];
const encodeText = new TextEncoder();
const bytes = s => encodeText.encode(s);
const hex = data => Array.from(data, byte => byte.toString(16).padStart(2, '0')).join('');

function validObject(local) {
  if (!local || typeof local !== 'object') return false;
  const prototype = Object.getPrototypeOf(local);
  if (prototype !== Object.prototype && prototype !== null) return false;
  if (Reflect.ownKeys(local).length !== fields.length) return false;
  for (const field of fields) {
    const descriptor = Object.getOwnPropertyDescriptor(local, field);
    if (!descriptor?.enumerable || !Object.hasOwn(descriptor, 'value')) return false;
    if (typeof descriptor.value !== (field === 'generation' ? 'number' : 'string')) return false;
    if (field==='source' && descriptor.value.length>8192) return false;
    if (field==='path' && !['source','checked'].includes(descriptor.value)) return false;
    if (labels.includes(field) && descriptor.value.length>512) return false;
  }
  return true;
}

function label(value) {
  return value.length <= 512 && value.isWellFormed() && value.trim() !== '' &&
    !/[\u0000-\u001f\u007f]/u.test(value) && bytes(value).length <= 512;
}

/**
 * Compare a host-supplied local object and the exact incoming wire string.
 * The host supplies plain data, never an object with executable behavior.
 * A malformed input or missing platform capability returns false.
 */
export async function matches(local, incoming) {
  if (arguments.length !== 2 || typeof incoming !== 'string' || incoming.length > 65536) return false;
  try {
    if (!validObject(local)) return false;
    // Snapshot before the first await. structuredClone also rejects proxies.
    const data = structuredClone(local);
    if (!validObject(data) || !labels.every(k => label(data[k]))) return false;
    const {run,file,revision,actor,destination,generation,source,attribution,context,path} = data;
    if (!Number.isSafeInteger(generation) || generation < 0 || Object.is(generation,-0)) return false;
    if (!source.isWellFormed() || !['source','checked'].includes(path)) return false;
    const points = Array.from(source);
    if (points.length > 4096) return false;
    const start = points.indexOf('['), end = points.indexOf(']');
    if (start < 0 || end <= start || points.lastIndexOf('[') !== start || points.lastIndexOf(']') !== end) return false;
    const head = bytes(points.slice(0, start+1).join(''));
    const selection = bytes(points.slice(start+1, end).join(''));
    const digest = await globalThis.crypto.subtle.digest('SHA-256', bytes(source));
    const record = {
      format:'beforeword-literal-217',run,file,revision,actor,destination,generation,
      sourceSHA256:hex(new Uint8Array(digest)),
      byteStart:head.length,byteEnd:head.length+selection.length,
      scalarStart:start+1,scalarEnd:end,utf8Hex:hex(selection)
    };
    return JSON.stringify({format:'beforeword-literal-218',attribution,context,path,record}) === incoming;
  } catch {
    return false;
  }
}

