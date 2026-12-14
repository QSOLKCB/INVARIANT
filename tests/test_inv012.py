"""Independent finite oracle: enumerate outcomes satisfying endpoint deltas."""
from itertools import product
import unittest

from invariants.inv012 import transfer


class CommodityTransferTests(unittest.TestCase):
    def test_finite_oracle(self):
        count = 0
        for a, b, q in product(range(9), repeat=3):
            before = (a, b, 7)
            if q > a:
                with self.assertRaises(ValueError):
                    transfer(before, 0, 1, q)
                continue
            candidates = [(x, a + b - x, 7) for x in range(a + b + 1)
                          if a - x == q]
            self.assertEqual([transfer(before, 0, 1, q)], candidates)
            self.assertEqual(before, (a, b, 7))
            count += 1
        self.assertEqual(count, 405)

    def test_transit_refinement(self):
        for a, b in product(range(9), repeat=2):
            for q in range(a + 1):
                before = (a, b, 0)
                departed = transfer(before, 0, 2, q)
                self.assertEqual(sum(departed), sum(before))
                self.assertEqual(departed[1:], (b, q))
                for delivered in range(q + 1):
                    partial = transfer(departed, 2, 1, delivered)
                    self.assertEqual(sum(partial), sum(before))
                    self.assertEqual(partial[2], q - delivered)
                    arrived = transfer(partial, 2, 1, q - delivered)
                    self.assertEqual(arrived, transfer(before, 0, 1, q))

    def test_large_exact_integers_and_example(self):
        self.assertEqual(transfer((1000, 200), 0, 1, 500), (500, 700))
        self.assertEqual(transfer((2**100, 2**100), 1, 0, 1),
                         (2**100 + 1, 2**100 - 1))
        self.assertEqual(transfer((0, 0), 0, 1, 0), (0, 0))

    def test_invalid_inputs(self):
        for args in [((1, 2), 0, 0, 1), ((1, 2), -1, 0, 1),
                     ((1, 2), 0, 2, 1), ((1, 2), 0, 1, -1),
                     ((1, 2), 0, 1, 2), ((1, -2), 0, 1, 0)]:
            with self.assertRaises(ValueError):
                transfer(*args)
        for args in [((True, 2), 0, 1, 1), ((1, 2), False, 1, 1),
                     ((1, 2), 0, 1, 1.0), ([1, 2], 0, 1, 1)]:
            with self.assertRaises(TypeError):
                transfer(*args)

    def test_conservation_alone_is_insufficient(self):
        before = (1000, 200)
        once = transfer(before, 0, 1, 500)
        twice = transfer(once, 0, 1, 500)
        self.assertEqual(sum(before), sum(once))
        self.assertEqual(sum(once), sum(twice))
        self.assertNotEqual(once, twice)  # no idempotency guarantee
        self.assertEqual(sum((900, 300)), sum(once))
        self.assertNotEqual((900, 300), once)  # wrong quantity also conserves
