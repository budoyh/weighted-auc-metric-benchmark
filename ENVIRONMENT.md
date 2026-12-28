# Environment and replay

## Native runner

Use CPython 3.12.14. There are no package installs, account requirements,
datasets, accelerators or background services. Commands use `python`
as the interpreter name. On Windows, select the corresponding Python 3.12
executable if the default interpreter differs.

To work on a clean candidate, first create a new directory.

```sh
python -c "import shutil; shutil.copytree('environment/app', 'scratch')"
cd scratch
python demo.py
python -m unittest discover -s tests -v
cd ..
python verify.py --candidate scratch
```

The untouched starter fails the speed gate. To replay the reference via
patch, start with that same clean scratch tree.

```sh
cd scratch
git -c core.autocrlf=false apply --check ../solution/reference.patch
git -c core.autocrlf=false apply ../solution/reference.patch
python -m unittest discover -s tests -v
cd ..
python verify.py --candidate scratch
```

Use a new empty working directory for the model patch
`trial/trial.patch`. Use `python verify.py --target author` to replay the
earlier author-context control. If your checkout tools rewrite line endings, keep
LF for patches and shell scripts. The packaged `--target` commands do not
need Git. Each assembles an isolated temporary copy of the starter and
overlays exactly the two submitted files. The grader expects a complete
working tree when passed `--candidate`. Keep reports outside that tree.

## Harbor-style layout

The root follows [Harbor's task layout](https://docs.harborframework.com/tasks/overview)
with schema 1.4 metadata. Only `environment/app/` is copied into the
solver image at `/app`. The [Dockerfile](environment/Dockerfile) pins
the official Python 3.12.14 slim Bookworm image by digest. No dependency
installation runs during the build. The image must be available locally
or fetched before an offline run. The execution workload needs no network.

The oracle uses `solution/solve.sh` to install the two reference files.
The verifier uses `tests/test.sh` to write a JSON report and a binary
`/logs/verifier/reward.txt`. Its shell exit code signals successful grading
even when the score is zero. Read the reward and the report. The standalone
CLI instead exits 1 on a rejected submission.

For a manual container replay on a POSIX host with Docker, run at the root.

```sh
docker build -t weighted-auc-local environment
mkdir -p local-results
docker run --rm --network none --cpus 1 --memory 2g \
  -v "$PWD/solution:/solution:ro" -v "$PWD/tests:/tests:ro" \
  -v "$PWD/local-results:/logs/verifier" weighted-auc-local \
  sh -c 'sh /solution/solve.sh && sh /tests/test.sh'
cat local-results/reward.txt
```

For the starter omit the solution mount and replace the shell command
with `sh /tests/test.sh`. Keep the reference out of candidate runs.
The local grading code executes the supplied candidate and tests. Run
untrusted submissions only in a dedicated disposable environment with no
secrets, sensitive mounts or external connectivity.

## Verified boundary

The native scorer ran on Windows with CPython 3.12.14. Both patches
applied to clean copies with LF output and passed their unit tests. The
shell entry points ran using Git Bash with explicit `APP_DIR`,
`VERIFIER_LOG_DIR` and `PYTHON` overrides and generated reward 1 for the
reference. The TOML was parsed with `tomllib`. Docker was unavailable on
the validation host, so neither an image build nor a full Harbor orchestrator
run is claimed. The native path is the directly tested reproduction path.
