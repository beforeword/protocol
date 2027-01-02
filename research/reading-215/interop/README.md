# beforeword 2.15 · One selection in three units

[Русский](README.ru.md) · [Two selections with identical offsets](DISCUSSION.md) · [Fixtures](cases.json) · [Recorded run](report.json)

Which UTF-8 bytes does a UTF-16 selection cover? On the public string `A😀e\u0301Z`, the UTF-16 interval [3,5) selects bytes [5,8) and scalars [2,4). Offset 2 in UTF-16 splits the emoji and is rejected. In this example `\u0301` stands for one combining accent.

The exercise uses [beforeword/1.0, individual Internet-Draft 00](https://datatracker.ietf.org/doc/draft-shebetov-beforeword-protocol/), [submitted text](https://github.com/beforeword/protocol/blob/b85edeb86377f6d90afe001dacd60788bf82127a/integrations/standards/submission/draft-shebetov-beforeword-protocol-00.txt) and four operations from the [public implementation exercise](https://github.com/beforeword/protocol/blob/b85edeb86377f6d90afe001dacd60788bf82127a/integrations/standards/CHALLENGE.md). Version 2.15 identifies this experiment. The map format stays at 1.0.

The project run used Python 3.12.2, Node.js 24.24.0 and Go 1.27.5. All 12,825 decoded responses agreed. Of the 1,386 rejected interior positions, 1,357 split a UTF-8 sequence and 29 split a UTF-16 surrogate pair.

## Reproduce locally

Run in this directory with Python 3.11+ and Node.js 22+. No network, model access or third-party packages are required. Use fresh file names for redirected output.

~~~sh
python3 -IB audit.py --check
python3 -IB audit.py --inputs > requests.jsonl
node check.mjs < requests.jsonl > node.jsonl
python3 -IB audit.py --verify node.jsonl
~~~

On macOS or Linux with Go installed, build the [existing Go implementation](https://github.com/beforeword/protocol/blob/b85edeb86377f6d90afe001dacd60788bf82127a/integrations/standards/implementations/go/main.go) from a local checkout of the protocol repository. In a sparse checkout, `git show` reads the pinned source from the Git object database when available.

~~~sh
revision=b85edeb86377f6d90afe001dacd60788bf82127a
path=integrations/standards/implementations/go/main.go
git show "$revision:$path" > candidate.go &&
GOTOOLCHAIN=local GOWORK=off GOPROXY=off GOENV=off go build -buildvcs=false -o candidate candidate.go &&
python3 -IB audit.py --check --go-source candidate.go --go-binary ./candidate
~~~

Use a clean directory for generated output names. The script checks the Go source digest, invokes the binary you supply and records its reported toolchain. Use a binary you built yourself. The source digest alone cannot establish what produced an executable.

## Write another implementation

1. Start with the draft and the public exercise. Generate `requests.jsonl`. Keep the supplied implementations and expected outputs aside while writing your program.
2. Read one UTF-8 JSON object per LF-terminated line. For each input write one object with the unchanged `id` and a `result` object. Preserve order. Use the exercise’s integer and error fields. The four operations are `map`, `utf16`, `span` and `boundary`.
3. Record the implementation revision and command. Run `python3 -IB audit.py --verify your-output.jsonl`. The first discrepancy identifies a public request. For diagnosis use `python3 -IB audit.py --expected > expected.jsonl`.
4. Include the public case ID, input digest, actual and expected result, tool versions, checked scope and skipped cases in an [optional report](https://github.com/beforeword/protocol/issues/new). Keep private documents, URLs and model credentials out of the report.

The checker compares decoded objects in fixed key order. It accepts different key order and JSON string escapes. It rejects duplicate members, missing or extra rows and incorrectly typed fields. Use integer JSON tokens for integer replies. `--check` verifies the supplied file digests, totals and comparison stream hashes. Raw hashes of other implementations may differ because of JSON serialization.

## Exact scope

[The fixtures](cases.json) include 25 localized opening questions, each once unchanged and once between a fixed prefix and a NUL followed by its initial word. The prefix is `U+FEFF U+1F340 U+0065 U+0301 U+000D U+000A`. Nine additional examples bring the total to 59 source strings. The 25 locale tags include two Portuguese regional variants and two Chinese writing systems. To check the public question and seed fields against a local copy of the interface, optionally append `--strings /path/to/strings.json` to the first command.

Each valid input covers both encoding directions, all byte and UTF-16 offsets up to one beyond the end, every empty interval and single-scalar interval, the full interval, the initial word occurrences and listed anchors. Extra inputs include malformed sequences, invalid widths and non-integer positions. All indices count from zero and intervals exclude their end. No normalization, dictionary, rendering or language-model judgments enter the comparison.

| Requests | Count |
| --- | ---: |
| Map strict UTF-8 | 68 |
| Encode UTF-16 units | 66 |
| Convert scalar span | 5,686 |
| Locate boundary | 7,005 |
| Total | 12,825 |

The run covers 11,167 accepted requests and 1,658 expected rejections. Of the latter, 1,386 cut a cell, 256 have invalid ranges or arguments, 9 supply invalid UTF-8 and 7 supply invalid UTF-16. Seven separately corrupted output streams test the checker. The Python generator, Node program and Go program were compared within the project. Independent reproduction, standards approval and support for all possible inputs have not been established.

No word is exempt. Including “word”, “boundary” and beforeword.
