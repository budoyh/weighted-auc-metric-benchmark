"""Exact weighted ROC AUC on a stream of integer observations."""


class Metric:
    def __init__(self):
        self._counts = {}

    def update(self, rows):
        counts = self._counts
        for score, label, weight in rows:
            if not weight:
                continue
            bucket = counts.get(score)
            if bucket is None:
                bucket = counts[score] = [0, 0]
            bucket[label] += weight

    def merge(self, other):
        for score, (negative, positive) in other._counts.items():
            old_n, old_p = self._counts.get(score, (0, 0))
            self._counts[score] = [old_n + negative, old_p + positive]

    def compute(self):
        higher = negatives = credit = 0
        for score in sorted(self._counts, reverse=True):
            n, p = self._counts[score]
            credit += n * (2 * higher + p)
            higher += p
            negatives += n
        if not higher or not negatives:
            return None
        return credit, 2 * higher * negatives

    def reset(self):
        self._counts.clear()
