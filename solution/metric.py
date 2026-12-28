"""Exact additive sufficient statistics for the weighted ROC AUC."""


class Metric:
    def __init__(self):
        # Immutable values let workers share an initial value without aliases.
        self._mass = {}

    def update(self, rows):
        mass = self._mass
        for score, label, weight in rows:
            pos, neg = mass.get(score, (0, 0))
            if label:
                pos += weight
            else:
                neg += weight
            mass[score] = (pos, neg)

    def merge(self, other):
        mass = self._mass
        for score, (p, n) in other._mass.items():
            # Replacing values preserves dictionary size even for self-merge.
            pos, neg = mass.get(score, (0, 0))
            mass[score] = (pos + p, neg + n)

    def compute(self):
        positives = below = credit = 0
        for score in sorted(self._mass):
            p, n = self._mass[score]
            # Each lower negative gives two units, each tie gives one.
            credit += p * (2 * below + n)
            below += n
            positives += p
        if not positives or not below:
            return None
        return credit, 2 * positives * below

    def reset(self):
        self._mass.clear()
