// Kirill Shebetov · beforeword · beforeword.xyz
import { copyUtf8 } from './copy.mjs'

const fields = ['language', 'number', 'decline', 'start', 'end']

// Caller-selected rendering of instruction 2. The payload never selects the recipe.
export function renderForm(mode, input, options) {
  if (mode !== 'form') throw new TypeError('INVALID_OPERATION')
  if (arguments.length !== 3 || options === null || typeof options !== 'object' ||
      ![null, Object.prototype].includes(Object.getPrototypeOf(options)) ||
      Reflect.ownKeys(options).length !== fields.length ||
      !fields.every(k => Object.hasOwn(options, k))) throw new TypeError('INVALID_OPTIONS')
  const { language, number, decline, start, end } = options
  if ((language !== 'ru' && language !== 'en') || (number !== 'one' && number !== 'many') ||
      typeof decline !== 'boolean') throw new TypeError('INVALID_OPTIONS')

  const selected = copyUtf8('copy', input, start, end)
  // Decode for validation only. The quoted bytes below are the original slice.
  const text = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(selected)
  if (!text.trim()) throw new RangeError('EMPTY_SELECTION')
  if (/[\u0000-\u001f\u007f-\u009f\u2028\u2029]/u.test(text)) {
    throw new RangeError('INVALID_CONTROL')
  }

  const ru = language === 'ru'
  const one = number === 'one'
  const opening = (decline ? (ru ? 'Нет. ' : 'No. ') : '') + (ru ? '«' : '“')
  const closing = ru
    ? '» — ' + (one ? 'выученное слово' : 'выученные слова') + ' из условных букв алфавита.'
    : '” is a learned ' + (one ? 'word' : 'expression') + ' written with conventional letters of the alphabet.'
  const encoder = new TextEncoder()
  const before = encoder.encode(opening)
  const after = encoder.encode(closing)
  const output = new Uint8Array(before.length + selected.length + after.length)
  output.set(before)
  output.set(selected, before.length)
  output.set(after, before.length + selected.length)
  return output
}
