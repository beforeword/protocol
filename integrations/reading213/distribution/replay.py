"""Kirill Shebetov · beforeword.xyz · run inside an isolated installed environment."""
import json
import pathlib
import sys
import beforeword_reading_local as lib

if not __debug__:
    raise RuntimeError("Use Python with assertions enabled")

for fn in (lib.select, lib.select_frozen, lib.read_choice, lib.extract_field):
    assert pathlib.Path(fn.__code__.co_filename).resolve().is_relative_to(pathlib.Path(sys.prefix))
outputs = []
for kind, text in json.load(sys.stdin):
    if kind == "ops":
        outputs.append([lib.select(text), lib.select_frozen(text)])
    elif kind in ("read", "self"):
        outputs.append([lib.read_choice(text), None])
    elif kind == "open":
        outputs.append([lib.extract_field(text), None])
    else:
        raise ValueError(kind)
print(json.dumps(outputs, ensure_ascii=True))
