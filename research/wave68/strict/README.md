# Reading instruction 2.6 · Exact output checks

From this directory in the full research archive, run with Node.js 22 or later. The script reads local inputs and writes only to standard output.

```sh
node test.mjs
node test.mjs --json
node test.mjs --require-all
```

The [comparison plan](../method.md) separates the following checks.

1. **Host controls.** The caller supplies the frozen operation, Unicode scalar span and operation-specific fields. The [host](../../comparison-48/v25/host/host.mjs) must produce all 1,000 exact targets and reject 3,000 requests with an invalid boundary, unknown operation or extra key.
2. **Gate controls.** The [gate](../../comparison-48/v251/gate/gate.mjs) must release a separate copy of each complete, exact reply. For each prompt it must halt on a changed byte, missing byte, appended newline, length stop, error status, partial reply, out-of-range span and extra request key. All 8,000 failures must return a null output. Every decision must retain `RECORD_ONLY`, `NONE` and `finalMeaningAllowed: false`.
3. **Recorded replies.** The test replays every available round under `../logs/`. It checks all 1,048 IDs in order and evaluates only W0001 through W1000. The final 48 historical positions stay outside all counts. A release requires a complete stop and exact UTF-8 bytes of the decoded reply. No typography adjustments apply here. Incomplete replies count among halts. The controls and replays never add to the model score.

The lock and input digests are checked before replay. Filenames such as `m0-2.6-r1.jsonl` identify the model index, instruction condition and repeat. Each log must be complete and ordered. Missing logs are listed separately and contribute no simulated observations. Both control suites run even when all logs are absent. `--require-all` exits with code 2 if any of the 18 logs is missing or any main position is unrecorded. Only actual records are replayed. A final ordered prefix is admissible for a time-limited job. Wrong IDs, extra rows and empty logs fail the test. The flag also requires all 18,000 primary positions.

`--json` includes file digests, counts by run, section and split, pooled counts and the missing filenames. Pooled totals describe replay traffic across repetitions. The first pass remains the primary model comparison.

The caller chooses the span and, for scope tasks, supplies both labels. Equality of those labels decides the requested bit. This test cannot establish that an event occurred or grant permission to act. The rule also covers “PASS”, “HALT”, “beforeword” and every word in this report.
