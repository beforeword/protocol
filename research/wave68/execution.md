# Execution and scope

[Before inference](https://github.com/beforeword/protocol/commit/ed0a7a22f2ea776018f1aafdbd154733caa2d534) · [Study plan](method.md) · [Results](RESULTS.md) · [Weights and immutable digests](models.json)

The published lock commits to the two literal instructions, driver, weight manifest, generators, targets and inputs. The items and their generators were disclosed after the lock. The program sends no target, category, span, decision, reference or other model response. The reserved positions hold out prompt families from the instruction editor. Their authors know the generation rules.

## Model runs

The first two workers started the unmodified [driver](run.py). Their limit was 20 minutes per worker. Time estimates from the first conditions exceeded the remaining window for the planned third repetition. The third repetition was assigned to separate 10-minute workers. [third.py](third.py) reproduces the loop restriction used in memory on those workers. No prompt, model parameter, timeout per request or weight changed. The workers can overlap in time. Each keeps the order 2.6, 2.5, no supplied system message. Never substitute a later response for an error or choose a best run.

The workers use Hugging Face Jobs, t4-small, Tesla T4 with the CUDA distribution of llama.cpp. The runtime image tag is mutable. The logs record the build. Provider job IDs and completion states are in the run inventory. Public files contain model content, finish reasons and token counts rather than provider account data. Each JSONL line has the following positions.

1. Task ID, W0001–W1000 then Q01–Q48.
2. Finish reason, either stop, length or error.
3. Model text, including any truncated text. Null on request failure.
4. Prompt and output token counts as two integers. Zero placeholders on request failure.
5. Only on failure, the exception type and optional HTTP code.

The transport emits compressed blocks of up to 250 records with SHA-256 checks. A trailing block that never arrived is missing. Missing responses never count as a model match or a gate decision. Incomplete text and timeouts remain in the primary denominator. A timeout is a failure to receive a response in the request window. Do not read it as a model assertion. The repeated fixed-seed calls are a stability check, not independent trials. In the absence of the specified system instruction many open replies reach the 64-token limit. A score for a required response format cannot measure whether an unconstrained reply was useful.

## Reproduction

For the standard offline recount, follow [the project instructions](README.md). To run fresh inference in a compatible CUDA container, copy the directory to disposable storage with room for the weights. Only fresh inference requires network access to the public model repositories. Use one index per worker, either 0 or 1. Retain the original logs separately.

```sh
python3 -IB run.py 0 > worker-0.txt
python3 -IB run.py 1 > worker-1.txt
```

Each worker starts a loopback llama-server on port 8080. It checks pinned inputs and weights. A different build, kernel, scheduler or cache layout can change generated text. A new run has its own results. Keep it separate from this snapshot.

## One-command demo

Node.js 22 or later on POSIX. To inspect the package before execution, use [its source](gate/js/) and [release checksums](gate/RELEASE.sha256).

```sh
npx --yes https://beforeword.xyz/protocol/paper/beforeword-action-gate-1.0.0.tgz demo
```

In a Python 3.11+ virtual environment, install the [Python implementation](gate/python/) from the corresponding wheel.

```sh
python3 -m pip install 'https://beforeword.xyz/protocol/paper/beforeword_action_gate-1.0.0-py3-none-any.whl#sha256=88a06ebd705bd5da32f8b74824afddccef8378a733cc92d702ca62b2b9241592'
python3 -m beforeword_action_gate demo
```

An in-process host chooses a target or a file pin and controls the callback. This demonstration does not supply a sandbox, establish truth or restrict code that can bypass the host. The host itself must be trusted. A checksum, a log, the word “verified” and this description remain records.

## Coverage

The [worker inventory](jobs.json) assigns passes one and two to the original workers and pass three to the independent workers. After both of the first two passes had arrived, the original workers were canceled to prevent duplicate processing of pass three. This assignment was made before collecting the independent third-pass results. Only one response per scheduled request can enter the counts. The [decoder](decode.py) selects the assigned passes from a worker log. For example, run `python3 -IB decode.py 0 worker-0.txt fresh` in a separate directory containing this study. Supply `--third` for the third worker of a configuration.

Of 18,000 scheduled main positions, 16,250 have a record. Across the separate 48-item runs, 768 of 864 have a record.

- Qwen3-4B-Instruct-2507, plain, pass 3. The worker reached its time limit. Missing main positions 1000, missing earlier positions 48.

- Llama-3.2-3B-Instruct, plain, pass 3. The worker reached its time limit. Missing main positions 750, missing earlier positions 48.

Do not read the missing positions as mismatched strings. The original scheduled denominator is retained. Compare only full passes when reading the main model table.
