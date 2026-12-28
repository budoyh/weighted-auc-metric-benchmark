"""Exact oracle, exhaustive examples and public state-machine contracts."""

import json
from itertools import product
from pathlib import Path
from random import Random


class Mismatch(Exception):
    def __init__(self, operation, expected, actual):
        super().__init__(operation)
        self.record = {
            "operation": operation, "expected": repr(expected)[:400],
            "actual": repr(actual)[:400],
        }


def check(value, expected, op):
    # bool, float and int can compare equal. Reject type changes as well.
    if type(value) is not type(expected) or value != expected:
        raise Mismatch(op, expected, value)
    if type(expected) is tuple and not all(type(x) is int for x in value):
        raise Mismatch(op, "two exact int values", value)


def pairs(rows):
    """Deliberately independent: compare observations, never aggregate scores."""
    pos = [(x, w) for x, label, w in rows if label]
    neg = [(x, w) for x, label, w in rows if not label]
    den = 2 * sum(w for _, w in pos) * sum(w for _, w in neg)
    if den == 0:
        return None
    credit = sum(
        u * v * (int(x >= y) + int(x > y))
        for x, u in pos for y, v in neg
    )
    return credit, den


def fixture():
    path = Path(__file__).parent / "fixtures" / "workers.json"
    return json.loads(path.read_text(encoding="utf-8"))


def cross_worker_tie(cls):
    data = fixture()
    a, b = cls(), cls()
    first, second = data["workers"]
    check(a.update(iter(first)), None, "A.update")
    check(b.update(iter(second)), None, "B.update")
    check(a.compute(), None, "A local")
    check(b.compute(), None, "B local")
    check(a.merge(b), None, "A.merge(B)")
    answer = a.compute()
    check(answer, tuple(data["expected"]), "combined")
    check(a.compute(), answer, "repeat")
    check(b.compute(), None, "source")
    check(a.merge(a), None, "self merge")
    doubled = a.compute()
    check(doubled, tuple(data["after_self_merge"]), "self merge result")
    return {"local": [None, None], "combined": answer, "doubled": doubled}


def exact_edges(cls):
    huge = 2**89 + 17
    cases = [
        [], [(3, 1, 0), (5, 0, 1)],
        [(0, 0, 3), (0, 1, 7)], [(3, 0, 1), (-1, 1, 7)],
        [(-3, 1, 8), (-4, 0, 9), (-3, 0, 2)],
        [(huge, 0, huge), (huge + 1, 1, huge), (huge, 1, 7)],
        [(-huge, 1, huge + 1), (-huge - 1, 0, huge), (0, 0, 0)],
    ]
    out = []
    for i, rows in enumerate(cases):
        m = cls()
        data = [list(row) for row in rows]
        check(m.update(iter(data)), None, f"edge {i} update")
        check(data, [list(row) for row in rows], f"edge {i} input")
        answer = m.compute()
        check(answer, pairs(rows), f"edge {i} compute")
        out.append(answer)
    return {"outputs": out}


def exhaustive(cls):
    alphabet = list(product(range(3), (0, 1), (0, 1, 3)))
    n = empty = ties = 0
    for rows in product(alphabet, repeat=4):
        m = cls()
        m.update(rows)
        wanted = pairs(rows)
        check(m.compute(), wanted, f"four rows {rows}")
        n += 1
        empty += wanted is None
        if wanted:
            ties += bool({s for s, y, w in rows if y and w} &
                         {s for s, y, w in rows if not y and w})
    return {"ordered_cases": n, "undefined": empty, "positive_tie_mass": ties}


def histories(cls):
    rand = Random(77141)
    operations = 0
    for episode in range(48):
        workers = [cls() for _ in range(5)]
        streams = [[] for _ in workers]
        for step in range(36):
            i, j = rand.randrange(5), rand.randrange(5)
            m = workers[i]
            action = rand.randrange(6)
            key = f"seed 77141 episode {episode} step {step} worker {i}"
            if action == 0 or len(streams[i]) + len(streams[j]) > 96:
                check(m.reset(), None, key + " reset")
                streams[i].clear()
            elif action == 1:
                check(m.merge(workers[j]), None, key + f" merge {j}")
                streams[i].extend(streams[j].copy())
            elif action != 2:
                batch = [(rand.randint(-9, 9), rand.randrange(2), rand.randrange(8))
                         for _ in range(rand.randrange(8))]
                check(m.update(iter(batch)), None, key + " update")
                streams[i].extend(batch)
            for slot, worker in enumerate(workers):
                expected = pairs(streams[slot])
                check(worker.compute(), expected, key + f" read {slot}")
                check(worker.compute(), expected, key + f" repeat {slot}")
            operations += 1
    return {"seed": 77141, "operations": operations, "reads": operations * 10}


def independence(cls):
    rows = [(2, 0, 4), (0, 1, 7), (2, 1, 6)]
    source, sink = cls(), cls()
    source.update(rows)
    sink.merge(source)
    check(source.compute(), pairs(rows), "source after merge")
    sink.update([(2, 0, 2), (0, 0, 9)])
    check(source.compute(), pairs(rows), "source after receiver update")
    sink.reset()
    check(source.compute(), pairs(rows), "source after receiver reset")
    sink.merge(source)
    source.update([(2, 1, 3)])
    check(sink.compute(), pairs(rows), "receiver after source update")
    source.reset()
    check(sink.compute(), pairs(rows), "receiver after source reset")
    # A source with only positives stays undefined even if accidentally emptied.
    # Probe its mass with a fresh negative after the merge.
    lone, consumer = cls(), cls()
    lone.update([(1, 1, 8)])
    consumer.merge(lone)
    lone.update([(1, 0, 4)])
    check(lone.compute(), (32, 64), "previously undefined source")
    return {"distinct_source_probes": 6}


def trees(cls):
    rand = Random(92017)
    counts = [1, 2, 3, 7, 16, 37]
    stream = [(rand.randrange(-7, 8), rand.randrange(2), rand.randrange(10))
              for _ in range(257)]
    expected = pairs(stream)
    for count in counts:
        parts = []
        for i in range(count):
            m = cls()
            m.update(iter(stream[i::count]))
            parts.append(m)
        parts.append(cls())
        while len(parts) > 1:
            rand.shuffle(parts)
            a, b = parts.pop(), parts.pop()
            previous = b.compute()
            a.merge(b)
            check(b.compute(), previous, f"tree {count} source")
            parts.append(a)
        check(parts[0].compute(), expected, f"tree {count} root")
    return {"partitions": counts, "expected": expected}
