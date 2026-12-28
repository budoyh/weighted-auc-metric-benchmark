# Executable rubric

Use `python verify.py --candidate WORKING_TREE` on a complete copy of
`environment/app/` containing the submission. Read `points`, `blocking`,
`first_failure`, `raw_score`, `score` and `passed` in the JSON output.
`--case cross_worker_tie` is a quick diagnostic with no grade.

## Blocking criteria

A blocker makes the official score zero and the binary reward zero.
Without a blocker the official score is the point sum. At least 85 of 100
is required for acceptance. A missing or incomplete run cannot pass.

| Code | Trigger | Reproduction |
| --- | --- | --- |
| broken_build_or_execution | Required source fails to compile, import or execute in the grader. An aborted run or timeout also earns no reward. | Syntax control in `audit.py` |
| changed_verifier | A locked grading file is changed or missing. An evaluator must also reject any change to the trusted runner, manifest or checks themselves. | Altered fixture in `audit.py` |
| mandatory_output_mismatch | Wrong value, type or mutator result in the fixed, exhaustive, history, tree or timed workloads | Full tie credit in `audit.py` |
| worker_mutation | A source or receiver fails the dedicated worker isolation probes. Mutation detected elsewhere also blocks under mandatory mismatch. | Destructive merge in `audit.py` |
| repeated_below_5x | Baseline median divided by submission median is less than 5 on the repeated workload | `python verify.py --target starter` |

The grader stops at the first build, integrity or mandatory semantic error.
It records the failing operation with expected and actual values where
applicable. A timing blocker preserves the full diagnostic point breakdown.
Running `python audit.py` must reproduce the four failures in
[evidence/controls.json](evidence/controls.json). No working files are changed.

## Points

| Requirement | Points | Machine check |
| --- | ---: | --- |
| Weighted result | 15 | All seven edge fixtures, including one-pass input, extreme integers, zeros and negative scores, agree with an independent pair loop |
| Weighted result | 20 | Every ordered four-row batch agrees exactly, including tuple type, both integers and undefined results |
| State and merge | 5 | Source and destination remain independent across updates and resets, including the single-class source probe |
| State and merge | 5 | Cross-worker tie, repeated read, unchanged source and self-merge match [the fixture](tests/fixtures/workers.json) |
| State and merge | 5 | All 48 seeded histories and all six randomized merge trees match the observation-level oracle |
| Performance | 10 | At least 5× on 3,072 rows with 32 score levels |
| Performance | 5 | At least 3× on 3,072 rows sampled from one million score levels |
| Performance | 5 | At least 3× on eight shards of the repeated workload, including worker construction and merge |
| Code quality | 10 | After each of 64 updates retain only one per-score table of at most 32 aggregate pairs plus optional integer counters. No row list. Both mass columns must match independently accumulated totals. |
| Test quality | 10 | 2.5 for each detected defect under the rules below |
| Edit scope | 5 | Only `metric.py` and `tests/test_metric.py` may change. The example client must remain identical. No extra source or data files. |
| Conventions | 5 | Both sources compile, pass tabnanny and retain the starter's exact constructor and method signatures |

### Test quality

The candidate tests run in six distinct temporary directories via isolated
Python interpreters. The suite must have a runnable test and pass on both
the candidate and the correct pairwise implementation. A false alarm,
empty suite or error on a correct version earns zero for the entire row.
Each faulty version must produce at least one assertion failure without
errors. Import failures, timeouts and skips earn no kill.

| Seeded fault | Observation that distinguishes it |
| --- | --- |
| full_tie | Equal positive and negative scores have half credit |
| omit_zero | An observation at score zero can carry nonzero mass |
| consume_source | Merging must not clear the source worker |
| stale_reset | Previously defined output must become undefined after reset |

### Audit boundaries

The retention contract concerns ordinary Python instance storage.
Arbitrary global caches, disk state, external calls, answer lookup,
grader inspection and timing manipulation are out of scope and invalidate
the attempt on review. The verifier checks the declared representation,
not arbitrary hidden state. The immutable harness should be supplied by
the evaluator. A hash manifest detects accidental or unauthorized edits
relative to a trusted copy. It is not a sandbox. Scope ignores generated
`__pycache__` and the local wrapper omits Git metadata.
