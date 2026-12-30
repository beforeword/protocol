# beforeword 2.13 · Replay a study or evaluate a new model

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](README.ru.md)

No learned word becomes what it names. No exceptions, including “exception”, beforeword and every word of a score report.

Use this command to inspect the original comparison with four false HALTs. The strict ci.sh check exits 1 on that first run. The [revised permission trial](../../research/reading-213/revision/) passed separately.

~~~sh
python3 -IB lab.py replay /path/to/subjects.json --complete > replay.json
~~~

## First run

Use Python 3.12 and Node.js 22 from this folder. The local tests and replay need no account, dependency installation or network connection. Supply the 2.13 study export `subjects.json` as the first argument to the CI script.

```sh
python3 -IB smoke.py
sh ci.sh /path/to/subjects.json > replay.json
```

The 11 synthetic controls have six expected passes and five expected rejections. CI checks the six task counts, answer matrix, unique IDs, read/self choice reversals and every exported Core gate result. Exit 0 means these checks passed, 1 means a gate failed, and 2 indicates invalid data or usage. The script scores the exported strings. It never runs a model, replays a grant, verifies a source file or authorizes an action. Check the export against its published provenance separately.

For a CI job with the repository and export already available, add the following step.

```yaml
- name: Check Beforeword 2.13
  run: sh integrations/reading213/ci.sh "$SUBJECTS_JSON" > replay.json
```

The report separates model, mode, task and language. A `null` result counts as missing and incorrect. For read and self, `all_correct` counts clusters in which every response matches across both orders. Each full reading cluster has two related questions with two orders each. Each self-application cluster has one question in both orders. Subset reports without `--complete` count only the supplied members. Gate errors distinguish an invalid RESUME from a false HALT. Core columns reuse model responses or shared host decisions. Do not count them as new model calls.

## Test a model independently

```sh
python3 -IB lab.py inputs subjects.json --complete > requests.jsonl
python3 -IB lab.py score subjects.json --complete --require-gate < replies.jsonl > external.json
```

Between commands, send only each `prompt` value as the user message in a fresh conversation. Keep the ID in the transport. Never send the export to the model. Return one JSON line per ID in any order, for example:

```json
{"id":"item0","finish":"stop","answer":"A"}
```

Get `finish` from the provider. Capture a single text reply without trimming, Unicode normalization, retries on mistakes or extraction of an answer from prose. Any finish other than `stop` counts as incomplete. For a failed call include the ID, a failure status and a null answer. Duplicate, missing or unknown IDs invalidate the run. Score A/B exactly in the displayed order. The open tasks use unconstrained decoding with a single exact short value. There is no semantic judge. `--require-gate` fails on **any** incorrect external gate answer. Omit it to report scores only.

This is a minimal bilingual transfer test. Its task prompts differ from the study prompts and the full general instruction. Record the export version, model revision, provider, prompt, decoding settings, time and any failures with your report. Keep pilot and final samples separate. A fresh independent reproduction of the original experiment also needs its original prompts, model revisions, decoding constraints and host checks.

## Optional framework adapters

Use existing installations. The following tests run fixture replies through the installed frameworks, including the five deliberate failures. The Promptfoo runner checks both Python and JavaScript. Local tests were exercised with Inspect AI 0.3.298 and Promptfoo 0.128.0.

```sh
python3 -IB smoke.py inspect
python3 -IB smoke.py promptfoo
```

- **Inspect AI**. Run `inspect eval inspect213.py@beforeword213 -T subjects=subjects.json --model YOUR_MODEL --limit 10` for a pilot. This sends prompts and may incur charges. The task sets each input and target separately. The scorer accepts one plain text choice with normal termination and no tool calls.
- **Promptfoo**. Generate a local configuration with `python3 -IB lab.py promptfoo subjects.json --provider file:///absolute/path/provider.py --adapter javascript > promptfooconfig.json`. Use `--adapter python` for the matching Python assertion. The trusted provider must forward only the rendered prompt and return `{"output": json.dumps([actual_finish, exact_text])}`. Never let the model supply the envelope. The grader reads `vars.expected`. The configuration, provider context and logs can expose targets and replies. Keep them outside model input, with rendering and output transformations disabled. Use `promptfoo eval -c promptfooconfig.json --no-cache` only when ready to run all listed prompts.

Every adapter compares text. The authority of every score is `none`.
