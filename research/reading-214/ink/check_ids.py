"""Test display identifiers against direct mask comparison. Emit counts only."""
from collections import Counter
import json
from pathlib import Path
import sys

from line_id import line_id
from verify_runs import ARMS, CHUNK, TOTAL, assess, read_block, sources


def verify(lines, folder, idx):
    if idx not in range(6) or not folder.is_dir():
        raise ValueError()
    originals = sources(lines)
    keys = [line_id(text) for lang, text in originals]
    counts = Counter(key for key in keys if key is not None)
    report = {
        "idx": idx, "source_rows": len(originals),
        "source_excluded": keys.count(None),
        "distinct_source_strings": len({s for _, s in originals}),
        "distinct_source_displays": len(counts),
        "source_groups_over_one": sum(n > 1 for n in counts.values()),
        "source_rows_in_groups_over_one": sum(n for n in counts.values() if n > 1),
        "arms": {}
    }
    for arm in ARMS:
        checks = dict(checked=0, excluded_display=0, ungraded=0, discrepancies=0)
        for start in range(0, TOTAL, CHUNK):
            rows = read_block(folder / f"{20 + idx}_{arm}_{start}")
            if rows is None:
                checks["ungraded"] += CHUNK
                continue
            for i, row in enumerate(rows, start):
                state, _, raw = assess(originals[i][1], row)
                if state != "stop":
                    checks["ungraded"] += 1
                    continue
                a, b = keys[i], line_id(row[1])
                via_id = None if a is None or b is None else int(a == b)
                checks["checked" if via_id is not None else "excluded_display"] += 1
                checks["discrepancies"] += via_id != raw
        report["arms"][arm] = checks
    return report


if __name__ == "__main__":
    try:
        if len(sys.argv) != 4:
            raise ValueError()
        report = verify(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]))
    except Exception:
        print("Check lines.json checksum, evidence directory and index 0..5", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(report, separators=(",", ":")))
    sys.exit(int(any(row["discrepancies"] for row in report["arms"].values())))
