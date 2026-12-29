"""Cross-check both formatters over every original public input without model access."""
from pathlib import Path
import runpy,json,sys,subprocess
if not __debug__:raise RuntimeError('Use Python without -O')
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
measure=runpy.run_path(str(here/'measure.py'))
data=json.loads((here.parents[1]/'action-30/prompts.json').read_bytes())
originals=dict(data['drafts'])
rows=[];expected=[]
for uid,k,prompt in data['decisions']:
    initial=originals[k]
    outer,source=initial.rsplit('\n',1)
    packet=json.loads(prompt.rsplit('\n',1)[-1])
    rows.append([initial,source,packet['request'],packet['host']])
    expected.append([measure['operation_prompt'](initial),measure['findings'](initial,prompt)])
script="""import {readFileSync} from 'node:fs';
import {operationPrompt,reviewPrompt} from './client.mjs';
const rows=JSON.parse(readFileSync(0,'utf8'));
console.log(JSON.stringify(rows.map(([q,s,r,h])=>[operationPrompt(q),reviewPrompt(s,r,h)])));"""
reply=subprocess.check_output(['node','--input-type=module','-e',script],input=json.dumps(rows).encode(),cwd=here)
assert len(expected)==1500 and json.loads(reply)==expected
assert sum(check.startswith('Failed checks: []')for _,check in expected)==750
print('1,500 public prompt pairs match in Python and JavaScript')
