import {execFileSync} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {resolve,dirname} from 'node:path'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
const root=dirname(fileURLToPath(import.meta.url))
const data=resolve(process.argv[2]||root+'/data')
const replay=resolve(process.argv[3]||root+'/core/literal215/replay.mjs')
const totals=JSON.parse(readFileSync(process.argv[4]||root+'/reports/unicode.json'))
let n=0;
for(const i of Object.keys(totals)){
 for(const a of ['base','instruction','examples','both']){
    const res=JSON.parse(execFileSync(process.execPath,[replay,data+'/lines.json',data+'/'+i+'.'+a+'.json']))
    for(const group of ['ru','en','all']){
        const {unsupported,...x}=totals[i][group].arms[a]
        assert.equal(unsupported,0)
        assert.deepEqual(x,res[group])
    }
    n+=res.all.rows
 }
}
assert.equal(n,280000);console.log('Node / Python ·',n,'positions, full equality of all counters')
