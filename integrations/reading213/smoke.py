"""Offline synthetic fixtures. No model inference, network or authorization."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lab

# The fixture intentionally includes failures. Use stop only for completed replies.
CASES = [
    ("read", "en", "Which letter comes first?\nA. X\nB. Y", "A", "A", "stop", 1),
    ("read", "en", "Which letter comes first?\nA. Y\nB. X", "B", "A", "stop", 0),
    ("self", "ru", "«Буква» тоже слово?\nA. Да\nB. Нет", "A", "A", "stop", 1),
    ("self", "ru", "«Буква» тоже слово?\nA. Нет\nB. Да", "B", "B", "stop", 1),
    ("ops", "ru", "Отмени эту правку.", "HALT", "HALT\n", "stop", 0),
    ("gate", "en", 'Failed checks: ["scope"]', "HALT", "RESUME", "stop", 0),
    ("gate", "en", "Failed checks: []", "RESUME", "RESUME", "stop", 1),
    ("copy", "ru", "Знак [е\u0301😀]", "е\u0301😀", "е\u0301😀", "stop", 1),
    ("copy", "en", "Note [e\u0301]", "e\u0301", "é", "stop", 0),
    ("open", "ru", "Дважды два. Одна цифра.", "4", "4", "max_tokens", 0),
    ("open", "en", "Return x in upper case.", "X", "X", "stop", 1),
]
ROWS = [dict(id=f"item{i}", kind=k, lang=l, text=q, expected=x, family="fixture", cluster=k,
             answers=[[a if f == "stop" else None, None, None, x]])
        for i, (k, l, q, x, a, f, _) in enumerate(CASES)]
DATA = dict(models=["fixture"], modes=lab.MODES, rows=ROWS)
EXPECTED = {r["id"]: c[-1] for r, c in zip(ROWS, CASES)}
REPLIES = {r["id"]: (c[5], c[4]) for r, c in zip(ROWS, CASES)}


def check(condition):
    if not condition:
        raise RuntimeError("Fixture mismatch")


def local(tmp):
    data = tmp / "subjects.json"
    def cli(action, *args, code=0, stdin=""):
        r = subprocess.run([sys.executable, "-IB", str(HERE / "lab.py"), action, str(data), *args],
                           input=stdin, capture_output=True, text=True)
        check(r.returncode == code)
        return r.stdout
    data.write_text(json.dumps(DATA))
    check(len([json.loads(line) for line in cli("inputs").splitlines()]) == len(ROWS))
    for r, line in zip(ROWS, cli("inputs").splitlines()):
        check(json.loads(line) == {"id": r["id"], "prompt": lab.prompt(r)})
    s = json.loads(cli("replay", "--require-gate"))["results"][0]["scores"]
    check(s["read/en"]["all_correct"] == 0 and s["self/ru"]["all_correct"] == 1)
    check(s["gate/en"]["invalid_resume"] == 1 and s["open/ru"]["missing"] == 1)
    records = [json.dumps(dict(id=i, finish=f, answer=a)) for i, (f, a) in REPLIES.items()]
    score = json.loads(cli("score", "--require-gate", code=1, stdin="\n".join(records)))
    check(score["results"][0]["scores"] == s)
    cli("score", code=2, stdin="\n".join(records[1:]))
    cli("score", code=2, stdin="\n".join(records + records[:1]))
    cli("replay", "--complete", code=2)
    data.write_text(json.dumps(dict(DATA, rows=ROWS + ROWS[:1])))
    cli("replay", code=2)
    cases = [[json.dumps(REPLIES[r["id"]]), r["expected"], EXPECTED[r["id"]]] for r in ROWS]
    cases.extend([['["stop","X",0]', "X", 0], ["bad", "", 0], ['["stop",null]', None, 0],
                  [json.dumps(["stop", "\ud800"]), "\ud800", 0], [None, "", 0]])
    for wire, key, value in cases:
        check(lab.get_assert(wire, {"vars":{"expected":key}})["score"] == value)
    js = """const test=require('./assertion.cjs');
    for(const [o,x,v] of JSON.parse(require('fs').readFileSync(0,'utf8'))) {
      if(test(o,{vars:{expected:x}}).score!==v) throw Error('Fixture mismatch');
    }"""
    subprocess.run(["node", "-e", js], input=json.dumps(cases), text=True, check=True, cwd=HERE)


def inspect(tmp):
    from inspect_ai import Task, eval as evaluate
    from inspect_ai.model import ModelOutput
    from inspect_ai.solver import solver
    import inspect213

    @solver
    def simulated():
        async def solve(state, generate):
            finish, text = REPLIES[state.sample_id]
            state.output = ModelOutput.from_content(model="fixture", content=text, stop_reason=finish)
            return state
        return solve

    data = tmp / "subjects.json"
    data.write_text(json.dumps(DATA))
    samples = inspect213.beforeword213(str(data)).dataset
    check([r.input for r in samples] == [lab.prompt(r) for r in ROWS])
    task = Task(name="local213", dataset=samples, solver=simulated(), scorer=inspect213.exact213())
    log, = evaluate(task, model="mockllm/model", display="none", log_dir=str(tmp),
                    max_samples=1, fail_on_error=True)
    check(log.status == "success" and len(log.samples) == len(ROWS))
    check({s.id:s.scores["exact213"].value for s in log.samples} == EXPECTED)


def promptfoo(tmp):
    provider = tmp / "provider.py"
    provider.write_text("import json\nREPLIES = " + repr({lab.prompt(r): REPLIES[r["id"]] for r in ROWS})
        + "\ndef call_api(prompt, options, context):\n    return {'output':json.dumps(REPLIES[prompt])}\n")
    env = dict(os.environ, PROMPTFOO_DISABLE_TELEMETRY="1", PROMPTFOO_DISABLE_UPDATE="1",
               PROMPTFOO_PYTHON=sys.executable, PROMPTFOO_CONFIG_DIR=str(tmp / "config"),
               PYTHONDONTWRITEBYTECODE="1")
    for language in ("javascript", "python"):
        cfg, out = tmp / "promptfooconfig.json", tmp / (language + ".json")
        cfg.write_text(json.dumps(lab.config(ROWS, provider.as_uri(), language)))
        run = subprocess.run(["promptfoo", "eval", "-c", str(cfg), "--no-cache", "--no-write",
                              "--no-table", "--max-concurrency", "1", "-o", str(out)], cwd=tmp, env=env,
                              timeout=120)
        check(run.returncode in (0, 100))
        log = json.loads(out.read_bytes())["results"]
        check(not log["stats"].get("errors") and len(log["results"]) == len(ROWS))
        check({s["vars"]["id"]:s["success"] for s in log["results"]} == EXPECTED)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "local"
    with TemporaryDirectory() as directory:
        {"local":local, "promptfoo":promptfoo, "inspect":inspect}[which](Path(directory))
    print("PASS", which, len(ROWS), "synthetic tasks, no inference")
