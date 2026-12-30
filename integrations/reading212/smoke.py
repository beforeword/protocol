"""Kirill Shebetov · beforeword.xyz · Run synthetic local framework checks."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from test_bridge import CASES

TESTS = {f"case{i}": row for i, row in enumerate(CASES)}


def run_inspect(tmp):
    from inspect_ai import Task, eval as evaluate
    from inspect_ai.dataset import Sample
    from inspect_ai.model import ModelOutput
    from inspect_ai.solver import solver
    from inspect212 import exact_copy_212

    @solver
    def simulated():
        async def solve(state, generate):
            _, finish, text, _ = TESTS[state.sample_id]
            state.output = ModelOutput.from_content(
                model="fixture", content=text, stop_reason="stop" if finish == "stop" else "max_tokens")
            return state
        return solve

    dataset = [Sample(id=key, input=key, metadata={"source": row[0]})
               for key, row in TESTS.items()]
    task = Task(name="beforeword212", dataset=dataset, solver=simulated(), scorer=exact_copy_212())
    log, = evaluate(task, model="mockllm/model", display="none", log_dir=str(tmp),
                    max_samples=1, fail_on_error=True)
    if log.status != "success":
        raise RuntimeError(log.error.message if log.error else log.status)
    for s in log.samples:
        output = s.scores["exact_copy_212"]
        if output.metadata["resume"] is not False or output.metadata["authority"] != "none":
            raise ValueError("Unexpected authority")
        yield s.id, output.value


def run_harness(tmp):
    from datasets import Dataset
    from lm_eval.api.model import LM
    from lm_eval.api.task import ConfigurableTask
    from lm_eval.evaluator import evaluate
    from bridge import lm_exact_copy

    class Replay(LM):
        def generate_until(self, requests, **kwargs):
            return [json.dumps(TESTS[req.args[0]][1:3]) for req in requests]

        def loglikelihood(self, requests, **kwargs):
            raise NotImplementedError

        def loglikelihood_rolling(self, requests, **kwargs):
            raise NotImplementedError

    class Copies(ConfigurableTask):
        def download(self, dataset_kwargs=None, **kwargs):
            self.dataset = {"test": Dataset.from_dict({
                "key":list(TESTS), "source":[row[0] for row in TESTS.values()]})}

        process_results = staticmethod(lm_exact_copy)

    name = "beforeword212"
    task = Copies(config=dict(task=name, test_split="test", output_type="generate_until",
                  generation_kwargs=dict(temperature=0, do_sample=False, max_gen_toks=128, until=[]),
                  doc_to_text="{{key}}", doc_to_target="{{key}}",
                  metric_list=[dict(metric="exact_match", aggregation="mean", higher_is_better=True)]))
    report = evaluate(lm=Replay(), task_dict={name:task}, bootstrap_iters=0, log_samples=True)
    for row in report["samples"][name]:
        yield row["doc"]["key"], row["exact_match"]


def run_promptfoo(tmp):
    script = HERE.parent / "action-lab/adapters/provider.py"
    replies = tmp / "replies.json"
    replies.write_text(json.dumps({k:json.dumps([v[1], v[2]]) for k, v in TESTS.items()}))
    cfg = {"prompts": ["{{row}}"], "providers": [
        {"id":script.as_uri(), "config":{"replies":str(replies)}}],
        "defaultTest":{"assert":[{"type":"python", "value":(HERE / "bridge.py").as_uri()}]},
        "tests":[{"vars":{"row":k, "source":v[0]}} for k, v in TESTS.items()]}
    path = tmp / "promptfooconfig.json"
    path.write_text(json.dumps(cfg))
    out = tmp / "results.json"
    env = dict(os.environ, PROMPTFOO_DISABLE_TELEMETRY="1", PROMPTFOO_DISABLE_UPDATE="1",
               PROMPTFOO_PYTHON=sys.executable, PYTHONDONTWRITEBYTECODE="1",
               PROMPTFOO_CONFIG_DIR=str(tmp / "config"))
    run = subprocess.run(["promptfoo", "eval", "-c", str(path), "--no-cache", "--no-write",
                          "--no-table", "--max-concurrency", "1", "-o", str(out)],
                         cwd=tmp, env=env, timeout=120)
    if run.returncode not in (0, 100):
        raise RuntimeError(f"Promptfoo exited {run.returncode}")
    results = json.loads(out.read_bytes())["results"]
    if results["stats"].get("errors"):
        raise RuntimeError("Promptfoo reported evaluation errors")
    for row in results["results"]:
        yield row["vars"]["row"], row["success"]


def main():
    options = {"inspect":run_inspect, "promptfoo":run_promptfoo, "lm-eval":run_harness}
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("runner", choices=options)
    runner = cli.parse_args().runner
    with TemporaryDirectory() as tmp:
        results = list(options[runner](Path(tmp)))
    expected = {key:row[-1] for key, row in TESTS.items()}
    if len(results) != len(expected) or dict(results) != expected:
        raise ValueError(f"{runner} scores differ from the fixtures: {results}")
    print(f"PASS {runner} · {len(results)} synthetic scores · no inference or authorization")


if __name__ == "__main__":
    main()
