"""Score a working tree. Use disposable containment for third-party code."""

import argparse
import hashlib
import importlib.util
import inspect
import json
import platform
import sys
import tabnanny
import tokenize
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import checks
from bench import benchmark, storage
from mutations import assess


ALLOWED = {"metric.py", "tests/test_metric.py"}
POINTS = ("weighted", "state", "speed", "storage", "tests", "scope", "style")


def digest(file):
    return hashlib.sha256(file.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def scope(app, manifest):
    files = {f.relative_to(app).as_posix(): f for f in app.rglob("*")
             if f.is_file() and "__pycache__" not in f.parts}
    locked = manifest["client"]
    unexpected = set(files) - ALLOWED - set(locked)
    unexpected.update(k for k, v in locked.items()
                      if k not in files or digest(files[k]) != v)
    return sorted(unexpected)


def load(app):
    for name in sorted(ALLOWED):
        file = app / name
        compile(file.read_bytes(), name, "exec")
    spec = importlib.util.spec_from_file_location("metric", app / "metric.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.Metric


def conventions(app, cls):
    problems = []
    for name, args in (("__init__", "(self)"), ("update", "(self, rows)"),
                       ("merge", "(self, other)"), ("compute", "(self)"),
                       ("reset", "(self)")):
        if str(inspect.signature(getattr(cls, name))) != args:
            problems.append(name)
    for name in sorted(ALLOWED):
        try:
            with tokenize.open(app / name) as f:
                tabnanny.process_tokens(tokenize.generate_tokens(f.readline))
        except tabnanny.NannyNag:
            problems.append(name)
    return problems


def grade(app, case=None):
    points = dict.fromkeys(POINTS, 0)
    report = {
        "python": platform.python_version(), "system": platform.system(),
        "case": case or "all", "checks": {}, "first_failure": None,
        "blocking": [], "points": points,
    }
    blockers, data = report["blocking"], report["checks"]
    step = "verifier integrity"
    try:
        manifest = json.loads((HERE / "lock.json").read_text(encoding="utf-8"))
        altered = [k for k, v in manifest["verifier"].items()
                   if not (HERE / k).is_file() or digest(HERE / k) != v]
        if altered:
            raise checks.Mismatch(step, [], altered)
        step = "build"
        cls = load(app)
        if case:
            step = case
            data[case] = checks.cross_worker_tie(cls)
        else:
            data["scope_changes"] = scope(app, manifest)
            points["scope"] = 5 if not data["scope_changes"] else 0
            data["style_issues"] = conventions(app, cls)
            points["style"] = 5 if not data["style_issues"] else 0
            for step, run, key, value in (
                ("exact_edges", checks.exact_edges, "weighted", 15),
                ("exhaustive", checks.exhaustive, "weighted", 20),
                ("independence", checks.independence, "state", 5),
                ("cross_worker_tie", checks.cross_worker_tie, "state", 5),
                ("histories_and_trees", checks.histories, "state", 0),
                ("merge_trees", checks.trees, "state", 5),
            ):
                data[step] = run(cls)
                points[key] += value
            step = "storage"
            data["storage"] = storage(cls)
            points["storage"] = 10 if data["storage"]["passed"] else 0
            step = "benchmark"
            timings = data["performance"] = benchmark(cls)
            for name, value in (("repeated", 10), ("wide", 5), ("sharded", 5)):
                if timings[name]["passed"]:
                    points["speed"] += value
            if not timings["repeated"]["passed"]:
                blockers.append("repeated_below_5x")
                report["first_failure"] = {
                    "operation": "repeated median speedup", "expected": ">= 5",
                    "actual": timings["repeated"]["speedup"],
                }
            step = "mutation tests"
            trials = data["mutations"] = assess(
                (app / "metric.py").read_text(encoding="utf-8"),
                (app / "tests/test_metric.py").read_text(encoding="utf-8"),
            )
            points["tests"] = 2.5 * len(trials["detected"])
    except checks.Mismatch as exc:
        blockers.append({"verifier integrity": "changed_verifier",
                         "independence": "worker_mutation"}.get(
                             step, "mandatory_output_mismatch"))
        report["first_failure"] = exc.record
    except Exception as exc:
        blockers.append("changed_verifier" if step == "verifier integrity"
                        else "broken_build_or_execution")
        report["first_failure"] = {"operation": step, "exception": type(exc).__name__,
                                   "detail": str(exc).replace(str(app), "<app>")[:300]}
    if case:
        report.pop("points")
        report["passed"] = not blockers
    else:
        raw = sum(points.values())
        report.update(raw_score=raw, score=0 if blockers else raw,
                      passed=not blockers and raw >= 85)
    return report


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--app", required=True, type=Path)
    cli.add_argument("--report", type=Path)
    cli.add_argument("--reward", type=Path)
    cli.add_argument("--case", choices=["cross_worker_tie"])
    args = cli.parse_args()
    result = grade(args.app.resolve(), args.case)
    output = json.dumps(result, indent=2, sort_keys=True)
    if args.report:
        args.report.write_text(output + "\n", encoding="utf-8")
    if args.reward:
        args.reward.write_text("1\n" if result["passed"] else "0\n", encoding="utf-8")
    print(output)
    # A valid Harbor run can produce a zero reward. The standalone CLI signals
    # rejection via its exit status as well.
    if not result["passed"] and not args.reward:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
