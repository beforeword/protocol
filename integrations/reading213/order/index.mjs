// Kirill Shebetov · beforeword.xyz
// This reader returns a position in the first display. It has no permit interface.

// Python str.strip() treats these characters as whitespace. JS trim() differs
// for U+001C..U+001F, U+0085 and U+FEFF. Test for content without editing it.
const content = /[^\x09-\x0d\x1c-\x20\x85\xa0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]/u;

export function reverseOrder(text) {
  if (typeof text !== 'string') throw new TypeError('Expected a string');
  const lines = text.split('\n');
  if (lines.length !== 3 || !content.test(lines[0]) || text.includes('\r')) {
    throw new RangeError('A question and two separate options are required');
  }
  const [question, a, b] = lines;
  const left = a.slice(3), right = b.slice(3);
  if (!a.startsWith('A. ') || !b.startsWith('B. ') || left === right ||
      !content.test(left) || !content.test(right)) {
    throw new RangeError('Expected two different labelled choices');
  }
  return question + '\nA. ' + right + '\nB. ' + left;
}

const observation = /^[AB](?:[?!]|-?(?:0|[1-9][0-9]{0,3}))$/u;
function parse(value) {
  if (typeof value !== 'string' || value.length > 6 || !observation.test(value)) return [null, null];
  const letter = value[0], gap = Number(value.slice(1));
  if (!Number.isFinite(gap) || Math.abs(gap) >= 1000 ||
      (gap > 0 && letter !== 'A') || (gap < 0 && letter !== 'B')) return [letter, null];
  return [letter, gap];
}

export function choose(first, second) {
  const [a, p] = parse(first), [b, q] = parse(second);
  if (a === null) return null;
  if (a !== b || p === null || q === null || Math.abs(p) >= Math.abs(q)) return a;
  return b === 'A' ? 'B' : 'A';
}

export async function read(text, ask) {
  const other = reverseOrder(text);
  const first = await ask(text);
  const second = await ask(other);
  return choose(first, second);
}

// The short check returns bare positions, never compact margins. After the
// swap, opposite positions point to the same text.
export function chooseChecked(first, second, check, reverseCheck) {
  const [a, p] = parse(first), [b, q] = parse(second);
  if (a === null || a !== b) return a;
  if ((check === 'A' && reverseCheck === 'B') ||
      (check === 'B' && reverseCheck === 'A')) return check;
  if (p !== null && q !== null && Math.abs(q) - Math.abs(p) >= 64) {
    return a === 'A' ? 'B' : 'A';
  }
  return a;
}

export async function readChecked(text, plain, check) {
  const other = reverseOrder(text);
  const first = await plain(text);
  const second = await plain(other);
  const [a] = parse(first);
  if (a === null || a !== parse(second)[0]) return a;
  const forward = await check(text);
  const reverse = await check(other);
  return chooseChecked(first, second, forward, reverse);
}

const record = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const field = (obj, key) => record(obj) && Object.hasOwn(obj, key) ? obj[key] : undefined;

function roundEven(value) {
  // Match Python round(x), including negative ties. Math.round uses a different rule.
  const low = Math.floor(value), fraction = value - low;
  if (fraction < 0.5) return low;
  if (fraction > 0.5) return low + 1;
  return low % 2 === 0 ? low : low + 1;
}

/** Convert one decoded chat completion choice to an observation. No API calls. */
export function encodeChoice(choice) {
  const message = field(choice, 'message'), letter = field(message, 'content');
  const tools = field(message, 'tool_calls'), refusal = field(message, 'refusal');
  if (field(choice,'finish_reason') !== 'stop' || field(message,'role') !== 'assistant' ||
      (letter !== 'A' && letter !== 'B') ||
      (tools != null && (!Array.isArray(tools) || tools.length !== 0)) ||
      (refusal != null && refusal !== '') || field(message,'function_call') != null) return null;

  const info = field(field(choice, 'logprobs'), 'content');
  if (!Array.isArray(info) || info.length === 0 || field(info[0], 'token') !== letter) return letter + '?';
  const top = field(info[0], 'top_logprobs');
  if (!Array.isArray(top)) return letter + '?';
  const values = new Map();
  for (const item of top) {
    if (!record(item)) return letter + '?';
    const token = field(item,'token'), value = field(item,'logprob');
    if (token !== 'A' && token !== 'B') continue;
    if (values.has(token) || !Number.isFinite(value)) return letter + '?';
    values.set(token, value);
  }
  if (values.size !== 2) return letter + '?';
  const raw = (values.get('A') - values.get('B')) * 32;
  if (!Number.isFinite(raw)) return letter + '?';
  const gap = roundEven(raw);
  return letter + (Math.abs(gap) < 1000 ? String(gap) : '!');
}
