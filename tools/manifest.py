"""Build the release inventory from the Git index. Run before tagging, after staging."""
import hashlib
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode("utf-8").split("\0")
subprocess.run(["git", "diff", "--exit-code", "--quiet", "--", ".", ":(exclude)SHA256SUMS"],
               cwd=ROOT, check=True)
lines = []
for path in sorted(filter(None, paths)):
    if path == "SHA256SUMS" or path.startswith(".github/"):
        continue
    digest = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
    lines.append(f"{digest}  {path}\n")
(ROOT / "SHA256SUMS").write_bytes("".join(lines).encode("utf-8"))
print(len(lines), "release files")
