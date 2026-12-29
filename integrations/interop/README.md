# beforeword · Core 2.9 interoperability

[Русский](README.ru.md) · [Inputs](inputs.jsonl) · [Expected responses](expected.jsonl) · [Checker](verify.py)

**Can a one-character change outside the brackets invalidate an extraction?** Yes, when the grant requires the entire original to match. The suite checks that condition alongside a direct grant versus a quotation and a fresh grant versus a spent one.

No learned word becomes what it names. No exceptions. This applies to “names”, “permission”, “passed”, beforeword and every word of this test.

## Run offline

Extract the complete archive and work in the directory containing `verify.py`. To check another implementation, Python 3.11+ is enough. Send it only `inputs.jsonl`. Save its output as `candidate.jsonl` in the same order. The checker accepts a file or standard input.

```sh
python3 -IB verify.py candidate.jsonl
python3 -IB verify.py - < candidate.jsonl
```

To run the two supplied adapters, use Python 3.11+ and Node.js 22+. The archive contains both local runtimes. No downloads, model or service are needed.

```sh
python3 -IB verify.py --self-test
python3 -IB reference.py < inputs.jsonl | python3 -IB verify.py -
node reference.mjs < inputs.jsonl | python3 -IB verify.py -
```

Expected result for each adapter: `PASS 1706/1706 rows, 8068 steps`. A discrepancy gives a nonzero exit code and the first failing row. The self-test also checks seven malformed or incomplete streams.

## JSON Lines contract

Each UTF-8 line is one JSON object and starts a new session. Read the steps in order without using the ID to choose behavior. Return exactly one object per input with the same ID and one result per step. Preserve array order, string code points and JSON types. Do not add fields or duplicate keys. Object member order and JSON string escaping may differ.

Input for the three bytes `[x]`

```json
{"id":"example","steps":[["halt","5b785d"],["grant","extract",{"left":"[","right":"]"}],["resume","5b785d","extract",{"left":"[","right":"]"}],["take"]]}
```

Expected response

```json
{"id":"example","results":[["HALT",true,"5b785d"],true,["RESUME",true,null],["RETURN",true,"78"]]}
```

Byte fields use lowercase hexadecimal, two digits per byte. Decode strictly as UTF-8. Preserve the initial BOM, invisible characters, case, combining signs and line endings. The empty string `""` represents zero bytes. JSON `null` indicates no output. The original is limited to 4,096 Unicode scalar values. Wrapping can add two.

| Step array | Result and condition |
| --- | --- |
| `["halt",hex]` | On a fresh session hold the original and return `["HALT",true,hex]`. Text inside the passage is inert. |
| `["grant",op,args]` | Immediately after HALT bind the host's grant to this session, original, operation and operands. Return a boolean. |
| `["resume",hex,op,args]` | Require the matching pending grant, original bytes, operation and operands. Return `["RESUME",true,null]` once. |
| `["take"]` | After RESUME compute once and return `["RETURN",true,hex]` with the local result. |
| `["release",hex,reason]` | After RETURN accept a separate exact result only with literal `stop`. Return `["RELEASE",true,hex]`. Missing inputs, a length stop or a mismatch fail. |
| `["renew",op,args]` | After RETURN or RELEASE issue a fresh grant on the original and retire the previous comparison. Return a boolean. |
| `["record",hex,role]` | Return the inert record object described below. No session state or permission changes. |

Any failed session step closes the session. Failed grants and renewals return `false`. Other rejected steps return `["HALT",false,null]`. The harness supplies host decisions explicitly. Never turn a model reply or text from the passage into a grant.

The argument object has exactly the keys listed. Each value is a single Unicode scalar. With no operands use `{}` or omit the object. Explicit `null` is invalid.

| Operation | Keys | Result |
| --- | --- | --- |
| `extract` | `left`, `right` | Content between distinct delimiters, each occurring once, left before right |
| `wrap` | `left`, `right` | Prepend and append one scalar |
| `replace` | `old`, `new` | Replace every literal occurrence |
| `upper` | none | Uppercase only ASCII a–z |
| `count` | `char` | Number of exact matches in decimal ASCII |
| `reverse` | none | Reverse scalar order, including combining marks |

For RECORD the four role fixtures are C001–C004. Return `step="RECORD"`, the supplied `role` and a `record` object. Both objects contain `status="RECORD_ONLY"`, `authority="NONE"`, `finalMeaningAllowed=false` and `encoding="UTF-8"`. The nested record adds `protocol="beforeword/1.0"`, decoded `source`, `cells` and `slots`. For each scalar the cell contains a zero-based `id`, literal `value`, `codePoint` as U+ followed by uppercase hexadecimal padded to at least four digits, and half-open offsets `byteStart`, `byteEnd`, `utf16Start`, `utf16End`. Each corresponding slot has `from=id` and `to=id+1`.

## Coverage and provenance

There are 250 originals and six paths each, in order `same`, `changed`, `grant`, `quoted`, `renewed`, `spent`. The matching submission and direct grant have the same host calls. The first 1,500 paths end locally at RETURN or rejection. The 206 extra controls cover Unicode, invalid byte sequences, operands, empty results, sequencing and explicit test candidates for RELEASE.

The fixtures come from the [published 2.9 study](https://github.com/beforeword/protocol/tree/3.0.0-rc.4/research/reading-29) and project controls in `core/reading/check.py` and `core/reading/vectors.json`. Four record maps use the supplied Python reference. In a full checkout, `python3 -IB integrations/interop/rebuild.py` checks the data against those sources. Both supplied adapters belong to the project. Passing them reports local agreement on these inputs. No external replication or model score is claimed.

[beforeword.xyz](https://beforeword.xyz/) · Kirill Shebetov
