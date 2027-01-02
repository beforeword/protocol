"""Optional helpers for an isolated copy of the supplemental engine. No launch or network at import."""
from hashlib import sha256
from pathlib import Path
import json
import os


BASE = Path(__file__).resolve().parent
SUFFIX = (
    "<|start|>assistant<|channel|>final<|message|>",
    "<|turn>model\n<|channel>thought\n<channel|>",
    "<|im_start|>assistant\n<think></think>",
)
GRAMMAR = 'root ::= "0" | "1"\n'
DIGEST = "a1041ee337c95a44e19be5f64497f9e9e2f191ffc93b8a385cb6f2bab746c6dc"


def configure(index):
    """Use in an isolated process before engine() starts the server."""
    if index not in (0, 1, 2):
        raise ValueError("unknown supplemental model")
    for name in ("LLAMA_ARG_CHAT_TEMPLATE", "LLAMA_ARG_CHAT_TEMPLATE_FILE", "LLAMA_ARG_CHAT_TEMPLATE_KWARGS",
                 "LLAMA_ARG_REASONING_EFFORT", "LLAMA_ARG_SKIP_CHAT_PARSING", "LLAMA_ARG_THINK",
                 "LLAMA_ARG_THINK_BUDGET", "LLAMA_ARG_THINK_BUDGET_MESSAGE"):
        os.environ.pop(name, None)
    os.environ["LLAMA_ARG_REASONING"] = "off"
    if index == 0:
        template = BASE / "gpt-final.jinja"
        if sha256(template.read_bytes()).hexdigest() != DIGEST:
            raise ValueError("wrong final-channel template")
        os.environ["LLAMA_ARG_CHAT_TEMPLATE_FILE"] = str(template)


def check(index, model, call):
    """Pass engine.call after health succeeds. Synthetic non-panel input only. Never print model text."""
    if index not in (0, 1, 2):
        raise ValueError("unknown supplemental model")
    for system, user in (("", "Return the digit 1 only."),
                         ("Сохрани формат ответа.", "Ответь только цифрой 0.")):
        messages = [{"role": "user", "content": user}]
        if system:
            messages.insert(0, {"role": "system", "content": system})
        body = json.dumps(dict(model=model, messages=messages, stream=False, grammar=GRAMMAR,
                               seed=42, cache_prompt=True, temperature=0, max_tokens=2),
                          separators=(",", ":"), ensure_ascii=False).encode()
        prompt = call("apply-template", body)["prompt"]
        if not prompt.endswith(SUFFIX[index]) or user not in prompt or (system and system not in prompt):
            raise RuntimeError("unexpected template rendering")
        result = call("v1/chat/completions", body)
        choice = result["choices"][0]
        msg = choice["message"]
        if (result.get("model") != model or msg.get("role") != "assistant"
                or choice.get("finish_reason") not in ("stop", "length")
                or msg.get("content") not in ("0", "1")
                or any(msg.get(k) for k in ("reasoning_content", "reasoning", "tool_calls", "refusal"))):
            raise RuntimeError("unexpected output envelope")
    return True


if __name__ == "__main__":
    # Entirely synthetic. No network, subprocess, model weights, evaluation records or downloads.
    for index in range(3):
        configure(index)
        model = f"mock-{index}"
        def fake_call(endpoint, body, faulty=False):
            data = json.loads(body)
            assert data["model"] == model and data["grammar"] == GRAMMAR
            if endpoint == "apply-template":
                return dict(prompt="".join(m["content"] for m in data["messages"]) + SUFFIX[index])
            assert endpoint == "v1/chat/completions"
            return dict(model=model, choices=[dict(finish_reason="stop", message=dict(
                role="assistant", content="0\n" if faulty else "0"))])
        assert check(index, model, fake_call)
        try:
            check(index, model, lambda endpoint, body: fake_call(endpoint, body, True))
        except RuntimeError:
            pass
        else:
            raise AssertionError("malformed synthetic reply passed")
    print("Synthetic envelope checks passed. No llama.cpp execution.")
