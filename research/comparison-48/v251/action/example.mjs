import { fileURLToPath } from 'node:url'
import { bindFile } from './action.mjs'

const path = fileURLToPath(new URL('./sample.txt', import.meta.url))
const pinned = '0384f32cf4a3062e238c3f02a1fb2f55cfbdbbba468390e5ebfaff2905e5845c'
const host = bindFile('INSPECT_SNAPSHOT', path, pinned, bytes => console.log(bytes.length))
const ticket = host.request()
console.log(host.run(ticket).decision, host.run(ticket).decision)
