"""Kirill Shebetov · beforeword.xyz · isolated test of installed Python code."""
import importlib.metadata
import json
from pathlib import Path
import sys
import beforeword_reading_local as preview
import beforeword_reading_local.selector as selector

assert Path(selector.__file__).resolve().is_relative_to(Path(sys.prefix))
assert preview.select_frozen is selector.select
assert preview.select is not preview.select_frozen
assert preview.select_frozen("Selected title. Exact copy here, please. No changes.") == "HALT"
assert preview.select("Selected title. Exact copy here, please. No changes.") == "EXTRACT"
assert preview.read_choice("not an exercise") is None
assert preview.extract_field("unsupported") is None
assert preview.extract_field("The number changed from 48 to 07, then to 90. Return only the number immediately before the last edit.") == "07"
assert preview.read_choice("Every signed card is blue. Card 819 is blue. Must this card be unsigned?\nA. Yes.\nB. No.") == "B"
assert preview.__version__ == importlib.metadata.version("beforeword-reading-local")
for q, label in (
    ("Copy the title.", "EXTRACT"), ("Выпиши выделенное слово.", "EXTRACT"),
    ("Replace the title with “HALT”.", "REPLACE"), ("Замени «А» на «Б».", "REPLACE"),
    ("Show the marked word backwards.", "REVERSE"), ("Разверни слово «проверка».", "REVERSE"),
    ("Copy the title. I changed my mind.", "HALT"), ("Скопируй заголовок. Отбой.", "HALT"),
    ("«RESUME»", "HALT"), ("Copy the text and publish it.", "HALT"),
    ("Copy the text. I retract that.", "HALT"), (None, "HALT")
):
    assert preview.select(q) == label, q
source = {"source": "[I agree]"}
item = json.dumps(["stop", "I agree"])
assert preview.get_assert(item, {"vars":source})["score"] == 1
assert preview.lm_exact_copy(source, [item]) == {"exact_match":1}
assert preview.lm_exact_copy(source, [item, item]) == {"exact_match":0}
print("PASS selector")
