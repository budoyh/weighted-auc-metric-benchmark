"""Exact weighted ROC AUC accumulated by score."""


class Metric:
    def __init__(self):
        self._weights = {}  # score -> [negative weight, positive weight]

    def update(self, rows):
        weights = self._weights
        for score, label, weight in rows:
            if weight:
                bucket = weights.get(score)
                if bucket is None:
                    bucket = weights[score] = [0, 0]
                bucket[label] += weight

    def merge(self, other):
        # Unpack both totals before modifying the bucket, even for self-merge.
        for score, (negative, positive) in other._weights.items():
            bucket = self._weights.setdefault(score, [0, 0])
            bucket[0] += negative
            bucket[1] += positive

    def compute(self):
        negatives = positives = credit = 0
        for score in sorted(self._weights):
            negative, positive = self._weights[score]
            # Lower negatives count twice, tied negatives count once.
            credit += positive * (2 * negatives + negative)
            negatives += negative
            positives += positive

        if not negatives or not positives:
            return None
        return credit, 2 * positives * negatives

    def reset(self):
        self._weights.clear()
