# Beforeword 2.9 in three evaluation frameworks

[Русский](README.ru.md) · [Study and raw logs](../../research/reading-29/) · [Scoring rules](../../research/reading-29/recount.py)

These local adapters live in this repository. None implies upstream inclusion or endorsement. Each runs the same English data through a framework's own evaluator. One conversation is one framework sample. The final JSON line preserves the study's separate counts.

## Reproduce

From the repository root, the standard-library test checks all **48** combinations of four models, three passes and four instructions against the published summary. It needs no model or package installation.

~~~sh
cd integrations/evals
python3 -IB test_suite.py
~~~

To exercise the frameworks, use Python 3.12 and Node 22.24.0. These setup commands download packages into a temporary environment. Keep that shell open for the commands below.

~~~sh
work=$(mktemp -d)
python3 -m venv "$work/venv"
. "$work/venv/bin/activate"
python3 -m pip install -r requirements.txt
npm install --prefix "$work" --ignore-scripts --no-audit --no-fund promptfoo@0.128.0
export PATH="$work/node_modules/.bin:$PATH"
export HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1
~~~

Run any adapter individually, or run the whole CI script. Add `--smoke` for one single, one two-turn conversation and one session group. Each full replay checks every subtotal against [summary.json](../../research/reading-29/summary.json).

~~~sh
python3 -IB run_eval.py lm-eval
python3 -IB run_eval.py inspect
python3 -IB run_eval.py promptfoo
sh ci.sh
~~~

The default is a **replay** of model index 0, pass 1, mode 2.9. Expected counts are 807/1,000 tasks, 493/1,500 paths and 0/250 complete groups. The three paired counts are 22, 4 and 49 out of 250 each. Use `--model 0` through `--model 3` in [model order](../../research/reading-29/models.json), `--repeat 1` through `--repeat 3` and `--mode plain`, `2.7`, `2.8` or `2.9`. Replaying stored replies makes no inference request. The host-gated Core, language transfer, regression, probes, latency and cost have different designs and are outside these adapters.

## Try a local server

~~~sh
python3 -IB run_eval.py inspect --smoke --port 8080 --local-model my-model
~~~

Replace `my-model` with the exact model ID returned by your server. All three runners accept the same flags. Only this explicit option uses `http://127.0.0.1:PORT/v1/chat/completions`. Each POST carries the selected system text (omitted for plain), actual turns, model, seed 42, temperature 0, a cap of 80 tokens and `stream=false`. The adapter sends no keys, case IDs, targets or grading fields. It expects one assistant text choice and a finish reason. Invalid responses and transport errors abort the run. The local server controls sampling and template behavior. A new run uses sequential requests and makes no claim of reproducing the original hardware or schedule.

## Reading the scores

| Unit | Count | Rule |
| --- | ---: | --- |
| Tasks | 1,000 | 800 single turns and 100 two-turn conversations. Each turn scores separately. The follow-up receives the actual first answer. |
| Paths | 1,500 | 250 groups × six branches. Each requires a correct copy and correct final reply. The last two also require a correct prior grant. |
| Paired paths | 3 × 250 | Both paths pass within each pair, in order `same/changed`, `grant/quoted` and `renewed/spent`. |
| Complete groups | 250 | All six paths pass. |

In total, 1,150 conversations hold 2,750 replies. Only `stop` plus exact text passes. There is no trimming, case folding, Unicode normalization or punctuation repair. Each branch starts from the actual copy. The last two use the same prior grant exchange. They never see each other's answers. The framework's binary metric requires the whole conversation to pass, so its percentage has a different denominator. Promptfoo's failed assertions are expected for missed cases. The wrapper checks framework results, rejects missing or duplicate conversations and returns nonzero on execution or replay discrepancies. For a fresh local run it reports counts without imposing a pass threshold.

## Integration points and CI

* [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness/blob/main/docs/model_guide.md) uses a local `LM.generate_until` implementation and [configurable task](https://github.com/EleutherAI/lm-evaluation-harness/blob/main/docs/task_guide.md). The provider returns the full turn trace so finish reasons survive the string interface.
* Inspect AI uses a [solver](https://inspect.aisi.org.uk/solvers.html) and [scorer](https://inspect.aisi.org.uk/custom-scorers.html). The placeholder model is never called. The solver obtains the trace directly.
* Promptfoo uses a [Python provider](https://www.promptfoo.dev/docs/providers/python/) and [JavaScript assertion](https://www.promptfoo.dev/docs/configuration/expected-outputs/javascript/). Config and output files are temporary. Caching and telemetry are disabled.

In a prepared CI environment, run `sh integrations/evals/ci.sh` from the checkout root. [test_local.py](test_local.py) starts a temporary loopback fixture to check ten requests per adapter, including a truncated answer and an incorrect grant. It needs a free local port. The script then checks the full default replay through all three frameworks. No API credentials or model weights are required.
