import unittest

from metric import Metric


class WorkerTests(unittest.TestCase):
    def test_split_tie_and_repeated_reads(self):
        a, b = Metric(), Metric()
        a.update([(2, 1, 3), (0, 1, 1)])
        b.update([(2, 0, 2), (1, 0, 1)])
        self.assertIsNone(a.compute())
        self.assertIsNone(b.compute())
        self.assertIsNone(a.merge(b))
        self.assertEqual(a.compute(), (12, 24))
        self.assertEqual(a.compute(), (12, 24))
        a.merge(a)
        self.assertEqual(a.compute(), (48, 96))

    def test_independent_source_and_receiver(self):
        a, b = Metric(), Metric()
        b.update([(0, 0, 4), (1, 1, 2)])
        a.merge(b)
        a.update([(0, 1, 3)])
        self.assertEqual(b.compute(), (16, 16))
        b.update([(1, 0, 7)])
        self.assertEqual(a.compute(), (28, 40))
        a.reset()
        self.assertEqual(b.compute(), (30, 44))

    def test_weight_zero_and_negative_scores(self):
        m = Metric()
        self.assertIsNone(m.update(iter([(-2, 1, 4), (0, 0, 0)])))
        self.assertIsNone(m.compute())
        m.update([(-1, 0, 1), (-3, 0, 2)])
        self.assertEqual(m.compute(), (16, 24))
        self.assertIsNone(m.reset())
        self.assertIsNone(m.compute())
        m.update([(0, 1, 6)])
        self.assertIsNone(m.compute())

    def test_no_precision_loss(self):
        m = Metric()
        big = 10**25
        m.update([(big + 1, 1, big), (big, 0, big + 1), (big, 1, 1)])
        self.assertEqual(m.compute(), ((2 * big + 1) * (big + 1),
                                      2 * (big + 1)**2))
