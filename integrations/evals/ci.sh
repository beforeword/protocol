#!/bin/sh
# Run from a prepared environment. No package installation, model or service needed.
set -eu
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1
export PROMPTFOO_DISABLE_TELEMETRY=1 PROMPTFOO_DISABLE_UPDATE=1
python3 -IB test_suite.py
python3 -IB test_local.py
for runner in lm-eval inspect promptfoo
do
  python3 -IB run_eval.py "$runner"
done
