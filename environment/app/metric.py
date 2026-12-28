"""Slow exact metric supplied to the solver."""


class Metric:
    def __init__(self):
        self._rows = []

    def update(self, rows):
        self._rows.extend(rows)

    def merge(self, other):
        self._rows.extend(other._rows)

    def compute(self):
        pos = [(s, w) for s, y, w in self._rows if y == 1]
        neg = [(s, w) for s, y, w in self._rows if y == 0]
        mass = 2 * sum(w for _, w in pos) * sum(w for _, w in neg)
        if not mass:
            return None
        credit = sum(
            p * n * (2 if a > b else int(a == b))
            for a, p in pos for b, n in neg
        )
        return credit, mass

    def reset(self):
        self._rows.clear()
