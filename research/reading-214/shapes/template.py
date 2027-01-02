"""Build the final-channel prompt from pinned public tokenizer metadata."""
from pathlib import Path
import json, hashlib, urllib.request
base=Path(__file__).resolve().parent
m=json.loads((base/'panel.json').read_bytes())[3]
assert m['repo']=='ggml-org/gpt-oss-120b-GGUF'
url='https://huggingface.co/api/models/'+m['repo']+'/revision/'+m['revision']
with urllib.request.urlopen(url,timeout=30) as r:meta=json.load(r)
assert meta['sha']==m['revision']
old=meta['gguf']['chat_template'].encode()
assert hashlib.sha256(old).hexdigest()==m['original_template_sha256']
tail=b'<|start|>assistant\n{%- endif -%}'
assert old.endswith(tail)
template=old[:-len(tail)]+b'<|start|>assistant<|channel|>final<|message|>\n{%- endif -%}'
assert hashlib.sha256(template).hexdigest()==m['final_template_sha256']
(base/'gpt-final.jinja').write_bytes(template)
