"""Run the Harbor grader locally on a packaged or external working tree."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    which = cli.add_mutually_exclusive_group()
    which.add_argument("--target", choices=["starter", "reference", "trial", "author"],
                       default="reference")
    which.add_argument("--candidate", type=Path, help="complete app working tree")
    cli.add_argument("--case", choices=["cross_worker_tie"])
    cli.add_argument("--report", type=Path, help="optional JSON output path")
    args = cli.parse_args()
    with TemporaryDirectory() as sandbox:
        app = Path(sandbox) / "app"
        if args.candidate:
            shutil.copytree(args.candidate, app, ignore=shutil.ignore_patterns(".git"))
        else:
            shutil.copytree(ROOT / "environment" / "app", app)
            if args.target != "starter":
                folder = ROOT / ("solution" if args.target == "reference" else args.target)
                for name in ("metric.py", "tests/test_metric.py"):
                    shutil.copyfile(folder / name, app / name)
        cmd = [sys.executable, "-I", "-B", str(ROOT / "tests" / "grade.py"),
               "--app", str(app)]
        if args.case:
            cmd.extend(["--case", args.case])
        if args.report:
            cmd.extend(["--report", str(args.report.resolve())])
        return subprocess.run(cmd, cwd=sandbox, timeout=180, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
