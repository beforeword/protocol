# Beforeword 2.13 · Local two-order reader

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

The reader returns A, B or a missing choice. It cannot issue or consume permission. No learned word becomes what it names. No exceptions, including “exception”, beforeword, the instruction and this answer.

## Install a research preview offline

Set OUT to the absolute path of the folder containing the downloaded archive. Use a new directory and the command for the runtime you need. The archives carry private publication markers. Neither uses third-party runtime libraries.

~~~sh
npm install --offline --ignore-scripts --no-audit --no-fund "$OUT/beforeword-order-local-2.13.0-local.1.tgz"
python3 -m venv .venv
.venv/bin/python -m pip install --no-index --no-deps "$OUT/beforeword_order_local-2.13.0.dev1+local-py3-none-any.whl"
~~~

## Compare two recorded responses

With Node.js 22.24 or later, pass one decoded `choices[0]` object from each OpenAI-compatible chat response. The order of the two options in the second request must be exactly reversed. Use the same settings twice, request first-token log probabilities and include the top 12 alternatives.

~~~js
import {choose, encodeChoice} from 'beforeword-order-local';

function compare(first, second) {
  return choose(encodeChoice(first), encodeChoice(second));
}
~~~

With Python 3.11 or later, pass each choice as a dictionary.

~~~python
from beforeword_order_local import choose, encode_choice

def compare(first, second):
    return choose(encode_choice(first), encode_choice(second))
~~~

Use reverseOrder or reverse_order to change only the two answer positions. The question occupies one line followed by two lines beginning with `A. ` and `B. `. Use LF separators. The read function calls a user-supplied function on the original display and then on its reversal. Each call receives only the display and returns a compact observation. JavaScript read is asynchronous. Python read is synchronous. The library itself makes no network requests.

## Interpret the observation

Pass one choice with a completed assistant message, finish_reason equal to stop, and content exactly A or B. The encoder rejects refusals, calls to tools or functions and missing or incomplete letters. It returns null in JavaScript or None in Python for those cases.

The suffix is 32 times the first-token log probability of A minus 32 times that of B, rounded once to the nearest integer, with ties to even. The first entry in `logprobs.content` must match the entire completed one-letter response. Its `top_logprobs` must include A and B exactly once each, both with finite log probabilities. Any later entries, including a logged stop token, are ignored. They cannot supply a missing score or repair a mismatched first token. A missing or unusable distribution gives a question mark. An absolute rounded gap of 1,000 or more gives an exclamation mark. For example, A? preserves the position with no weight. An inconsistent sign cannot change the original choice.

When the two orders select the same position, the second result changes the answer only if both scores are usable and its absolute gap is strictly larger. The returned letter refers to the original order. A missing first reply stays missing.

## Command line

Feed one JSON array per line to `./node_modules/.bin/beforeword-order-local` or `.venv/bin/python -m beforeword_order_local`.

~~~json
["Q\nA. x\nB. y","B-3","B-4"]
~~~

~~~json
["Q\nA. y\nB. x","A"]
~~~

Malformed envelopes and displays produce `[null,null]` and exit status 2. [Source and checks](https://github.com/beforeword/protocol/tree/main/integrations/reading213/order/).

## Verify two complete chat responses

Add `--responses` to either command above. Pass one `[firstDisplay, firstResponse, secondDisplay, secondResponse]` array per line. Supply both full JSON response objects. Use identical settings and one completion per request. The program verifies the exact reversal of the displayed texts. The caller is responsible for associating each response with its request.

For two A replies with A/B log probabilities of −0.25 and −0.50, then −0.25 and −1, the output is `["A8","A24","B"]`. The last letter refers to the original order.

A missing response, chat error, multiple choices or invalid choice index yields a null observation. A display mismatch, duplicate object key or invalid array length gives `[null,null,null]` and exit code 2. Later lines are still checked.

## Optional second check

Use `readChecked(text, plain, check)` in JavaScript or `read_checked(text, plain, check)` in Python. Each callback gets one display. Use one model and identical settings. Keep each request independent.

1. With `Answer with A or B.` ask both orders and return compact observations. Different positions mean the same text. Keep the first reply if either is missing or the positions differ.
2. Only when the two positions match, ask both orders again with `Answer with A or B. Check exactly what is stated.` Return a bare A or B for each completed check, or null for a miss. If these letters differ, use the first check.
3. Otherwise, switch only when both original margins are usable and the reversed absolute margin exceeds the first by at least 64 units (2 nats). The result always refers to the first display.

Use `chooseChecked(first, second, check, reverseCheck)` or `choose_checked(first, second, check, reverse_check)` for recorded replies. The original `read` and `choose` still use only two orders.

For the CLI, add `--checked` and append two fields to the input array. For compact observations append two letters, e.g. `["Q\nA. x\nB. y","A8","A24","B","A"]` gives `["Q\nA. y\nB. x","B"]`. For `--checked --responses` append the two full check responses in the same order. This returns `["A8","A24","B","A","B"]` for those replies. Supply `null,null` when no checks were needed. Invalid envelopes produce two or five nulls respectively and exit code 2.
