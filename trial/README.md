# Held-out model trial

**Model** — GPT-6 family, Codex coding agent, fresh context, medium reasoning.
**Date** — 28 December 2026. **Attempts** — one. **Verdict** — 100/100,
no blocking criterion. The [original output patch](trial.patch) includes
both the implementation and the tests. The [grade](../evidence/trial.json)
contains the exact timing samples, verdicts and scoring breakdown.

## Protocol

The evaluator created a new task directory containing only the
[statement](../instruction.md) and the three [starter files](../environment/app/).
A fresh solver agent was started without the authoring conversation.
It was instructed to stay inside that directory, use no network or prior
answers and consult no grading or reference code. Its [task prompt](prompt.md)
contains no implementation guidance beyond the supplied statement.
This was context and working-directory separation within the same local
runtime. It was not a separate machine or an externally attested exam.

The solver returned one two-file answer, then stopped. It did not receive
the hidden grade, timings or mutations before submission. The evaluator
compared the diff, confirmed that demo.py was unchanged, generated a patch,
applied it to a new starter tree and checked the result against both returned
files. The code was not corrected after generation. Git normalizes line
endings to LF.

The solver accumulated negative and positive weights in mutable pairs,
iterated keys in ascending order and unpacked both totals before modifying
a bucket during merge. Its five tests include an independent pair loop for
1,728 length-three streams. See [metric.py](metric.py),
[tests/test_metric.py](tests/test_metric.py) and the [public test replay](public-tests.txt).

## Independent grading

```sh
python verify.py --target trial --report trial-replay.json
```

The recorded command used `--report evidence/trial.json`.
[Console output](console.txt) and [report](../evidence/trial.json) agree.
Exit status 0. The test suite passed on the solver and the control. Each
of the four seeded defects triggered an assertion failure.

| Criterion | Earned | Available |
| --- | ---: | ---: |
| Weighted results | 35 | 35 |
| State and merge | 15 | 15 |
| Performance | 20 | 20 |
| Retained storage | 10 | 10 |
| Fault detection | 10 | 10 |
| Edit scope | 5 | 5 |
| Conventions | 5 | 5 |
| **Total** | **100** | **100** |

The repeated-workload medians were 249.7881 ms for the pair loop and
0.1468 ms for the solver. The last of 64 updates still had 32 buckets.
The measurement applies only to this attempt and host.

The earlier [author-context run](../author/README.md) is retained as a
development control. It was not counted as a held-out attempt. The
reference, the starter, the evaluation fixtures, the point rules and the
blocking thresholds were unchanged for the fresh solver.
