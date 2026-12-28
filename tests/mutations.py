"""Run the submitted public tests against isolated metric implementations."""

import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

BASE = Path(__file__).with_name("baseline.py").read_text(encoding="utf-8")
CHANGES = {
    "full_tie": ("int(a == b)", "2 * int(a == b)"),
    "omit_zero": ("self._rows.extend(rows)",
                  "self._rows.extend(row for row in rows if row[0] != 0)"),
    "consume_source": ("self._rows.extend(other._rows)",
                       "self._rows.extend(other._rows)\n        other._rows.clear()"),
    "stale_reset": ("self._rows.clear()", "pass"),
}
RUN = """
import json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
suite = unittest.defaultTestLoader.discover("tests", pattern="test_metric.py")
result = unittest.TextTestRunner(verbosity=1).run(suite)
print(json.dumps(dict(tests=result.testsRun, errors=len(result.errors),
                     failures=len(result.failures), skipped=len(result.skipped),
                     successful=result.wasSuccessful())))
"""


def execute(code, tests):
    with TemporaryDirectory() as d:
        cwd = Path(d)
        (cwd / "tests").mkdir()
        (cwd / "metric.py").write_text(code, encoding="utf-8")
        (cwd / "tests" / "test_metric.py").write_text(tests, encoding="utf-8")
        try:
            proc = subprocess.run(
                [sys.executable, "-I", "-B", "-c", RUN], cwd=cwd,
                capture_output=True, text=True, timeout=12, check=False,
            )
            if proc.returncode == 0:
                return json.loads(proc.stdout.splitlines()[-1])
        except (subprocess.TimeoutExpired, IndexError, ValueError):
            pass
    return {"tests": 0, "errors": 1, "failures": 0, "successful": False}


def assess(code, tests):
    runs = {"candidate": execute(code, tests), "correct": execute(BASE, tests)}
    clean = all(x["tests"] and x["successful"] and x["tests"] > x["skipped"]
                for x in runs.values())
    killed = []
    for name, (needle, replacement) in CHANGES.items():
        if BASE.count(needle) != 1:
            raise RuntimeError(f"mutation anchor changed: {name}")
        outcome = execute(BASE.replace(needle, replacement), tests)
        runs[name] = outcome
        if clean and outcome["failures"] and not outcome["errors"]:
            killed.append(name)
    return {"runs": runs, "clean": bool(clean), "detected": killed}
