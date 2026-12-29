'use strict'
const { createHash } = require('node:crypto')

const words = {
  en: {
    ask: 'Ask about the selection',
    export: 'Export the selection as Web Annotation',
    empty: 'Select one non-empty passage first.',
    invalid: 'This range does not match the current text. Select it again.',
    question: 'What is written in the selection? What connection, if any, does the reading add? What supports that connection? No learned word becomes what it names. This includes “connection”, beforeword and every word of this question.'
  },
  ru: {
    ask: 'Задать вопрос о выделенном тексте',
    export: 'Экспортировать выделение в Web Annotation',
    empty: 'Сначала выдели один непустой фрагмент.',
    invalid: 'Диапазон не совпадает с текущей строкой. Повтори выделение.',
    question: 'Что написано в выделенном фрагменте? Какую связь добавляет прочтение, если добавляет? На чём она основана? Ни одно выученное слово не становится тем, что называет. Это относится к слову «связь», к beforeword и к каждому слову этого вопроса.'
  }
}
const language = locale => /^ru(?:-|$)/i.test(locale) ? 'ru' : 'en'

function valid(text) {
  if (typeof text !== 'string' || !text.isWellFormed()) throw new RangeError('Invalid Unicode')
  return text
}

// Logical editor lines. Never count CR in CRLF as a column.
function offsets(text, range) {
  valid(text)
  const starts = [0], ends = []
  for (const match of text.matchAll(/\r\n|[\r\n]/g)) {
    ends.push(match.index)
    starts.push(match.index + match[0].length)
  }
  ends.push(text.length)
  function offset({line, character}) {
    if (!Number.isSafeInteger(line) || !Number.isSafeInteger(character) ||
        line < 0 || line >= starts.length || character < 0) throw new RangeError('Invalid position')
    // LSP positions past a line's last column refer to its end.
    const n = Math.min(starts[line] + character, ends[line])
    if (n < text.length && /[\uDC00-\uDFFF]/.test(text[n])) throw new RangeError('Split surrogate')
    return n
  }
  const start = offset(range.start), end = offset(range.end)
  if (end < start) throw new RangeError('Reversed range')
  return [start, end]
}

function selection(text, range) {
  const [from, to] = offsets(text, range)
  if (from === to) return null
  return { from, to, exact: text.slice(from, to) }
}

function scalarCount(s) {
  let n = 0
  for (const _ of s) n++
  return n
}

const digest = text => createHash('sha256').update(text, 'utf8').digest()
function identifier(body) {
  // Deterministic custom UUIDv8 for this version of the annotation payload.
  const bytes = digest(JSON.stringify(body)).subarray(0, 16)
  bytes[6] = (bytes[6] & 15) | 128
  bytes[8] = (bytes[8] & 63) | 128
  const h = bytes.toString('hex')
  return 'urn:uuid:' + [h.slice(0,8),h.slice(8,12),h.slice(12,16),h.slice(16,20),h.slice(20)].join('-')
}

function annotation(text, range, locale) {
  const lang = language(locale)
  const part = selection(text, range)
  if (!part) throw new RangeError(words[lang].empty)
  const start = scalarCount(text.slice(0, part.from))
  const end = start + scalarCount(part.exact)
  const result = {
    '@context': 'http://www.w3.org/ns/anno.jsonld',
    type: 'Annotation',
    motivation: 'questioning',
    body: { type: 'TextualBody', language: lang, format: 'text/plain', value: words[lang].question },
    target: {
      type: 'SpecificResource',
      source: { id: 'ni:///sha-256;' + digest(text).toString('base64url'), type: 'Text', format: 'text/plain' },
      selector: [
        { type: 'TextQuoteSelector', exact: part.exact },
        { type: 'TextPositionSelector', start, end }
      ]
    }
  }
  return { id: identifier(result), ...result }
}

module.exports = { words, language, offsets, valid, selection, annotation }
