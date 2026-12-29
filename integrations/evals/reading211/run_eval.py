"""Run one native evaluation; show the original, disaggregated totals."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from study211 import DATA, dataset, smoke, passed, run, score, total


def checked(rows):
    outputs = {}
    for uid, raw, ok in rows:
        if uid in outputs or ok != passed(score(uid, raw)):
            raise ValueError(f"Duplicate or inconsistent framework result: {uid}")
        outputs[uid] = raw
    return outputs


def harness(ids, settings, tmp):
    from datasets import Dataset
    from lm_eval.api.model import LM
    from lm_eval.api.task import ConfigurableTask
    from lm_eval.evaluator import evaluate

    class Conversations(LM):
        def generate_until(self, requests, **kwargs):
            return [run(req.args[0], **settings) for req in requests]

        def loglikelihood(self, requests, **kwargs):
            raise NotImplementedError

        def loglikelihood_rolling(self, requests, **kwargs):
            raise NotImplementedError

    class Study(ConfigurableTask):
        def download(self, dataset_kwargs=None, **kwargs):
            self.dataset = {"test": Dataset.from_dict({"case_id": ids})}

        def process_results(self, doc, results):
            return {"exact_match": int(passed(score(doc["case_id"], results[0])))}

    name = "beforeword211"
    study = Study(config=dict(task=name, test_split="test", output_type="generate_until",
                              generation_kwargs=dict(temperature=0, do_sample=False, max_gen_toks=80, until=[]),
                              doc_to_text="{{case_id}}", doc_to_target="{{case_id}}",
                              metric_list=[dict(metric="exact_match", aggregation="mean",
                                                higher_is_better=True)]))
    results = evaluate(lm=Conversations(), task_dict={name: study}, bootstrap_iters=0,
                       log_samples=True)
    rows = results["samples"][name]
    return checked((row["doc"]["case_id"], row["filtered_resps"][0], row["exact_match"])
                   for row in rows)


def inspect_ai(ids, settings, tmp):
    import asyncio
    from inspect_ai import Task, eval as evaluate
    from inspect_ai.dataset import Sample
    from inspect_ai.model import ModelOutput
    from inspect_ai.scorer import Score, accuracy, scorer
    from inspect_ai.solver import solver

    @solver
    def conversation():
        async def solve(state, generate):
            raw = await asyncio.to_thread(run, state.input, **settings)
            state.output = ModelOutput.from_content(model="beforeword211", content=raw)
            return state
        return solve

    @scorer(metrics=[accuracy()])
    def strict():
        async def evaluate_case(state, target):
            counts = score(state.input, state.output.completion)
            return Score(value=int(passed(counts)), metadata=counts)
        return evaluate_case

    task = Task(name="beforeword211", dataset=[Sample(input=u, id=u) for u in ids],
                solver=conversation(), scorer=strict())
    log, = evaluate(task, model="mockllm/model", display="none", log_dir=str(tmp),
                    max_samples=1, fail_on_error=True)
    if log.status != "success":
        raise RuntimeError(log.error.message if log.error else log.status)
    return checked((s.id, s.output.completion, s.scores["strict"].value) for s in log.samples)


def promptfoo(ids, settings, tmp):
    script = (HERE / "provider.py").as_uri()
    config = {"prompts": ["{{case_id}}"], "providers": [
        {"id": script, "config": {"study": settings}}],
        "defaultTest": {"assert": [{"type": "javascript", "value": (HERE / "assertion.cjs").as_uri()}]},
        "tests": [{"vars": {"case_id": u}} for u in ids]}
    cfg = tmp / "promptfooconfig.json"
    out = tmp / "results.json"
    cfg.write_text(json.dumps(config), encoding="utf-8")
    env = dict(os.environ, PROMPTFOO_DISABLE_TELEMETRY="1", PROMPTFOO_DISABLE_UPDATE="1",
               PROMPTFOO_PYTHON=sys.executable, PYTHONDONTWRITEBYTECODE="1",
               PROMPTFOO_CONFIG_DIR=str(tmp / "config"))
    result = subprocess.run(["promptfoo", "eval", "-c", str(cfg), "--no-cache", "--no-write",
                             "--no-table", "--max-concurrency", "1", "-o", str(out)],
                            cwd=tmp, env=env)
    if result.returncode not in (0, 100):
        raise RuntimeError(f"Promptfoo exited {result.returncode}")
    data = json.loads(out.read_bytes())["results"]
    if data["stats"].get("errors"):
        raise RuntimeError("Promptfoo reported execution errors")
    return checked((row["vars"]["case_id"], row["response"]["output"], row["success"])
                   for row in data["results"])


def main():
    runners = {'lm-eval':harness,'inspect':inspect_ai,'promptfoo':promptfoo,'cli':None}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('runner',choices=runners,nargs='?',default='cli')
    parser.add_argument('--smoke',action='store_true')
    parser.add_argument('--mode',choices=('plain','guided'))
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--model',type=int,choices=range(4),help='Replay model index (default 0)')
    source.add_argument('--responses',type=Path,help='External JSONL trace file')
    source.add_argument('--port',type=int,help='Opt into local chat inference')
    parser.add_argument('--local-model')
    args = parser.parse_args()
    if (args.port is None)!=(args.local_model is None):
        parser.error('Supply both --port and --local-model')
    if args.responses is not None and args.mode is not None:
        parser.error('External replies cannot be labelled as a published mode')
    settings = dict(mode=args.mode or 'guided')
    if args.responses is not None:
        settings.update(mode='external',source=str(args.responses.resolve(strict=True)))
        origin='external'
    elif args.port is not None:
        settings.update(port=args.port,local_model=args.local_model)
        origin='loopback-unconstrained'
    else:
        settings.update(source=args.model or 0)
        origin='recorded'
    ids=smoke() if args.smoke else list(dataset())
    with tempfile.TemporaryDirectory() as tmp:
        runner=runners[args.runner]
        if runner is None:
            outputs={uid:run(uid,**settings) for uid in ids}
        else:
            outputs=runner(ids,settings,Path(tmp))
    counts=total(outputs,ids)
    print(json.dumps(dict(runner=args.runner,origin=origin,mode=settings['mode'],
                          model=args.local_model or (settings['source'] if origin=='recorded' else None),
                          smoke=args.smoke,**counts),ensure_ascii=False))


if __name__=='__main__':
    main()
