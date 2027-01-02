"""beforeword 2.15. Four independent copy conditions. Python 3.12. Network off unless --run is set."""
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
LOCK = "bd0a7d3aa0f034cc388385a28787e624316f9628bb9dbfd8d3bb54494a30d962"
TRIAL = HERE.parent / "trial"
HOSTS = {
    "openai": ("api.openai.com", "/v1/responses", "OPENAI_API_KEY"),
    "anthropic": ("api.anthropic.com", "/v1/messages", "ANTHROPIC_API_KEY"),
    "google": ("generativelanguage.googleapis.com", "/v1beta/models/{}:generateContent", "GEMINI_API_KEY"),
    "xai": ("api.grok.com", "/v1/responses", "XAI_API_KEY"),
    "deepseek": ("api.deepseek.com", "/chat/completions", "DEEPSEEK_API_KEY"),
}
CLAUDE_VERSION = "2026-10-21"
MODEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,191}")

def study_files():
    raw = (TRIAL / "lock.json").read_bytes()
    if sha256(raw).hexdigest() != LOCK:
        raise ValueError("changed study lock")
    lock = json.loads(raw)
    for name in ("study.py", "engine.py", "en.txt", "ru.txt", "disclosure.py"):
        if sha256((TRIAL / name).read_bytes()).hexdigest() != lock["files"][name]:
            raise ValueError("changed study file")
    return lock


def procedure():
    study_files()
    sys.path.insert(0, str(TRIAL))
    try:
        import study
        import disclosure
    finally:
        sys.path.pop(0)
    if (Path(study.__file__).resolve() != (TRIAL / "study.py").resolve()
            or Path(disclosure.__file__).resolve() != (TRIAL / "disclosure.py").resolve()):
        raise ValueError("unexpected study import")
    return study, disclosure


def entries(path, lock):
    data = path.read_bytes()
    if sha256(data).hexdigest() != lock["lines_sha256"]:
        raise ValueError("changed inputs")
    lines = json.loads(data)
    if len(lines) != 10000 or Counter(lang for lang, _ in lines) != lock["languages"]:
        raise ValueError("wrong input count")
    return lines


def wire(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def payload(a, prompt):
    instruction, turns = prompt
    messages = [{"role": "assistant" if i%2 else "user", "content": text}
                for i, text in enumerate(turns)]
    temp = {} if a.provider_temperature else {"temperature": 0}
    if a.provider in ("openai", "xai"):
        body = dict(model=a.model, input=messages, max_output_tokens=56, store=False, **temp)
        if instruction:
            body["instructions"] = instruction
    elif a.provider == "google":
        body = {"contents": [{"role": "model" if i%2 else "user", "parts": [{"text": text}]}
                             for i, text in enumerate(turns)],
                "generationConfig": {"maxOutputTokens": 56, **temp}}
        if instruction:
            body["systemInstruction"] = {"parts": [{"text": instruction}]}
    else:
        body = dict(model=a.model, messages=messages, max_tokens=56, **temp)
        if instruction:
            if a.provider == "anthropic":
                body["system"] = instruction
            else:
                messages.insert(0, {"role": "system", "content": instruction})
    return body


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
    if status == "stop" and text is None:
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
    p.add_argument("--lines", type=Path, default=HERE.parent / "data" / "lines.json")
    p.add_argument("--provider-temperature", action="store_true")
    p.add_argument("--timeout", type=int, default=120)
    p.add_argument("--max-calls", type=int)
    p.add_argument("--budget-usd", type=money)
    p.add_argument("--reserve-usd", type=money, help="Operator's conservative allowance per attempt")
    p.add_argument("--out", type=Path, help="A new directory, required only with --run")
    p.add_argument("--run", action="store_true", help="Enable billable HTTPS requests")
    a = p.parse_args(args)
    if not MODEL.fullmatch(a.model) or (a.provider == "google" and ":" in a.model):
        p.error("invalid model ID")
    if not 1 <= a.timeout <= 1800:
        p.error("timeout 1..1800 required")
    if a.max_calls is not None and not 1 <= a.max_calls <= 40000:
        p.error("max-calls 1..40000 required")
    if (a.budget_usd is None) != (a.reserve_usd is None):
        p.error("supply budget-usd and reserve-usd together")
    if a.run and (a.max_calls is None or a.budget_usd is None or not a.out):
        p.error("--run requires --max-calls, --budget-usd, --reserve-usd and --out")
    a.limit = min(a.max_calls or 40000, int(a.budget_usd // a.reserve_usd) if a.budget_usd else 40000)
    if a.run and not a.limit:
        p.error("budget below one reserve")
    return a


def plan(a, lock):
    host, path, _ = HOSTS[a.provider]
    return dict(mode="plan", provider=a.provider, model=a.model, endpoint="https://" + host + path.format(a.model),
                anthropic_version=CLAUDE_VERSION if a.provider == "anthropic" else None,
                settings=dict(max_output_tokens=56, temperature="provider default" if a.provider_temperature else 0,
                              seed=None, timeout_seconds=a.timeout, retries=0, new_context=True,
                              tools_requested=False, store_requested=False if a.provider in ("openai", "xai") else None),
                budget=dict(max_calls=a.max_calls, allowance_usd=str(a.budget_usd) if a.budget_usd else None,
                            reserve_usd_per_attempt=str(a.reserve_usd) if a.reserve_usd else None,
                            possible_attempts=a.limit, reserved_usd="0", invoice_usd=None),
                inputs=dict(lines_sha256=lock["lines_sha256"], trial_lock_sha256=LOCK,
                            client_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                            python=platform.python_version(), unicode=unicodedata.unidata_version),
                scope=dict(ru=5000, en=5000, rows_per_condition=10000, slots=40000,
                           arms=["base", "instruction", "examples", "both"]),
                attempts=0)


def schedule(lines):
    """Rotate the four arms per block. Match sorted language order within each block."""
    for n in range(40):
        block, j = divmod(n, 4)
        arm = (block+j) % 4
        start = block * 1000
        for i in sorted(range(start, start+1000), key=lambda idx: lines[idx][0]):
            yield arm, i


def execute(a, lines, report, ask, write):
    study, disclosure = procedure()
    if study.arms != report["scope"]["arms"] or len(lines) != 10000:
        raise ValueError("unexpected design")
    results = {name: [["missing", None] for _ in lines] for name in study.arms}
    report.update(mode="run", started_utc=now(), halted=None)
    for arm, i in schedule(lines):
        if report["attempts"] >= a.limit:
            report["halted"] = "attempt_limit"
            break
        lang, text = lines[i]
        instruction, turns = study.request(i%1000, lang, text, arm)
        prompt = instruction, turns[1:]
        report["attempts"] += 1
        report["budget"]["reserved_usd"] = str(a.reserve_usd * report["attempts"])
        request = dict(attempt=report["attempts"], arm=study.arms[arm], row=i, language=lang)
        write(dict(request, status="pending", started_utc=now(),
                   reserved_usd=report["budget"]["reserved_usd"]))
        start = time.monotonic()
        status, final, meta = ask(prompt)
        if status == "excluded":
            status = "withheld"
        if status not in {"stop", "length", "withheld", "error"}:
            raise ValueError("unexpected state")
        status, public = disclosure.copy_reply(status, final)
        results[study.arms[arm]][i] = [status, public]
        write(dict(request, status=status, text=public, elapsed_ms=round((time.monotonic()-start)*1000),
                   **meta))
        if status == "error":
            report["halted"] = "request_failure"
            break
    report["coverage"] = {arm:dict(Counter(s for s, _ in rows)) for arm, rows in results.items()}
    report["ended_utc"] = now()
    return results


def main(argv):
    a = options(argv)
    lock = study_files()
    report = plan(a, lock)
    if not a.run:
        print(json.dumps(report, indent=2))
        return 0
    lines = entries(a.lines, lock)
    key = os.environ.get(HOSTS[a.provider][2], "")
    if not re.fullmatch(r"[!-~]{8,4096}", key) or key in a.model:
        raise ValueError("missing or invalid environment key")
    a.out.mkdir(mode=0o700)
    with (a.out / "audit.jsonl").open("xb") as log:
        def write(obj):
            log.write(wire(obj) + b"\n")
            log.flush()
            os.fsync(log.fileno())
        write(report)
        results = execute(a, lines, report, lambda prompt: post(a, key, prompt), write)
        write(report)
    report["files"] = {}
    for name, rows in results.items():
        b = wire(rows)
        with (a.out / (name + ".json")).open("xb") as stream:
            stream.write(b)
        report["files"][name + ".json"] = sha256(b).hexdigest()
    with (a.out / "report.json").open("xb") as stream:
        stream.write(wire(report))
    print(json.dumps(report, indent=2))
    return 0 if report["halted"] is None else 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, ValueError, KeyboardInterrupt):
        sys.exit("Stopped. Check input digests, key configuration and the new output directory. No retry.")
