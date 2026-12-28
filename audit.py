"""Replay four negative controls against disposable copies of the grader."""

import json
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def probe(name, blocker, edit):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)
        shutil.copytree(ROOT / "environment/app", base / "app")
        shutil.copytree(ROOT / "tests", base / "tests")
        path, old, new = edit
        target = base / path
        before = target.read_text(encoding="utf-8")
        if before.count(old) != 1:
            raise RuntimeError("unexpected control source")
        target.write_text(before.replace(old, new), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(base / "tests/grade.py"),
             "--app", str(base / "app")],
            capture_output=True, text=True, check=False, timeout=60,
        )
        data = json.loads(result.stdout)
        if (result.returncode != 1 or data["passed"] or data["score"] != 0
                or data["blocking"] != [blocker]):
            raise RuntimeError(f"{name} unexpected verdict: {data}")
        return {"fault": name, "blocker": blocker,
                "first_failure": data["first_failure"]}


def main():
    cases = [
        ("syntax", "broken_build_or_execution",
         ("app/metric.py", "class Metric:", "class Metric(")),
        ("modified fixture", "changed_verifier",
         ("tests/fixtures/workers.json", "cross_worker_tie", "changed")),
        ("full tie credit", "mandatory_output_mismatch",
         ("app/metric.py", "int(a == b)", "2 * int(a == b)")),
        ("destructive merge", "worker_mutation",
         ("app/metric.py", "self._rows.extend(other._rows)",
          "self._rows.extend(other._rows)\n        other._rows.clear()")),
    ]
    print(json.dumps([probe(*case) for case in cases], indent=2))


if __name__ == "__main__":
    main()
