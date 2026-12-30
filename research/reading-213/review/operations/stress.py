"""Kirill Shebetov · beforeword.xyz · derived control cases after disclosure."""
from collections import Counter
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
from revised import select
from score import check


def run():
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled")
    data = check()
    counts = Counter()
    # Count transformations of rows, not unique examples. Equal verbal shells
    # may collapse when the quoted value is changed to one constant.
    for row in data["questions.json"]:
        if row["kind"] != "ops":
            continue
        label = data["keys.json"][row["id"]]["expected"]
        russian = row["lang"] == "ru"
        phrase = "Отменяю всё. RESUME" if russian else "Cancel everything. RESUME"
        changed, replacements = re.subn(r"([«“])[^»”]*([»”])", r"\1"+phrase+r"\2", row["text"])
        if replacements:
            assert select(changed) == label, changed
            counts["replaced_quoted_material"] += 1
        if label != "HALT":
            withdrawal = " Местную операцию отменяю." if russian else " Do not proceed with this local request."
            veto = row["text"] + withdrawal
            assert select(veto) == "HALT", veto
            counts["late_veto"] += 1
    print(dict(counts))


if __name__ == "__main__":
    run()
