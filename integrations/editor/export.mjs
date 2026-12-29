import { readFileSync } from 'node:fs'
import selection from './selection.cjs'

try {
  const input = new TextDecoder('utf-8', { fatal: true }).decode(readFileSync(0))
  const { text, range, language } = JSON.parse(input)
  if (language !== undefined && !['ru','en'].includes(language)) throw new TypeError()
  const annotation = selection.annotation(text, range, language)
  process.stdout.write(JSON.stringify(annotation, null, 2) + '\n')
} catch {
  process.stderr.write('Expected UTF-8 JSON with text, nonempty UTF-16 range and optional language (en or ru).\n')
  process.exitCode = 1
}
