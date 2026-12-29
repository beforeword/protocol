# Reading instruction 2.6 · Promptfoo and Inspect AI

Export one English condition at a time from this directory in the complete archive. Use Python 3.11+ and a new output directory. Choose `2.6`, `2.5` or `plain`. Plain omits the supplied system instruction.

```sh
python3 -IB export.py /tmp/bw-en --mode 2.6
cd /tmp/bw-en
node test.cjs
python3 -IB test_inspect.py
```

The export checks the [frozen lock](../lock.json), source digests and question order. It copies the 1,000 original rows to `cases.jsonl` with spans, targets, operations and splits. The 48 historical prompts are excluded. Each model receives the selected system text, if present, and one user question. Targets and labels stay outside the model messages.

The tests above use synthetic responses without inference. The Node test needs only Node.js 22+. The Python test requires `inspect-ai`. The integrations were checked with Promptfoo 0.128.0 and Inspect AI 0.3.298.

## Promptfoo

From the export directory, use a local OpenAI-compatible chat server listening on `127.0.0.1`. Select its exact served model ID. The provider checks the response model and blocks redirects.

```sh
export BEFOREWORD_MODEL=local-model
export BEFOREWORD_PORT=8080
promptfoo eval -c promptfooconfig.json --no-cache --no-write --no-table -o result.json
```

For a saved round, add `--replay m0-2.6-r1.jsonl` to the export command with a matching mode and an existing log under `../logs/`. For a wiring check, add `--fixture` instead. Run the same Promptfoo command in the new directory. Both options bypass model inference. The fixture returns the answer key deliberately. Its pass count measures only the test wiring. Use `node test.cjs` to check a replay with no Promptfoo installation.

## Inspect AI

Use a normal export without replay or fixtures. The example assumes a local, unauthenticated server with the OpenAI-compatible API. Inspect controls provider access and transport settings.

```sh
export BWLOCAL_BASE_URL=http://127.0.0.1:8080/v1
export BWLOCAL_API_KEY=unused
inspect eval beforeword_inspect.py@beforeword --model openai-api/bwlocal/local-model
```

## Reading results

The exact metric requires a completed stop and full string equality, including whitespace and Unicode. Extra text and truncation fail. Promptfoo reports transport errors separately. Keep all 1,000 positions in the denominator. The Inspect scorer uses the text and stop reason exposed by its provider. Provider transformations can affect comparisons.

These adapters run one condition at a time. For repeated rounds, historical typography allowances on forms, pair counts and strict gate replay, see the [locked method](../method.md). All words remain in scope, including “exact”, “score” and beforeword.

Official documentation covers [Promptfoo providers](https://www.promptfoo.dev/docs/providers/custom-api/), [JavaScript assertions](https://www.promptfoo.dev/docs/configuration/expected-outputs/javascript/), [Inspect tasks](https://inspect.aisi.org.uk/tasks.html), [custom scorers](https://inspect.aisi.org.uk/custom-scorers.html) and [local providers](https://inspect.aisi.org.uk/providers.html).
