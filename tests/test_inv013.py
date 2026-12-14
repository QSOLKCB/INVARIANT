from itertools import product
import unittest

from invariants.inv013 import trace


class InputEquivalenceTests(unittest.TestCase):
    def test_exhaustive_tables_and_histories(self):
        count = 0
        for table in product(range(2), repeat=8):
            edges = dict(zip(product(range(2), repeat=3), table, strict=True))
            for initial in range(2):
                for history in product(tuple(product(range(2), repeat=2)), repeat=2):
                    # Independent oracle enumerates all candidate paths.
                    expected = [p for p in product(range(2), repeat=3)
                                if p[0] == initial and all(
                                    edges[p[i], *pair] == p[i+1]
                                    for i, pair in enumerate(history))]
                    a = tuple(history)
                    b = tuple((c, o) for c, o in history)
                    self.assertEqual([trace(table, initial, a)], expected)
                    self.assertEqual(trace(table, initial, a), trace(table, initial, b))
                    count += 1
        self.assertEqual(count, 8192)

    def test_sampling_counterexample(self):
        # Pulse occupies [1,2) in units of 1/240 s. Samples at 1 vs 2.
        fast = int(1 <= 1 < 2)
        slow = int(1 <= 2 < 2)
        table = tuple(c for s, c, o in product(range(2), repeat=3))
        self.assertNotEqual(trace(table, 0, ((fast, 0),)),
                            trace(table, 0, ((slow, 0),)))

    def test_other_input_and_rules_matter(self):
        table = tuple(o for s, c, o in product(range(2), repeat=3))
        self.assertNotEqual(trace(table, 0, ((0, 0),)), trace(table, 0, ((0, 1),)))
        self.assertNotEqual(trace(table, 0, ((0, 0),)), trace((1,)*8, 0, ((0, 0),)))
        self.assertNotEqual(trace(table, 0, ()), trace(table, 1, ()))

    def test_invalid_domain(self):
        for args in [((0,)*7, 0, ()), ((0,)*8, True, ()),
                     ((0,)*8, 0, ((0, 2),)), ((0,)*8, 0, [(0, 0)])]:
            with self.assertRaises(ValueError):
                trace(*args)
