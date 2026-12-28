# Measurement record

These local reports were produced on 28 December 2026 with CPython 3.12.14
on Windows. Each evaluated target has its own independently timed baseline
using the unchanged [pair loop](../tests/baseline.py). The runs were sequential. The model column below reports the fresh-context attempt.
The [author-context control](author.json) is archived separately. The data are synthetic. There is no network or accelerator in
the timed operation.

## Correctness

The independent oracle iterates over actual positive and negative pairs
and counts the two comparisons, greater than or equal and strictly greater.
The 18-symbol alphabet contains scores 0, 1, 2 crossed with binary labels
and weights 0, 1, 3. All 104,976 ordered length-four sequences were used.
Of these, 40,176 were undefined and 35,808 had a positive mass of ties.
The latter are precisely the sequences changed by giving ties full credit.

Forty-eight histories of 36 operations each run on five workers using
seed 77141. Every step reads all five workers twice. Seed 92017 yields a
257-row stream merged with 1, 2, 3, 7, 16 and 37 partitions, plus an empty
worker, in shuffled trees. All roots returned (317235,639360). The
[negative controls](controls.json) retain the first failing operation.
The [starter](starter.json) is a separate, fully correct negative control
for the speed and storage requirements.

## Timing protocol

The generator uses one Python Random stream seeded with 22933. It draws
score, label and weight in that order. Labels are binary and weights are
0 through 3. It emits the small, repeated and wide datasets in order.
The sharded measurement then reuses the repeated rows, round-robin across
eight workers. The report unit is one construction and update or one
shard assembly, followed by **two** reads. It includes sorting and all
worker merges. Generation, slicing, oracle, output verification, memory
audit and JSON serialization are outside the timer.

Both paths get one unmeasured warm-up. Seven timed pairs alternate order,
beginning with the baseline. The clock is `perf_counter_ns`. Divide the
two path medians, not the individual pairwise ratios. The 256-row case is
diagnostic. Timing varies with machine and load. Compare within each
report and retain all seven samples, including outliers.

| Workload | Rows | Distinct scores | Reference ms | Model ms | Expected output |
| --- | ---: | ---: | ---: | ---: | --- |
| Small | 256 | 8 | 0.0257 | 0.0154 | (40699,75600) |
| Repeated | 3,072 | 32 | 0.2137 | 0.1468 | (5450446,10692992) |
| Wide | 3,072 | 3,066 | 1.4418 | 1.0752 | (5737170,11185650) |
| Eight workers | 3,072 | 32 | 0.2434 | 0.2093 | (5450446,10692992) |

## Retained state

The storage pass repeats the entire 3,072-row batch 64 times. The grader
inspects the live object after each update. Both optimized implementations
kept exactly 32 buckets at every checkpoint. The starter retained 196,608
row references. The largest estimated reachable instance sizes were 5,822
bytes for the reference, 6,337 for the trial and 1,967,238 for the starter.
The estimate traverses ordinary containers with identity deduplication.
Repeated inputs reuse row objects. Values are neither peak process memory
nor an estimate for streams containing only newly allocated objects.

## Reproduction notes

The first byte comparison of a patched scratch copy exposed Git's Windows
CRLF conversion. Reapplying with a command-local LF setting produced exact
matches for both patches. The submitted code and measurements were unchanged.
The local Docker daemon was unavailable. A native shell replay exercised
the oracle and verifier paths with temporary directory overrides and wrote
reward 1. See [environment notes](../ENVIRONMENT.md).
