# beforeword 2.18 · Hugging Face Jobs

Kirill Shebetov · [beforeword](https://beforeword.xyz/protocol/)

Each item is one fresh chat. The worker receives the question and mode instructions without the reference output or scorer. Each of three model checkpoints has 10,000 scheduled inputs in each of three modes. The study can be replayed without access to the original author’s account or site.

| Index | Checkpoint | Quantization |
| --- | --- | --- |
| 0 | Qwen3-30B-A3B-Instruct-2507 | Q4_K_M |
| 4 | gemma-4-26B-A4B-it | UD-Q4_K_M |
| 2 | Llama-3.3-70B-Instruct | Q4_K_M |

Exact revisions, source URLs, sizes and file digests are in [panel.json](runner/panel.json). The worker checks model bytes before starting the server. The container target is recorded in [lock.json](runner/lock.json). The runtime build and GPU are recorded per job. GGUF weights are downloaded separately under the respective model terms.

## Protocol

Mode 0 omits the system turn. Modes 1 and 2 each prepend the corresponding system string in [instructions.json](runner/instructions.json). The user turn comes from the unchanged question field. No answer options are passed to a decoder outside the question. A separate synthetic startup check uses a grammar. Actual study requests use no grammar, no tools and no conversation history.

The server has 128 slots, each with 1,024 tokens of context. Decoding uses temperature 0, seed 42 and a 96-token output ceiling. The scheduled blocks have 1,000 IDs each, grouped by language within a block. Blocks for mode 2 precede mode 1, then mode 0 in the schedule. Jobs may process disjoint blocks in parallel. Batching, hardware, model templates and quantization can affect results, including at temperature zero.

Each record contains the integer question ID, integer mode, final text or null, and status. The worker withholds non-final channels, outputs longer than 192 Unicode code points and texts matching the fixed disclosure filters. A withheld reply is unavailable for literal comparison. A filter can also withhold ordinary text. No output is trimmed or normalized. The only retries on a completed block are service or envelope errors, up to two extra calls. The reported counts refer to recorded slots, not individual HTTP attempts. Interruptions can leave unrecorded blocks. A continuation requests only missing blocks.

## Check the archive

From this directory, use unoptimized Python 3.12. An offline check matches block SHA-256 digests to the job receipts, verifies key coverage and writes three sorted JSONL files. Each compressed block is zlib over UTF-8 JSONL. The receipt copies are records supplied with the release and are not independent attestations.

```sh
python3 -B check.py
python3 -B verify218.py
```

The independent Node.js 22+ check reads the compressed archive directly, with no Python dependency. If the reconstructed JSONL files are present, their exact bytes must also match.

```sh
node audit.mjs
```

## Run a separate replay

Inside the published llama.cpp CUDA image, with the GPU exposed, Python 3.12, curl, network access to Hugging Face, the supplied questions file and sufficient disk space for the weights, run one 1,000-question block in mode 2.

```sh
python3 -B reproduce.py 0 /data/questions.jsonl /data/replay --mode 2 --block 0
```

Use a fresh output directory. Omitting both optional flags runs all three modes on 10,000 questions each. A hosted GPU incurs charges. Keep the new outputs separate from the published records.
