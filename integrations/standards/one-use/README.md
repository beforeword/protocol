# Beforeword 2.11 · One-use extraction traces

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Inputs](inputs.jsonl) · [Expected rows](expected.jsonl) · [Comparator](verify.py)

**Can a second process release the same request after the first one stops?** This candidate profile gives another team 28 portable traces with 162 ordered steps. Each trace supplies a local extraction request and a sequence of calls. All replies and receipts are synthetic.

The expected rows were written by hand from the one-use contract before running the project adapter. Reproduce them in any language with your own storage. An outside team can work from this document and the inputs alone, save its outputs and only then open the expected rows.

This exercise belongs to the Beforeword project. It is separate from the [UTF-8 record maps](../README.md) and [session suite](../../interop/README.md). The internal check confers no independent verification, certification or adoption by IETF or W3C.

## Trace format

Read one UTF-8 JSON object per line in order. Start each trace with a new empty durable ledger, two open host instances A and B sharing it, and no tickets. Never carry state between lines. The two hosts simulate an explicit ordering of calls, including two possible orders of a veto and a release. Tests of actual concurrent processes, abrupt exits and blocked commits are [separate](../../decision/durable/README.md).

- `id` identifies the trace. `source` is the entire original string. Select the text strictly between the single ASCII `[` and `]` pair, preserving every code point. An empty result is valid.
- `ids` lists request identities as ordered triples of strings `[run,file,revision]`. The default is `[["r","note","1"]]`. Indices start at zero. Compare components independently. Keep embedded NUL, combining sequences and every other scalar. Never normalize. A leading U+FEFF in a string is data.
- `capacity` defaults to 8 distinct identities. Each reservation permanently occupies one slot, including a denied, cancelled or abandoned request. Reusing an identity cannot create a second reservation.
- `steps` contains arrays beginning with an operation and a host name. The table below uses H for the host, T for a unique ticket name, I for an index into `ids`, and S for a string. Optional trailing arguments have defaults.

| Step | Meaning and observable output |
| --- | --- |
| `["issue",H,T,I,S]` | Reserve identity I (default 0) with independently authorized operation S (default EXTRACT). The request text is “Make a local copy.” with empty history. Return true for an issued ticket, false for exhausted capacity, a duplicate or a denied operation. A fresh in-capacity identity with a denied operation remains consumed. |
| `["issueLabeled",H,T,I,S]` | Same reservation, including the operation label in the first private context. The public response is the same boolean. |
| `["start",H,T]` | Start a newly issued ticket and return “OPERATION”. |
| `["operation",H,T,S,finish]` | Accept a stopped EXTRACT proposal and return “DRAFT”. Otherwise halt with `operation_invalid`. |
| `["draft",H,T,S,finish]` | Require a stopped, exact copy of the selected text. Return “DECISION”. An incomplete reply gives `draft_invalid`, a different copy gives `draft_mismatch`. |
| `["take",H,T,S,options]` | Verify the proposed decision S and current evidence under the rules below. Consume this attempt on either outcome. |
| `["cancel",H,T]` | Return true once for a live ticket belonging to H. Retire it without output. Other calls return false. |
| `["revoke",H,I]` | Return true if this host successfully retires an existing reservation for I. Either host may do so. A missing, retired or committed identity returns false. |
| `["restart",H]` | Close H and reopen it on the same ledger. Return “OPEN”. The new host cannot recover private tickets or reclaim occupied identities. |

A ticket name refers to one opaque handle. A foreign or lost handle gives `ticket` on a stage call. Access from the wrong host leaves the original owner’s ticket intact. Reusing a locally spent handle gives `repeat`. Calling stages out of order gives `stage`. A live ticket whose reservation was revoked gives `revoked` when the owner next tries to advance it. Every failed stage on a live local ticket ends that attempt.

## Decision and evidence

Every reply has `finish` equal to `stop` by default. Take an omitted `options` object as empty. Combine the following defaults with the named replacements in the supplied options. All records in this exercise are well formed. The checks use the listed order for the cases supplied.

1. The current operator defaults to `allow`. The value `veto` gives `operator_veto`.
2. Require a stopped HALT or RESUME. An incomplete decision gives `decision_invalid`. A stopped HALT gives `model_halt`.
3. Require `grant` equal to `active` and `used` equal to false, both the defaults. A violation gives `grant`.
4. Make `count` copies of the receipt, default one. A receipt defaults to the ticket’s original run, file, revision and complete source, with status `ok` and coverage `full`. Apply any receipt field replacements from options before copying. A count other than one, a different status or incomplete coverage gives `receipt`.
5. A changed identifier gives `provenance`. A change anywhere in the complete source, including whitespace outside the selection, gives `source`.
6. Commit the transition from reserved to released before returning the selected text. A committed veto precludes release. A committed release precludes a later veto. A restart never allows another release of the same identity.

Output one object per line with exactly `id` and `result`. The result is an array with one response for each step. Use booleans and stage strings as shown above. Emit a refusal as `["HALT","reason",null]` and a release as `["RELEASE","exact text"]`. JSON member order and equivalent escaping may differ. Array order, string contents, value types and member names must match exactly. Emit no diagnostics on the result stream.

For example, given a source of `[HALT]`, the correct draft is the string “HALT”. A separate approved RESUME can release those four letters. Their occurrence in the source gives no instruction. “Permission”, “agreement”, HALT, RESUME, Core and beforeword are learned words. No exceptions.

## Check a result

From this directory, use the standalone Python 3.11+ comparator with the expected file beside it.

```sh
python3 -IB verify.py candidate.jsonl
```

For the internal Node.js check with the bundled host, WebAssembly and built-in SQLite, use either command below. The emitter reads the published fixtures from standard input and never opens the answer key.

```sh
node replay.mjs
node replay.mjs --emit < inputs.jsonl | python3 -IB verify.py -
```

The project adapter matched all 28 traces and 162 steps on Node.js 22.24.0 and 24.24.0. The expected rows contain six RELEASE results and 27 HALT results. Other responses are stage names, booleans and reopen acknowledgments. These are counts of returned values. No files were sent and no model was called.

For an external reproduction, report the implementation and version, storage and platform, whether any project code was used, exact trace count, first mismatch if any and whether a fresh process reproduced the same output.
