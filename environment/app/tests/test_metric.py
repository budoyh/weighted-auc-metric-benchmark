import unittest

from metric import Metric


class Smoke(unittest.TestCase):
    def test_empty(self):
        self.assertIsNone(Metric().compute())
