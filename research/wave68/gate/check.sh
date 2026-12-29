#!/bin/sh
# Run from any directory. No registry access, package scripts or user configuration.
set -eu
src=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
dest=${1:-"$tmp/dist"}
mkdir -p "$dest" "$tmp/home" "$tmp/client"
out=$(CDPATH= cd -- "$dest" && pwd)
export HOME="$tmp/home" PYTHONDONTWRITEBYTECODE=1 SOURCE_DATE_EPOCH=1767225600
export PIP_CONFIG_FILE=/dev/null PIP_NO_INDEX=1 PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_NO_CACHE_DIR=1
export npm_config_offline=true npm_config_ignore_scripts=true npm_config_audit=false npm_config_fund=false
export npm_config_userconfig=/dev/null npm_config_cache="$tmp/cache" npm_config_update_notifier=false
py=${PYTHON:-python3}
node -e "if(Number(process.versions.node.split('.')[0])<22) throw Error('Node.js 22+ required')"
"$py" -c 'import sys; assert sys.version_info >= (3,11); import setuptools; assert int(setuptools.__version__.split(".")[0]) >= 77'
if [ -f "$src/../../comparison-48/items.json" ]; then
  "$py" -I -B "$src/replay.py"
fi
cp -R "$src/js" "$tmp/js"
cp -R "$src/python" "$tmp/python"
(cd "$tmp/js" && node test.mjs && npm pack --silent --pack-destination "$tmp")
(cd "$tmp/python" && "$py" -B test.py && "$py" -m pip wheel --quiet --no-deps --no-build-isolation --wheel-dir "$tmp" .)
tgz=beforeword-action-gate-1.0.0.tgz
whl=beforeword_action_gate-1.0.0-py3-none-any.whl
cd "$tmp/client"
npm install --silent --no-package-lock "$tmp/$tgz"
"$py" -m venv "$tmp/venv"
venv="$tmp/venv/bin"
"$venv/python" -m pip install --quiet --no-deps "$tmp/$whl"
cp "$src/js/test.mjs" .
cp "$src/python/test.py" .
node test.mjs
"$venv/python" -I -B test.py
./node_modules/.bin/beforeword-action-gate demo > node.json
"$venv/beforeword-action-gate" demo > python.json
"$venv/python" -I -B - <<'PY'
import json
from pathlib import Path
one, two = [json.loads(Path(f).read_bytes()) for f in ("node.json","python.json")]
assert one == two and one.pop("callback_byte_counts") == [20,10]
assert set(one) == {"forged","snapshot","replay","truncated","exact"}
for name, r in one.items():
    called = name in ("snapshot","exact")
    assert r == dict(status="RECORD_ONLY", authority="NONE", finalMeaningAllowed=False,
                     operation="RELEASE_EXACT" if name in ("truncated","exact") else "INSPECT_SNAPSHOT",
                     decision="RETURNED" if called else "HALT", invoked=called)
print("Installed packages agree on all five decisions and delivered byte counts.")
PY
"$venv/python" -I -B - "$tmp/$tgz" "$tmp/$whl" <<'PYTHON'
import sys, tarfile, zipfile
with tarfile.open(sys.argv[1]) as archive:
    names = {"package/"+x for x in ("index.mjs", "index.d.mts", "sample.txt", "cli.mjs",
                                     "package.json", "README.md", "NOTICE.md")}
    assert set(archive.getnames()) == names and len(archive.getnames()) == len(names)
    assert all(m.isfile() for m in archive.getmembers())
with zipfile.ZipFile(sys.argv[2]) as archive:
    assert archive.testzip() is None
    package = "beforeword_action_gate/"
    meta = "beforeword_action_gate-1.0.0.dist-info/"
    names = {package+n for n in ("__init__.py", "__main__.py", "sample.txt")}
    names |= {meta+n for n in ("METADATA", "WHEEL", "entry_points.txt", "licenses/NOTICE.md", "RECORD")}
    assert names <= set(archive.namelist()) <= names | {meta+"top_level.txt"}
    assert len(set(archive.namelist())) == len(archive.namelist())
    assert b"Root-Is-Purelib: true" in archive.read(meta+"WHEEL")
    assert b"Tag: py3-none-any" in archive.read(meta+"WHEEL")
    assert b"Requires-Dist:" not in archive.read(meta+"METADATA")
PYTHON
cp "$tmp/$tgz" "$tmp/$whl" "$out/"
