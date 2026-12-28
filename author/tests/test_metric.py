import unittest

from metric import Metric


class TestMetric(unittest.TestCase):
    def test_weighted_tie_at_zero(self):
        m = Metric()
        m.update(iter([(0, 1, 4), (0, 0, 3), (-1, 0, 1)]))
        self.assertEqual(m.compute(), (20, 32))
        self.assertEqual(m.compute(), (20, 32))

    def test_zero_mass_and_reset(self):
        m = Metric()
        m.update([(5, 0, 0), (3, 1, 2)])
        self.assertIsNone(m.compute())
        m.update([(2, 0, 7)])
        self.assertEqual(m.compute(), (28, 28))
        m.reset()
        self.assertIsNone(m.compute())
        m.update([(7, 0, 8)])
        self.assertIsNone(m.compute())

    def test_independent_workers(self):
        a, b = Metric(), Metric()
        b.update([(1, 1, 3), (2, 0, 2)])
        a.merge(b)
        a.update([(1, 0, 1)])
        self.assertEqual(b.compute(), (0, 12))
        b.reset()
        self.assertEqual(a.compute(), (3, 18))

    def test_large_self_merge(self):
        m = Metric()
        k = 2**74
        m.update([(k + 1, 1, k), (k, 0, k)])
        m.merge(m)
        self.assertEqual(m.compute(), (8 * k * k, 8 * k * k))
