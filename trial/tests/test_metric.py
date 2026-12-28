import unittest
from itertools import product

from metric import Metric


def pair_result(rows):
    credit = mass = 0
    for a, label, p in rows:
        if label == 1:
            for b, other_label, n in rows:
                if other_label == 0:
                    mass += 2 * p * n
                    credit += p * n * (2 if a > b else int(a == b))
    return (credit, mass) if mass else None


class MetricTests(unittest.TestCase):
    def test_empty_and_zero_weight(self):
        metric = Metric()
        self.assertIsNone(metric.compute())
        for label in (0, 1):
            metric.update([(0, label, 3), (1, 1 - label, 0)])
            self.assertIsNone(metric.compute())
            metric.reset()

    def test_small_streams(self):
        choices = list(product((-1, 0, 1), (0, 1), (1, 3)))
        for rows in product(choices, repeat=3):
            metric = Metric()
            self.assertIsNone(metric.update(iter(rows)))
            self.assertEqual(metric.compute(), pair_result(rows), rows)

    def test_zero_ties_and_large_integers(self):
        big = 2**100 + 1
        metric = Metric()
        metric.update([(0, 0, big), (0, 1, 2), (0, 1, 3)])
        self.assertEqual(metric.compute(), (5 * big, 10 * big))
        metric.update([(big, 1, big), (big - 1, 0, 7), (-big, 1, 1)])
        expected = (5 * big + 2 * big * (big + 7), 2 * (big + 6) * (big + 7))
        self.assertEqual(metric.compute(), expected)
        self.assertEqual(metric.compute(), expected)

    def test_snapshot_and_reset(self):
        receiver, source = Metric(), Metric()
        source.update([(0, 0, 2), (1, 1, 3)])
        self.assertIsNone(receiver.merge(source))
        receiver.update([(0, 1, 1), (1, 0, 4)])
        self.assertEqual(receiver.compute(), (26, 48))
        self.assertEqual(source.compute(), (12, 12))
        source.update([(0, 0, 1)])
        self.assertEqual(receiver.compute(), (26, 48))
        self.assertIsNone(receiver.reset())
        self.assertIsNone(receiver.compute())
        self.assertEqual(source.compute(), (18, 18))
        receiver.update([(0, 1, 1), (1, 0, 1)])
        self.assertEqual(receiver.compute(), (0, 2))

    def test_merge_tree_and_self_merge(self):
        a, b, c = Metric(), Metric(), Metric()
        a.merge(b)
        a.update([(2, 1, 3), (0, 1, 1)])
        b.update([(2, 0, 2)])
        c.update([(1, 0, 1)])
        b.merge(c)
        a.merge(b)
        self.assertEqual(a.compute(), (12, 24))
        self.assertIsNone(a.merge(a))
        self.assertEqual(a.compute(), (48, 96))
        a.update([(0, 0, 1)])
        self.assertEqual(a.compute(), (62, 112))
