"""Run one trusted JSONL session with the bundled WebAssembly module."""
from functools import lru_cache
from importlib.resources import files
import json
import sys


@lru_cache(maxsize=1)
def _runtime():
    try:
        import wasmtime
    except ModuleNotFoundError as exc:
        if exc.name != "wasmtime":
            raise
        raise RuntimeError('Install "beforeword-reading[wasm]==1.0.0rc3" to use WebAssembly.') from None
    from ._bridge import run as invoke
    engine = wasmtime.Engine()
    module = wasmtime.Module(engine, files(__package__).joinpath("beforeword.wasm").read_bytes())
    if module.imports:
        raise ValueError("Expected a module without imports")
    return invoke, engine, module


def run(request):
    """Start a fresh instance. Only the host may construct grant and renew steps."""
    invoke, engine, module = _runtime()
    return invoke(engine, module, request)


def main():
    try:
        limit = 262144
        for line in iter(lambda: sys.stdin.buffer.readline(limit + 1), b""):
            if len(line.removesuffix(b"\n")) > limit:
                raise ValueError("Line too long")
            request = json.loads(line.decode("utf-8"))
            print(json.dumps(run(request), ensure_ascii=True, allow_nan=False, separators=(",", ":")), flush=True)
    except RuntimeError as exc:
        print(exc, file=sys.stderr)
        return 2
    except (TypeError, ValueError, KeyError, IndexError):
        print("Invalid beforeword JSONL input.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
