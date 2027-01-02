set -eu
export PYTHONDONTWRITEBYTECODE=1
py=${PYTHON:-python3}
node=${NODE:-node}
check_all() {
"$py" - <<'PY'
from pathlib import Path
from hashlib import sha256
for line in Path('SHA256SUMS').read_text().splitlines():
 h,name=line.split('  ',1)
 if sha256(Path(name).read_bytes()).hexdigest()!=h:raise ValueError(name)
print('Archive checksums OK')
PY
}
check_all
"$py" score.py
"$node" audit.mjs
"$py" score.py --follow
"$node" follow/check.mjs
"$py" window/score_control.py
"$py" regression.py --check
"$py" revisit/evaluate.py --check
"$py" check_marks.py
"$py" report/numwords.py
"$py" report/build.py
for d in participant participant-b;do (cd "$d"; "$py" test_offline.py);done
(cd integrations/decision/literal217; "$node" --test test.mjs ../literal215/test.mjs; "$node" demo.mjs | "$py" check_demo.py; "$node" verify.mjs --check)
check_all
