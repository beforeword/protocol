"""Reconstruct the fixtures from the published repository. No model outputs are used."""
from pathlib import Path
import hashlib
import runpy
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from verify import IDS, encode, require

root = HERE.parents[1]
suite = runpy.run_path(str(root / "core/reading/check.py"))
rows = list(suite["study_paths"](root / "research/reading-29"))[:1500] + list(suite["controls"]())
require(len(rows) == len(IDS), "Input count changed")
checksums = []
for position, key, filename in ((0,"steps","inputs.jsonl"), (1,"results","expected.jsonl")):
    data = b"".join(encode({"id": uid, key: record[position]}) + b"\n" for uid, record in zip(IDS, rows))
    checksums.append(hashlib.sha256(data).hexdigest() + "  " + filename + "\n")
    dest = HERE / filename
    if dest.exists():
        require(dest.read_bytes() == data, f"Changed {filename}")
    else:
        dest.write_bytes(data)
dest = HERE / "SHA256SUMS"
data = "".join(checksums).encode("ascii")
if dest.exists():
    require(dest.read_bytes() == data, "Manifest changed")
else:
    dest.write_bytes(data)
print("Verified study paths and local controls")
