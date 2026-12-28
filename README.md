# Weighted ROC AUC at worker scale

An expert Python performance task for a small machine learning evaluation
framework. A positive and a negative on **different workers** can tie. Returning
an average of worker AUCs silently loses their contribution. The challenge is
to keep exact weighted pair counts while removing the quadratic comparison.

| Example | Local result | After merging |
| --- | --- | --- |
| A receives (2,1,3), (0,1,1) | undefined | A receives B and returns (12,24) |
| B receives (2,0,2), (1,0,1) | undefined | B remains unchanged |

Each triple means score, binary label and integer weight. Three units win,
six tie and three lose. The numerator is twice the wins plus the ties.
The denominator is twice the mass of all pairs. A tie counted as a win
would give (18,24).

## Reproduce in a clean checkout

Use CPython 3.12.14. The local path requires only the standard library and
no network. Run these commands at the repository root.

```sh
python verify.py --case cross_worker_tie
python verify.py --target reference
python verify.py --target trial
python audit.py
python verify.py --target starter
```

The case prints the two local results, the combined pair and (48,96)
after self-merge. The next two commands run the full grader. The audit
checks four rejected submissions in throwaway copies. **The last command
should exit 1.** It grades the intentionally slow starter. An accepted
run exits 0. Add `--report results.json` to save any grade.

| Reader | Start here |
| --- | --- |
| Solver | [Task statement](instruction.md) and [working starter](environment/app/) |
| Evaluator | [Rubric and blocking criteria](RUBRIC.md), [fixtures](tests/fixtures/), [grader](tests/grade.py) |
| Reviewer | [Reference reasoning](solution/README.md), [patch](solution/reference.patch), [scored model trial](trial/README.md) |
| Reproducer | [Environment and scripts](ENVIRONMENT.md), [measurements](evidence/README.md) |
| Rights review | [Permissions](RIGHTS.md) and [file inventory](SOURCES.csv) |

For a fresh attempt, expose **only** `instruction.md` and the contents of
`environment/app/` to the solver. Keep the grader, model output, reports and
reference outside that working tree. This published evaluation bundle contains
answers. Do not use a participant who has seen it for a blind comparison.

## Recorded checks

The reference and a [fresh-context model attempt](trial/README.md) each earned 100/100.
The grader was withheld from the new solver. The starter earned 60 raw points and a blocking
verdict. All three matched 104,976 ordered four-row inputs and 48 stateful
histories. The performance differences below are specific to the recorded
host and the repeated-score workload. Each measurement includes two reads.

| Evaluated implementation | Pair-loop median | Evaluated median | Speed ratio |
| --- | ---: | ---: | ---: |
| [Starter](evidence/starter.json) | 280.471 ms | 277.283 ms | 1.01× |
| [Reference](evidence/reference.json) | 259.932 ms | 0.214 ms | 1,216.34× |
| [Independent attempt](evidence/trial.json) | 249.788 ms | 0.147 ms | 1,701.55× |

The preliminary [author-context control](author/README.md) is preserved separately.

The [raw nanosecond samples](evidence/) determine these ratios before
rounding. This measures the metric kernel on synthetic CPU inputs. It does
not predict training speedup or model quality.
