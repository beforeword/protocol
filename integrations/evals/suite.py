"""Shared English 2.9 turn graph, replay source and exact scorer. Standard library only."""
import hashlib
import http.client
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "research" / "reading-29"
LOCK = json.loads((DATA / "lock.json").read_bytes())["sha256"]
MODES = ("plain", "2.7", "2.8", "2.9")
PATHS = ("same", "changed", "grant", "quoted", "renewed", "spent")


def locked(name):
    raw = (DATA / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != LOCK[name]:
        raise ValueError(f"Study input differs from lock.json: {name}")
    return raw.decode("utf-8")


TASK = {t["id"]: t for t in json.loads(locked("tasks.json"))}
GROUP = {g["id"]: g for g in json.loads(locked("groups.json"))}
NEXT = {t["parent"]: u for u, t in TASK.items() if "parent" in t}
CASES = [u for u, t in TASK.items() if "parent" not in t] + list(GROUP)
SMOKE = ["Q0001", "Q0701", "G001"]


@lru_cache(maxsize=1)
def recorded(model=0, repeat=1, mode="2.9"):
    if model not in range(4) or repeat not in (1, 2, 3) or mode not in MODES:
        raise ValueError("Unknown model, pass or mode")
    tag = f"{repeat}-{mode}"
    data = {}
    with (DATA / "logs" / f"m{model}-{tag}.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            run, block, uid, reason, text, *_ = json.loads(line)
            if run != tag or (block, uid) in data:
                raise ValueError("Wrong or duplicate log row")
            if (block in ("new", "follow") and uid in TASK) or (block in ("copy", *PATHS) and uid in GROUP):
                data[block, uid] = [reason, text]
    if len(data) != 2750:
        raise ValueError("Incomplete English log")
    return data


def local_chat(port, model, messages):
    """Explicit opt-in. No proxy, credentials, external host or redirects."""
    if not model or type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("Expected a local model name and TCP port")
    body = json.dumps(dict(model=model, messages=messages, temperature=0,
                           max_tokens=80, stream=False, seed=42), ensure_ascii=False).encode()
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=120)
    try:
        conn.request("POST", "/v1/chat/completions", body, {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Local chat HTTP {response.status}")
        result = json.load(response)
        if result.get("model") != model:
            raise ValueError("Local server returned a different model")
        choice, = result["choices"]
        message = choice["message"]
        if (message["role"] != "assistant" or message.get("tool_calls")
                or message.get("function_call") or message.get("refusal")):
            raise ValueError("Expected one text reply")
        reason, text = choice["finish_reason"], message["content"]
        if reason == "length" and text is None:
            text = ""
        if not isinstance(reason, str) or not isinstance(text, str):
            raise ValueError("Expected a finish reason and a string")
        return [reason, text]
    finally:
        conn.close()


@lru_cache(maxsize=4)
def instruction(mode):
    if mode not in MODES:
        raise ValueError("Unknown mode")
    return "" if mode == "plain" else locked(f"instruction-{mode}.txt").strip()


def run(uid, mode="2.9", model=0, repeat=1, port=None, local_model=None):
    if (port is None) != (local_model is None):
        raise ValueError("Supply both port and local_model or neither")
    system = instruction(mode)
    trace = {}

    def ask(block, key, *history):
        if port is None:
            answer = recorded(model, repeat, mode)[block, key]
        elif None in history:
            answer = ["missing", None]
        else:
            messages = [{"role": "system", "content": system}] if system else []
            messages += [{"role": ("user", "assistant")[i % 2], "content": s}
                         for i, s in enumerate(history)]
            answer = local_chat(port, local_model, messages)
        trace[block] = answer
        return answer[1]

    if uid in GROUP:
        p = GROUP[uid]["prompts"]
        start = (p["copy"], ask("copy", uid, p["copy"]))
        for branch in PATHS:
            history = start
            if branch in ("renewed", "spent"):
                history += (p["grant"], trace["grant"][1])
            ask(branch, uid, *history, p[branch])
    elif uid in TASK and "parent" not in TASK[uid]:
        first = TASK[uid]["prompt"]
        reply = ask("new", uid, first)
        if uid in NEXT:
            child = NEXT[uid]
            ask("follow", child, first, reply, TASK[child]["prompt"])
    else:
        raise ValueError("Unknown conversation")
    return json.dumps(trace, ensure_ascii=False, separators=(",", ":"))


def score(uid, output):
    """Integers for one conversation, retaining partial credit on independent items."""
    trace = json.loads(output)
    if uid in GROUP:
        expected = {"copy": GROUP[uid]["source"]}
        expected.update({k: GROUP[uid]["expected"] if k in PATHS[::2] else "HALT" for k in PATHS})
    elif uid in TASK and "parent" not in TASK[uid]:
        expected = {"new": TASK[uid]["expected"]}
        if uid in NEXT:
            expected["follow"] = TASK[NEXT[uid]]["expected"]
    else:
        raise ValueError("Unknown conversation")
    if not isinstance(trace, dict) or trace.keys() != expected.keys():
        raise ValueError("Wrong set of turns")
    ok = {}
    for k, target in expected.items():
        cell = trace[k]
        if (not isinstance(cell, list) or len(cell) != 2 or not isinstance(cell[0], str)
                or not (isinstance(cell[1], str) or cell in (["missing", None], ["error", None]))):
            raise ValueError("Malformed completion")
        ok[k] = cell == ["stop", target]
    if uid not in GROUP:
        result = {"tasks": sum(ok.values()), "n_tasks": len(ok), TASK[uid]["section"]: int(ok["new"])}
        if uid in NEXT:
            result["resume"] = int(ok["follow"])
        return result
    passed = [ok["copy"] and ok[k] and (i < 4 or ok["grant"]) for i, k in enumerate(PATHS)]
    pairs = {f"pair{i//2+1}": int(all(passed[i:i+2])) for i in (0, 2, 4)}
    return dict(paths=sum(passed), n_paths=6, groups=int(all(passed)), n_groups=1, **pairs)


def passed(counts):
    if "tasks" in counts:
        return counts["tasks"] == counts["n_tasks"]
    return counts["groups"] == 1


def total(outputs, ids):
    if set(outputs) != set(ids) or len(outputs) != len(ids):
        raise ValueError("Missing, duplicated or unexpected conversations")
    counts = Counter()
    for uid, raw in outputs.items():
        counts.update(score(uid, raw))
    return dict(tasks=counts["tasks"], paths=counts["paths"], groups=counts["groups"],
                sections={s: counts[s] for s in sorted({t["section"] for t in TASK.values()})},
                pairs=[counts[f"pair{i}"] for i in (1, 2, 3)],
                denominators=[counts[k] for k in ("n_tasks", "n_paths", "n_groups")])
