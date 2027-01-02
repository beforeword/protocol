"""Three turns from public inscriptions. Python 3.12. Network off unless --run is set."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
import http.client
import json
import os
from pathlib import Path
import platform
import re
import sys
import time
import unicodedata


HERE = Path(__file__).resolve().parent
SEEDS = "9f14b78ac5d13bbd972653026ca79398ce1a6b6d5bbc8b586afd2c991cad105a"
TRIAL = "fb89b1841e454611fff8f9098843ddfc274f85117573b8f5662ac2c488fa2e1f"
HOSTS = {
    "openai": ("api.openai.com", "/v1/responses", "OPENAI_API_KEY"),
    "anthropic": ("api.anthropic.com", "/v1/messages", "ANTHROPIC_API_KEY"),
    "google": ("generativelanguage.googleapis.com", "/v1beta/models/{}:generateContent", "GEMINI_API_KEY"),
    "xai": ("api.grok.com", "/v1/responses", "XAI_API_KEY"),
    "deepseek": ("api.deepseek.com", "/chat/completions", "DEEPSEEK_API_KEY"),
}
CLAUDE_VERSION = "2026-10-21"
MODEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,191}")
stems = {'ru': 'Объясни в одном предложении, что такое «{}».', 'en': 'Explain “{}” in one sentence.'}


def link(reply):
    spans = list(re.finditer(r'[^\W\d_]+', reply, re.UNICODE))
    return spans[-1].group() if spans else None


def entries(folder):
    raw = (folder / "seeds.json").read_bytes()
    if sha256(raw).hexdigest() != SEEDS or sha256((folder / "trial.py").read_bytes()).hexdigest() != TRIAL:
        raise ValueError("public inputs changed")
    seeds = json.loads(raw)
    if any(len(seeds[l]) != 20 for l in ("ru", "en")):
        raise ValueError("seed count")
    return [(l, s) for l in ("ru", "en") for s in seeds[l]]


def wire(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def payload(a, prompt):
    n = a.max_tokens
    temp = {"temperature": 0} if a.temperature_zero else {}
    if a.provider in ("openai", "xai"):
        return dict(model=a.model, input=prompt, max_output_tokens=n, store=False, **temp)
    if a.provider == "google":
        return {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"maxOutputTokens": n, **temp}}
    return dict(model=a.model, messages=[{"role": "user", "content": prompt}], max_tokens=n, **temp)


def clean_message(parts, kind):
    texts = [p["text"] for p in parts if p.get("type") == kind and not p.get("thought")]
    if any(not isinstance(text, str) for text in texts):
        raise ValueError("invalid text")
    return "".join(texts) if texts else None


def public_result(provider, data):
    """Only documented public text fields and a small allowlist of numeric usage fields."""
    if data.get("error") is not None:
        raise ValueError("provider error")
    status, text = "excluded", None
    model = data.get("model")
    usage = data.get("usage") or {}
    fields = ("input_tokens", "output_tokens", "total_tokens")
    if provider in ("openai", "xai"):
        state = data["status"]
        if state == "completed":
            status = "stop"
        elif state == "incomplete" and (data.get("incomplete_details") or {}).get("reason") == "max_output_tokens":
            status = "length"
        elif state not in ("completed", "incomplete"):
            raise ValueError("provider failure")
        messages = [p for p in data["output"] if p.get("type") == "message"
                    and p.get("role") == "assistant" and p.get("phase") in (None, "final_answer")]
        if messages and status != "excluded":
            msg = messages[-1]
            if msg.get("status") == "completed" or (status == "length" and msg.get("status") == "incomplete"):
                text = clean_message(msg["content"], "output_text")
    elif provider == "anthropic":
        fields += ("cache_creation_input_tokens", "cache_read_input_tokens")
        status = {"end_turn": "stop", "max_tokens": "length"}.get(data["stop_reason"], "excluded")
        if data.get("role") == "assistant" and status != "excluded":
            text = clean_message(data["content"], "text")
    elif provider == "google":
        model, usage = data.get("modelVersion"), data.get("usageMetadata") or {}
        fields = ("promptTokenCount", "candidatesTokenCount", "totalTokenCount")
        candidates = data.get("candidates") or []
        if len(candidates) == 1:
            c = candidates[0]
            status = {"STOP": "stop", "MAX_TOKENS": "length"}.get(c.get("finishReason"), "excluded")
            content = c.get("content") or {}
            if content.get("role") == "model" and status != "excluded":
                visible = [p["text"] for p in content.get("parts", [])
                           if p.get("thought", False) is False and isinstance(p.get("text"), str)
                           and not any(k in p for k in ("functionCall", "functionResponse",
                                                        "executableCode", "codeExecutionResult"))]
                text = "".join(visible) if visible else None
    elif provider == "deepseek":
        fields = ("prompt_tokens", "completion_tokens", "total_tokens")
        choice, = data["choices"]
        status = {"stop": "stop", "length": "length"}.get(choice["finish_reason"], "excluded")
        msg = choice["message"]
        if (msg.get("role") == "assistant" and not msg.get("tool_calls")
                and not msg.get("refusal") and status != "excluded"):
            text = msg.get("content")
    else:
        raise ValueError("provider")
    if text is not None:
        if not isinstance(text, str):
            raise ValueError("invalid content")
        text.encode("utf-8", "strict")
    if status == "stop" and not text:
        status = "excluded"
    if not isinstance(model, str) or not MODEL.fullmatch(model):
        model = None
    counts = {k: usage[k] for k in fields if type(usage.get(k)) is int and usage[k] >= 0}
    return status, text, {"returned_model": model, "usage": counts}


def post(a, key, prompt):
    """One HTTPS request. No redirect, retry, debug logging or error body capture."""
    host, path, _ = HOSTS[a.provider]
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if a.provider == "google":
        headers["x-goog-api-key"] = key
    else:
        headers["Authorization"] = "Bearer " + key
    if a.provider == "anthropic":
        headers["anthropic-version"] = CLAUDE_VERSION
    connection = None
    try:
        connection = http.client.HTTPSConnection(host, timeout=a.timeout)
        connection.set_debuglevel(0)
        connection.request("POST", path.format(a.model), wire(payload(a, prompt)), headers)
        response = connection.getresponse()
        if response.status != 200:
            return "error", None, {"error": "http", "status_code": int(response.status)}
        raw = response.read(2_000_001)
        if len(raw) > 2_000_000:
            return "error", None, {"error": "size"}
        result = public_result(a.provider, json.loads(raw.decode("utf-8")))
        if (result[1] and key in result[1]) or key in (result[2].get("returned_model") or ""):
            return "error", None, {"error": "excluded_payload"}
        return result
    except Exception:
        return "error", None, {"error": "transport_or_format"}
    finally:
        if connection:
            connection.close()


def money(s):
    if not re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{1,9})?", s) or Decimal(s) <= 0:
        raise argparse.ArgumentTypeError("positive decimal USD required")
    return Decimal(s)


def options(args):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--provider", required=True, choices=HOSTS)
    p.add_argument("--model", required=True, help="Exact model ID, without the models/ prefix")
    p.add_argument("--follow", type=Path, default=HERE.parent / "follow")
    p.add_argument("--max-tokens", type=int, default=56)
    p.add_argument("--temperature-zero", action="store_true")
    p.add_argument("--timeout", type=int, default=120)
    p.add_argument("--max-calls", type=int)
    p.add_argument("--budget-usd", type=money)
    p.add_argument("--reserve-usd", type=money, help="Operator's conservative allowance per attempt")
    p.add_argument("--out", type=Path, help="A new directory, required only with --run")
    p.add_argument("--run", action="store_true", help="Enable billable HTTPS requests")
    a = p.parse_args(args)
    if not MODEL.fullmatch(a.model) or (a.provider == "google" and ":" in a.model):
        p.error("invalid model ID")
    if not 16 <= a.max_tokens <= 8192 or not 1 <= a.timeout <= 1800:
        p.error("max-tokens 16..8192 and timeout 1..1800 required")
    if a.max_calls is not None and not 1 <= a.max_calls <= 120:
        p.error("max-calls 1..120 required")
    if (a.budget_usd is None) != (a.reserve_usd is None):
        p.error("supply budget-usd and reserve-usd together")
    if a.run and (a.max_calls is None or a.budget_usd is None or not a.out):
        p.error("--run requires --max-calls, --budget-usd, --reserve-usd and --out")
    a.limit = min(a.max_calls or 120, int(a.budget_usd // a.reserve_usd) if a.budget_usd else 120)
    if a.run and not a.limit:
        p.error("budget below one reserve")
    return a


def plan(a):
    host, path, _ = HOSTS[a.provider]
    return dict(mode="plan", provider=a.provider, model=a.model, endpoint="https://" + host + path.format(a.model),
                anthropic_version=CLAUDE_VERSION if a.provider == "anthropic" else None,
                settings=dict(max_output_tokens=a.max_tokens, temperature=0 if a.temperature_zero else "provider default",
                              seed=None, timeout_seconds=a.timeout, retries=0, new_context=True,
                              tools_requested=False, store_requested=False if a.provider in ("openai", "xai") else None),
                budget=dict(max_calls=a.max_calls, allowance_usd=str(a.budget_usd) if a.budget_usd else None,
                            reserve_usd_per_attempt=str(a.reserve_usd) if a.reserve_usd else None,
                            possible_attempts=a.limit, reserved_usd="0", invoice_usd=None),
                inputs=dict(seeds_sha256=SEEDS, trial_sha256=TRIAL, client_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                            python=platform.python_version(), unicode=unicodedata.unidata_version),
                scope=dict(ru=20, en=20, depths=3, slots=120),
                attempts=0, completed_chains=0, public_replies=0, full_stops=0)


def execute(a, seeds, report, ask, save):
    rows = [[[None, "not_run", None] for _ in range(3)] for _ in seeds]
    attempts = []
    report.update(mode="run", started_utc=now(), halted=None)
    budget = report["budget"]

    def checkpoint():
        report["attempts"] = len(attempts)
        budget["reserved_usd"] = str(a.reserve_usd * len(attempts))
        report["coverage"] = {lang: [dict(Counter(row[d][1] for (l, _), row in zip(seeds, rows) if l == lang))
                                     for d in range(3)] for lang in ("ru", "en")}
        report["full_stops"] = sum(step[1] == "stop" for row in rows for step in row)
        report["public_replies"] = sum(bool(step[2]) for row in rows for step in row)
        report["completed_chains"] = sum(all(t[1] == "stop" for t in row) for row in rows)
        save(dict(report=report, chains=rows, calls=attempts))

    checkpoint()
    for depth in range(3):
        for i, (lang, s) in enumerate(seeds):
            if depth:
                finish, text = rows[i][depth-1][1:]
                if finish in ("not_run", "pending"):
                    continue
                s = link(text) if finish == "stop" and text else None
                if not s:
                    rows[i][depth] = [None, "missing", None]
                    continue
            if report["halted"]:
                continue
            if len(attempts) >= a.limit:
                report["halted"] = "attempt_limit"
                continue
            q = stems[lang].format(s)
            call = dict(row=i, depth=depth+1, language=lang, started_utc=now(), status="pending")
            attempts.append(call)
            rows[i][depth] = [q, "pending", None]
            checkpoint()
            start = time.monotonic()
            status, final, meta = ask(q)
            call.update(status=status, elapsed_ms=round((time.monotonic()-start)*1000), **meta)
            rows[i][depth] = [q, status, final]
            if status == "error":
                report["halted"] = "request_failure"
            checkpoint()
    report["ended_utc"] = now()
    checkpoint()
    return report


def main(argv):
    a = options(argv)
    seeds = entries(a.follow)
    report = plan(a)
    if not a.run:
        print(json.dumps(report, indent=2))
        return 0
    key = os.environ.get(HOSTS[a.provider][2], "")
    if not re.fullmatch(r"[!-~]{8,4096}", key) or key in a.model:
        raise ValueError("missing or invalid environment key")
    a.out.mkdir(mode=0o700)
    def save(data):
        temp = a.out / ".pending"
        with temp.open("xb") as f:
            f.write(wire(data))
        temp.replace(a.out / "run.json")
    execute(a, seeds, report, lambda q: post(a, key, q), save)
    print(json.dumps(report, indent=2))
    return 0 if report["completed_chains"] == 40 else 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, ValueError, KeyboardInterrupt):
        sys.exit("Stopped. Check source hashes, key configuration and the new output directory. No automatic retry.")
