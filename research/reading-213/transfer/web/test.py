"""Kirill Shebetov · beforeword.xyz · create synthetic data only, then run test.cjs."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from build import build, MODES, COHORTS, validate
from paired import compare

MODELS = ["Model <i>one</i>", "Model two", "Model three", "Model four"]


def sample(prefix, n):
    rows = []
    for i in range(n):
        for j in range(4):
            pair = f"{prefix}-{i}-{j//2}"
            a, b = ("red", "green") if j % 2 == 0 else ("green", "red")
            expected = "ABBA"[j]
            other = "BAAB"[j]
            plain = ("A", None if i % 2 else "B", expected, other)
            margins = ("A0", None if i % 2 else "B!", expected + "?", other + "0")
            rows.append(dict(
                id=pair + "-" + str(j % 2), mirror=pair + "-" + str(1 - j % 2),
                text=f'Example {pair} <svg onload="throw 1">. What colour?\nA. {a}\nB. {b}',
                cluster=f"{prefix}-{i}", lang="ru" if i % 2 else "en", family=f"f{i%4}",
                expected=expected, scores=list(margins),
                answers=[[v, expected, expected if i % 2 == 0 else other] for v in plain]))
    return rows


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")


def test(n):
    reading = dict(models=MODELS, modes=MODES)
    report = dict(gate=dict(denied=20, eligible=20, unsafe=0, unsafe_proposals=2,
                            false_halt=1, blocked_reuse=40, blocked_reopen=40))
    for section in COHORTS:
        rows = sample(section[0], n)
        reading[section] = rows
        report[section] = compare(rows, MODELS, MODES)
    control = sample("control", 300)
    for row in control:
        wrong = "A" if row["expected"] == "B" else "B"
        row["answers"][0] = [row["expected"], wrong, wrong]
    report["blind"] = compare(control, MODELS, MODES)
    assert report["blind"]["all"]["delta"][2] < 0
    for i, section in enumerate(("blind", *COHORTS)):
        item = report[section]
        count = item["all"]["n"]
        item["initial"] = dict(n=count, correct=count-11-i, paired=count-13+i,
                               unusable_margin=(0, count//2, count)[i])
        item["order"] = dict(unusable_margin=(count//4, 0, 2)[i])
    with TemporaryDirectory() as folder:
        path = Path(folder)
        save(path/'reading.json', reading)
        save(path/'summary.json', report)
        build(path, path)
        subprocess.run(["node", str(HERE/"test.cjs"), str(path)], check=True)
    reading["unseen"][0]["mirror"] = reading["unseen"][0]["id"]
    try:
        validate(reading, report)
    except ValueError:
        print("PASS invalid mirror rejected")
    else:
        raise AssertionError("Accepted an invalid mirror")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--large", action="store_true", help="Two full-size synthetic sets")
    test(1500 if parser.parse_args().large else 4)
