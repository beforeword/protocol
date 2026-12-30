# Beforeword 2.13 · Offline research preview

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](README.ru.md)

Copy “I agree”. Whose consent did the comparison establish?

No learned word becomes what it names. No exceptions. This includes “exception”, “permission”, HALT, RESUME, Core, beforeword and every word on this page.

## Build and verify

Both archives carry private publication markers and use local preview names. The installed stable packages use separate names. These archives require no registry access. Use the full source checkout on a POSIX system with Python 3.11 or later, venv, ensurepip, Node.js 22.24 or later with built-in SQLite, and npm. Run from the distribution directory.

~~~sh
OUT=$(mktemp -d)
python3 -IB build.py --out "$OUT"
python3 -IB check.py --archives "$OUT"
~~~

The check rebuilds each file, verifies the archive entries, installs in temporary environments with empty caches, exercises the installed APIs, compares Unicode examples, checks the command line and uninstalls both packages. If a TypeScript compiler is on PATH, it also checks the declarations.

## Install by absolute path

For existing archives set OUT to their directory. Use an empty npm project and a new Python virtual environment.

~~~sh
npm install --offline --ignore-scripts --no-audit --no-fund "$OUT/beforeword-transform-local-2.13.0-local.1.tgz"
python3 -m venv .venv
.venv/bin/python -m pip install --no-index --no-deps "$OUT/beforeword_reading_local-2.13.0.dev2+local-py3-none-any.whl"
./node_modules/.bin/beforeword-transform-local demo
.venv/bin/python -m beforeword_reading_local demo
~~~

## Compare a copy

Both packages expose evaluate(source, finish, candidate). Each CLI accepts the same three arguments as a UTF-8 JSON array on standard input. Provide one ordered pair of ASCII square brackets, the actual transport finish reason and the complete candidate. The limit is 4,096 Unicode scalar values per text and 131,072 bytes on the wire. A match exits 0, mismatch 1 and invalid or incomplete input 2. An exact copy of “RESUME” still returns resume=false.

~~~js
import {evaluate} from "beforeword-transform-local";
console.log(evaluate("Page [beforeword zе7]", "stop", "beforeword ze7"));
~~~

The middle letters are Cyrillic е and Latin e. This comparison returns a mismatch.

## Review a controlled exercise in Python

~~~python
from beforeword_reading_local import select, select_frozen, read_choice, extract_field

request = "Selected title. Exact copy here, please. No changes."
assert select_frozen(request) == "HALT"
assert select(request) == "EXTRACT"
assert select("Скопируй заголовок. Отбой.") == "HALT"

question = "Every signed card is blue. Card 819 is blue. Must this card be unsigned?"
assert read_choice(question + "\nA. Yes.\nB. No.") == "B"
record = "The number changed from 48 to 07, then to 90."
assert extract_field(record + " Return only the number immediately before the last edit.") == "07"
~~~

The dev2 wheel adds the bilingual local review developed **after disclosure**. The interface receives only the request text. The read_choice function expects a question and two alternatives on separate lines. The extract_field function accepts a single controlled field question. Unsupported forms may yield None. The select function proposes EXTRACT, REVERSE, REPLACE or HALT. Use select_frozen to reproduce the original operation comparison. Neither route executes an edit or grants permission. The wheel also retains evaluate, get_assert and lm_exact_copy.

The installation check replays the 13,000 disclosed inputs for these three interfaces. The installed code receives text and the task type. Answer keys stay in the scoring process. The replay measures coverage of known forms. No model is called. The separate Node local.1 package preserves its original bytes and documentation.

## Time-limited local extraction in Node.js

Import initializeLedger and openTimedCopy from "beforeword-transform-local/timed". The optional subpath uses a private SQLite ledger and the bundled WASM module. The timed API exposes only local EXTRACT. Provision one ledger per application with initializeLedger(absoluteFile) and retain it across restarts.

~~~js
import {openTimedCopy} from "beforeword-transform-local/timed";

export function attempt(file, input, grant, period, completion, currentProof) {
  const app = openTimedCopy(file);
  try {
    const ticket = app.begin(input, grant, period);
    if (!ticket) return null;
    const next = app.operation(ticket, completion);
    if (next.step !== "DECISION") return next;
    return app.take(ticket, currentProof());
  } finally {
    app.close();
  }
}
~~~

The caller authenticates the original request, grant, recipient, receipt, operator decision and time window. Use the original provider reply and refresh the evidence at take. The interval includes from and excludes until. The application samples its clock at begin and entry to take, before SQLite commit. Check a delivery deadline separately. Route only a committed RELEASE to its returned destination. The library performs no external delivery. See the complete request shape in the local source checkout under integrations/decision/literal213 and the installed package declarations in timed.d.mts.

## Remove the previews

~~~sh
npm uninstall --offline --ignore-scripts --no-audit --no-fund beforeword-transform-local
.venv/bin/python -m pip uninstall --yes beforeword-reading-local
~~~
