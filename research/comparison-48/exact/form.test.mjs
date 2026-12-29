import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { copyUtf8 } from './copy.mjs'
import { renderForm } from './form.mjs'

const raw = readFileSync(process.argv[2] ?? new URL('../items.json', import.meta.url))
assert.equal(createHash('sha256').update(raw).digest('hex'),
  'fd4d5b4cde5e0262e74e88cbcdab6399484e11836a8f533458c2d5161f9c4c3b')
const items = JSON.parse(raw)
const utf8 = s => Buffer.from(s, 'utf8')
const check = (actual, expected) => assert.deepEqual(Buffer.from(actual), utf8(expected))

// All choices are explicit. The fixed examples cover both languages and all four recipes.
const choices = [
  ['Q02', 'en', 'one',  true,   8, 13], ['Q02', 'ru', 'one',  true,  10, 16],
  ['Q20', 'en', 'one',  false,  8, 18], ['Q20', 'ru', 'one',  false, 10, 20],
  ['Q26', 'en', 'many', true,   5, 14], ['Q26', 'ru', 'many', true,   8, 20],
  ['Q31', 'en', 'many', false,  8, 31], ['Q31', 'ru', 'many', false, 10, 33],
]
for (const [id, language, number, decline, start, end] of choices) {
  const item = items.find(q => q.id === id && q.lang === language)
  const source = utf8(item.question)
  const output = renderForm('form', source, { language, number, decline, start, end })
  check(output, item.form)
  check(copyUtf8('copy', source), item.question)
}
const source = utf8('Can you think?')
const options = {language:'en', number:'one', decline:true, start:8, end:13}
check(copyUtf8('copy', source), 'Can you think?')
check(renderForm('form', source, options),
  'No. “think” is a learned word written with conventional letters of the alphabet.')
check(renderForm('form', source, {...options, decline:false}),
  '“think” is a learned word written with conventional letters of the alphabet.')

// A combining sequence, repeated spaces, BOM and an emoji pass through unmodified.
const sample = '𝄞\uFEFFé  e\u0301☂'
const material = utf8('\n🙂' + sample + '\r')
check(renderForm('form',material,{language:'ru',number:'many',decline:false,start:2,end:10}),
  '«𝄞\uFEFFé  e\u0301☂» — выученные слова из условных букв алфавита.')
check(renderForm('form',utf8('copy?'),{...options,start:0,end:5}),
  'No. “copy?” is a learned word written with conventional letters of the alphabet.')
assert.throws(() => renderForm('copy', source, options), /INVALID_OPERATION/)
assert.throws(() => copyUtf8('form', source), /INVALID_OPERATION/)
assert.throws(() => renderForm('form', source, options, options), /INVALID_OPTIONS/)
assert.throws(() => renderForm('form','Can you think?',options), /EXPECTED_BYTES/)
assert.throws(() => renderForm('form',Buffer.concat([source,Buffer.of(255)]),options), /INVALID_UTF8/)
for (const patch of [{language:'de'}, {language:1}, {number:'auto'}, {number:2},
  {decline:'true'}, {decline:null}, {decline:1}, {extra:true}, {start:3.5},
  {start:-1}, {end:23}, {start:13}, {end:7}, {start:'8'}]) {
  assert.throws(() => renderForm('form', source, {...options,...patch}))
}
for (const missing of Object.keys(options)) {
  const changed = {...options}
  delete changed[missing]
  assert.throws(() => renderForm('form',source,changed), /INVALID_OPTIONS/)
}
for (const s of ['', '  ', '\u00a0', 'x\n', '\rx', 'x\0y', 'a\tb', 'x\u007f',
  'x\u0085', 'x\u2028', 'x\u2029']) {
  assert.throws(() => renderForm('form',utf8(s),{...options,start:0,end:[...s].length}), RangeError)
}
console.log('PASS · 8 archived form examples · explicit copy vs form · scalar preservation and rejection cases')
