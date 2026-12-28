"""Fixed workloads, independent retained-state audit and paired timings."""

import sys
from random import Random
from statistics import median
from time import perf_counter_ns

from baseline import Metric as Baseline
from checks import check, pairs


def workloads():
    rng = Random(22933)
    for name, size, levels in (
        ("small", 256, 8),
        ("repeated", 3072, 32),
        ("wide", 3072, 1_000_000),
    ):
        rows = [(rng.randrange(levels), rng.randrange(2), rng.randrange(4))
                for _ in range(size)]
        yield name, rows


def retained_bytes(value, seen):
    """Reachable instance graph estimate. This is not process peak RSS."""
    if id(value) in seen:
        return 0
    seen.add(id(value))
    size = sys.getsizeof(value)
    if isinstance(value, dict):
        for k, v in value.items():
            size += retained_bytes(k, seen) + retained_bytes(v, seen)
    elif isinstance(value, (tuple, list, set)):
        size += sum(retained_bytes(v, seen) for v in value)
    return size


def storage(cls):
    rows = dict(workloads())["repeated"]
    totals = {}
    m = cls()
    peak = 0
    history = []
    first_bad = None
    orders = {0, 1}
    for repeat in range(1, 65):
        m.update(rows)
        for score, label, weight in rows:
            totals.setdefault(score, [0, 0])[label] += weight
        state = getattr(m, "__dict__", {})
        peak = max(peak, sys.getsizeof(m) + retained_bytes(state, set()))
        tables = [v for v in state.values() if type(v) is dict]
        table = tables[0] if len(tables) == 1 else {}
        shape = (
            len(tables) == 1 and not getattr(cls, "__slots__", ())
            and all(type(v) in (int, dict) for v in state.values())
            and set(table) <= set(totals)
            and all(type(k) is int and type(v) in (tuple, list) and len(v) == 2
                    and all(type(n) is int for n in v) for k, v in table.items())
        )
        if shape:
            for order in orders.copy():
                if any(list(table.get(k, (0, 0))) != (v if not order else v[::-1])
                       for k, v in totals.items()):
                    orders.discard(order)
        if (not shape or not orders or len(table) > 32) and first_bad is None:
            first_bad = repeat
        history.append(len(table) if tables else None)
    return {
        "passed": first_bad is None,
        "first_bad_update": first_bad,
        "updates": len(history), "rows_per_update": len(rows),
        "buckets_after_each_update": history,
        "peak_retained_bytes_estimate": peak,
        "largest_row_list": max((len(v) for v in state.values()
                                 if type(v) is list), default=0),
    }


def run_worker(cls, parts):
    root = cls()
    if len(parts) == 1:
        root.update(parts[0])
    else:
        for part in parts:
            child = cls()
            child.update(part)
            root.merge(child)
    return root.compute(), root.compute()


def benchmark(cls):
    fixtures = dict(workloads())
    results = {}
    for name, source, shards, limit in (
        ("small", "small", 1, None),
        ("repeated", "repeated", 1, 5),
        ("wide", "wide", 1, 3),
        ("sharded", "repeated", 8, 3),
    ):
        rows = fixtures[source]
        parts = [rows[j::shards] for j in range(shards)]
        answer = pairs(rows)
        times = {"baseline": [], "candidate": []}
        paths = [("baseline", Baseline), ("candidate", cls)]
        # Warm each path once. Construct both metrics inside the timed region.
        for repeat in range(-1, 7):
            for label, impl in (paths if repeat % 2 == 0 else paths[::-1]):
                start = perf_counter_ns()
                outputs = run_worker(impl, parts)
                elapsed = perf_counter_ns() - start
                for j, out in enumerate(outputs):
                    check(out, answer, f"{name} {label} pair {repeat} read {j}")
                if repeat >= 0:
                    times[label].append(elapsed)
        med = {k: median(v) for k, v in times.items()}
        speedup = med["baseline"] / max(1, med["candidate"])
        results[name] = {
            "rows": len(rows), "distinct_scores": len({x for x, _, _ in rows}),
            "workers": shards, "reads": 2, "output": answer,
            "raw_ns": times, "median_ns": med, "speedup": speedup,
            "threshold": limit, "passed": limit is None or speedup >= limit,
        }
    return results
