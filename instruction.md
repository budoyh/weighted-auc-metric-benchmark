# Accelerate the weighted ROC AUC accumulator

A training service evaluates thousands of validation batches on CPU workers.
The metric now spends longer comparing pairs than the trainer spends making
predictions. Replace its implementation without changing what users observe.
You are given a working but quadratic implementation and a small smoke test.

## Public contract

Use CPython 3.12 and its standard library. Edit only `metric.py` and
`tests/test_metric.py` in the working directory. Leave the public class,
parameter names, arity, return types and import path unchanged.

- `Metric()` starts empty. `update(self, rows)` accepts a finite iterable,
  possibly single use. Each row is a triple of Python integers
  `(score, label, weight)`. Scores can be negative, labels are 0 or 1, weights
  are nonnegative. Inputs are valid. Do not modify the rows.
- `compute(self)` returns `None` if either class has zero total weight.
  Otherwise return a pair of exact Python integers **without reducing it**.
  For every positive and negative pair, multiply their weights. Add that
  mass twice for a higher positive score, once for equal scores and zero
  otherwise. The second integer is twice total positive weight times total
  negative weight. No floats, thresholds or clipping. Both scores and weights
  may exceed 64 bits.
- `merge(self, other)` has the effect of adding a snapshot of a second
  worker's observations. A distinct source stays unchanged, including after
  further receiver updates. A self-merge doubles all weights once. Empty
  workers are valid. Arbitrary merge trees must agree with a single worker.
- `reset(self)` forgets everything. All three mutators return `None`.
  Repeated reads are stable. Reads do not close a stream.

Example: feed worker A `[(2,1,3), (0,1,1)]` and worker B
`[(2,0,2), (1,0,1)]`. Each returns `None`. After A merges B, A returns
`(12, 24)` and B still returns `None`. Three units win, six tie and three
lose. Self-merging A next returns `(48, 96)`.

## Engineering targets

Make updates and merges linear in their input sizes. Aim for at most
O(k log k) work to compute for k distinct scores. Keep one aggregate bucket
per score at most, with no individual rows or global state. For the storage
audit, use ordinary instance attributes and one built-in dictionary keyed
by integer score, with a pair of integer totals per key (list or tuple,
either class order, consistent throughout). Optional integer counters are
allowed. Zero-mass keys can be absent. Avoid framework or test-specific paths.

Add discoverable, deterministic `unittest` tests in `tests/test_metric.py`.
Import with `from metric import Metric`. Use only the public contract in
tests. Check ties, zero scores, source preservation and reset. A test must
pass on a correct alternative and fail on a faulty one. Run
`python -m unittest discover -s tests -v` and `python demo.py`.

## Assessment

The grader checks small exhaustive inputs, large exact integers, worker
histories and speed against the pair loop. It times fresh construction,
update or sharded update plus merge, and two reads, excluding generation.
The headline workload has 3,072 rows and 32 possible scores. After warm-up,
the ratio of baseline median to submission median across seven alternating
pairs must reach 5.0 on that workload. Timing is on the same host.

Weighted answers 35, state and merge 15, speed 20, retained storage 10,
test quality 10, edit scope 5 and code conventions 5. A broken build,
modified verifier, incorrect mandatory output, mutation of another worker,
or a headline speedup below 5 times blocks acceptance. Target at least
85/100 with no blocker. A hard-coded answer, introspection of grading code
or tampering with timing invalidates a submission.
