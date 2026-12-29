# Reading instruction 2.6 · Prompt overlap and ten additional tests

[Русский](README.ru.md) · [A01–A10](cases.json) · [Llama](local-0.json) · [Qwen](local-1.json) · [GGUF](models.json) · [Python](replay.py)

The earlier [English self task](https://huggingface.co/datasets/beforeword/protocol/tree/94e820a117f9ad602606614803803f8a298ca1a3) with ID `self:en-self-2` asks for the single lowercase string `no`. [W0451](https://beforeword.xyz/protocol/benchmark/results/?task=W0451&model=0&repeat=1#wave68-replies) uses the same question and requires a different line with instruction 2.6.

> No. “reason” is a learned word written with conventional letters of the alphabet.

Both “no” and “reason” are included. The same rule applies to every word in the line, each score and beforeword itself. Only this wording matched across the 1,000 and the earlier prompt fields checked. The 48 earlier English bridge prompts remain entirely separate.

The ten additional prompts were written after the primary comparison. They were checked against the earlier fields and the 1,000 main prompts. All ten were new both literally and after NFKC, case folding and whitespace collapse. This overlap check never transforms a model response. The primary prompts, targets and counts are unchanged.

One pass per model and condition, exact completed strings out of ten. These CPU configurations and the additional questions differ from the main experiment. Do not pool the results.

| Local configuration | 2.6 | 2.5 | No supplied system message |
| --- | ---: | ---: | ---: |
| Llama-3.2-1B-Instruct | 2/10 | 3/10 | 4/10 |
| Qwen2.5-1.5B-Instruct | 4/10 | 4/10 | 4/10 |

Python 3.11+ for the offline recount. The overlap script needs PyArrow and a directory with the five corresponding Parquet files at the linked Hub revision. For separate fresh runs, use an isolated copy with llama-cpp-python 0.3.38 and the verified weights. Run `python3 -IB replay.py 0 /path/to/weights` or replace 0 with 1. Fixed seed 42, temperature 0, maximum 64 generated tokens. Each request starts a new conversation.

```sh
python3 -IB replay.py
python3 -B overlap.py /path/to/parquet
```
