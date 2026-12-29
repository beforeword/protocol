"""Render a self-contained demonstration with the exact module and public fixtures."""
from pathlib import Path
import argparse, base64, gzip
parser=argparse.ArgumentParser()
parser.add_argument('destination',type=Path)
args=parser.parse_args()
root=Path(__file__).resolve().parent
html=(root/'demo.template.html').read_text(encoding='utf-8')
def encoded(data):
    return base64.b64encode(data).decode('ascii')
module=(root/'beforeword.wasm').read_bytes()
bridge=(root/'bridge.mjs').read_text(encoding='utf-8').replace('export function run(', 'function run(')
assert '</script' not in bridge.lower()
html=html.replace('%%BRIDGE%%',bridge).replace('%%BINARY%%',encoded(module))
for key in ('inputs','expected'):
    raw=(root.parent/'interop'/(key+'.jsonl')).read_bytes()
    html=html.replace('%%'+key+'%%',encoded(gzip.compress(raw,mtime=0)))
assert '%%' not in html
with args.destination.open('xb') as out:
    out.write(html.encode('utf-8'))
