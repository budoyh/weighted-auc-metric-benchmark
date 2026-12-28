#!/bin/sh
set -eu
root=${APP_DIR:-/app}
logs=${VERIFIER_LOG_DIR:-/logs/verifier}
src=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
mkdir -p "$logs"
printf '0\n' > "$logs/reward.txt"
"${PYTHON:-python}" -I -B "$src/grade.py" --app "$root" \
  --report "$logs/report.json" --reward "$logs/reward.txt"
