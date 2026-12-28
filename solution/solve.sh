#!/bin/sh
set -eu
root=${APP_DIR:-/app}
src=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cp "$src/metric.py" "$root/metric.py"
cp "$src/tests/test_metric.py" "$root/tests/test_metric.py"
