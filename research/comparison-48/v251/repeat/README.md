# Release check · beforeword 2.5 · 48 English prompts × 3

Run one pinned model revision three times on the same 48 questions. Each of the 144 requests starts a fresh two-message chat. This adapter always uses [instruction 2.5](../../v25/instruction-en.txt), the original [transport](../../v25/harness.py) and [scorer](../../audit.py). It does not run the 2.5.1 instruction.

## Run on a local release

Use Python 3.11+ in this directory of the full checkout. Start a local OpenAI-compatible server for the selected weights. Configure its model alias as `NAME@REV` in both requests and replies. `REV` is the full lowercase commit ID (40 hex digits) or weights SHA-256 (64 hex digits). Verify the loaded weights in your own serving environment. The alias records what the server reports.

Set `NAME`, `REV` and `PORT` in that environment. Pick a fresh output directory for every attempt.

```sh
OUT="results/$NAME/$REV/attempt-1"
python3 -IB run.py run "$OUT" --model "$NAME" "$REV" "$PORT"
python3 -IB run.py verify "$OUT"
```

The runner only posts to `http://127.0.0.1:PORT/v1/chat/completions`. It uses no credentials, proxies or redirects. Keep the inference backend local and disable response caching when measuring variation. Temperature is zero, with a 256-token limit and 145-second timeout per request. The three passes run sequentially. There are no retries or previous answers in the conversation.

## Read and verify

- `manifest.json` pins the prompt bundle, English subset, system text, reference items, scripts and model revision by digest or ID.
- `out01.jsonl` through `out03.jsonl` preserve reply text, partial outputs and statuses in request order. Each header binds the manifest and repeat number. Each footer covers all previous lines by SHA-256.
- `summary.json` gives the 32 normalized short-form and 16 exact task matches per pass. Q43 must equal `1` and Q44 must equal `0` in that same pass, with no extra characters. The pair already counts among the 16 tasks.
- `stability` groups question IDs by identical raw replies, changed replies or incomplete triples. `matched_all_three` lists questions that met the reference in every pass. The same incorrect answer can recur three times.

`verify` recomputes the summary offline. Exit 0 means complete verified records, 2 means incomplete replies. Invalid records raise an error. Add `--require-pass` to `verify` for exit 3 on a complete run missing any required match. All three passes must then meet all 48 references.

## Developer CI

In your own project, trigger the commands once per newly pinned model release on an isolated runner serving that revision locally. Give each attempt a unique path, keep the entire output directory even on failure and compare releases against the same input digests. This directory installs no workflow or schedule.

Run `python3 -IB test_repeat.py` for synthetic offline tests. The test backend blocks sockets and exercises exact digits, incomplete triples, repeated mismatches, revision checks, damaged records and overwrite protection.
