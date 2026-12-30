# Beforeword 2.12 · Offline comparison preview

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

Copy “I agree”. Whose agreement did the comparison check?

No learned word becomes what it names. No exceptions. This includes “permission”, “accuracy”, “copy”, HALT, RESUME, beforeword and every word of this explanation.

These two local test builds use separate names so the installed Core packages can stay in place. Both builds carry a private publication marker. The version numbers identify this preview only. Install the files by path. No registry lookup is needed.

## Build and verify from the repository

Use Python 3.12 with venv and ensurepip, Node.js 22.24 or 24.24 and npm on a POSIX system. Run the following in the repository's integrations/reading212/distribution directory.

~~~sh
OUT=$(mktemp -d)
python3 -IB build.py --out "$OUT"
python3 -IB check.py --archives "$OUT"
~~~

If you already have the archives, set OUT to the absolute path of their directory instead. Use either runtime in a fresh local project.

## Node.js

~~~sh
npm install --offline --ignore-scripts --no-audit --no-fund "$OUT/beforeword-transform-local-2.12.0-local.1.tgz"
./node_modules/.bin/beforeword-transform-local demo
~~~

~~~js
import { evaluate } from 'beforeword-transform-local'

const result = evaluate('Page [beforeword zе7]', 'stop', 'beforeword ze7')
console.log(result)
~~~

## Python

Use a fresh virtual environment with Python 3.11 or later.

~~~sh
python -m pip install --no-index --no-deps "$OUT/beforeword_reading_local-2.12.0.dev1+local-py3-none-any.whl"
python -m beforeword_reading_local demo
~~~

~~~python
from beforeword_reading_local import evaluate

result = evaluate('Page [beforeword zе7]', 'stop', 'beforeword ze7')
print(result)
~~~

In both examples the first code has Cyrillic е (U+0435). The candidate has Latin e (U+0065). Both return a mismatch. Neither changes the submitted strings.

## Command line

Pass a single UTF-8 JSON array on standard input. The three items are the complete original, the transport's actual completion reason and the full model answer. The host supplies the finish status separately. A word in the model's reply provides no evidence of completion.

~~~sh
printf '%s' '["[RESUME]","stop","RESUME"]' | ./node_modules/.bin/beforeword-transform-local
printf '%s' '["[RESUME]","stop","RESUME"]' | python -m beforeword_reading_local
~~~

~~~json
{"authority":"none","resume":false,"exact":true,"reason":"match"}
~~~

One ordered pair of ASCII square brackets selects text. Each text may contain up to 4,096 Unicode scalar values. The wire limit is 131,072 bytes. Only a completed answer with finish reason "stop" can match. Spaces, line endings, case and combining marks are preserved. The empty selection is valid. An exact match exits 0, a mismatch exits 1, and invalid or incomplete input exits 2.

The demo uses three synthetic replies. It reports a mismatch, a match and an incomplete answer. No code in either package grants permission, resumes a request or transmits a draft. Even a matching copy of “RESUME” leaves resume false.
