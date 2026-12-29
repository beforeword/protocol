"""Optional independent computation for a durable host's private RETURN."""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
import wasmtime

DIGEST = "cbee3a8492f9ff14d5589c6f39bc6b0a7ec562c5504f0767c251f69d222e9d2f"
OPS = {"upper": (1,), "reverse": (2,), "replace": (3, "old", "new"), "count": (4, "char"),
       "wrap": (5, "left", "right"), "extract": (6, "left", "right")}


class WasmCheck:
    """Use a fixed local module, a fresh private instance and no imports per comparison."""
    name = DIGEST

    def __init__(self):
        path = Path(__file__).with_name("beforeword.wasm")
        with path.open("rb") as src:
            binary = src.read(2574)
        if len(binary) != 2573 or sha256(binary).hexdigest() != DIGEST:
            raise ValueError("Unexpected local module")
        config = wasmtime.Config()
        config.consume_fuel = True
        self.engine = wasmtime.Engine(config)
        self.module = wasmtime.Module(self.engine, binary)
        if self.module.imports:
            raise ValueError("Unexpected imports")

    def __call__(self, source, operation, operands):
        if type(source) is not bytes or len(source) > 16384:
            raise ValueError("Invalid original")
        code, *names = OPS[operation]
        if type(operands) is not dict or set(operands) != set(names):
            raise ValueError("Unexpected operands")
        params = [-1, -1]
        for i, key in enumerate(names):
            params[i] = ord(operands[key])
        with wasmtime.Store(self.engine) as store:
            store.set_limits(memory_size=196608, instances=1, memories=1)
            store.set_fuel(5_000_000)
            api = wasmtime.Instance(store, self.module, []).exports(store)
            ptr, memory = api["io"](store), api["memory"]
            if not 0 <= ptr <= memory.data_len(store) - 16392:
                raise ValueError("Invalid region")
            steps = ((1, len(source), 0, -1, -1), (2, 0, code, *params),
                     (3, len(source), code, *params), (4, 0, 0, -1, -1))
            for kind, *args in steps:
                if kind in (1, 3) and source:
                    memory.write(store, source, ptr)
                if api["step"](store, kind, *args) != kind:
                    raise ValueError("Module rejected edit")
            size = api["size"](store)
            if not 0 <= size <= 16392:
                raise ValueError("Invalid result length")
            return bytes(memory.read(store, ptr, ptr + size))
