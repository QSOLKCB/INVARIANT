import itertools
import unittest

from invariants.inv006 import full_trace, prefix_observe


class PrefixPreservationTests(unittest.TestCase):
    def test_exhaustive_chains(self):
        maps = tuple((a, b, 2, 3) for a, b in itertools.product(range(2), repeat=2))
        cases = 0
        for n in range(5):
            for chain in itertools.product(maps, repeat=n):
                for initial in range(4):
                    trace = full_trace(chain, initial)
                    for k, expected in enumerate(trace):
                        self.assertEqual(prefix_observe(chain, initial, k), (expected, k))
                        cases += 1
        self.assertEqual(cases, 6372)

    def test_empty_and_final(self):
        self.assertEqual(prefix_observe((), 3, 0), (3, 0))
        chain = ((1, 2, 3, 0),) * 64
        self.assertEqual(prefix_observe(chain, 0, 64), (0, 64))

    def test_suffix_can_change_final_answer(self):
        chain = ((1, 2, 3, 0), (0, 0, 0, 0))
        self.assertEqual(prefix_observe(chain, 0, 1), (1, 1))
        self.assertEqual(full_trace(chain, 0)[-1], 0)

    def test_validation_is_not_elided(self):
        for chain, state, depth in (((), True, 0), ((), 0, True), ((), 0, 1),
                                    (((0, 1, 2, 4),), 0, 0),
                                    (((0, 1, 2, False),), 0, 0),
                                    ([(0, 1, 2, 3)], 0, 0),
                                    (((0, 1, 2, 3),) * 65, 0, 0)):
            with self.assertRaises(ValueError):
                prefix_observe(chain, state, depth)
            if depth == 0 and type(state) is int:
                with self.assertRaises(ValueError):
                    full_trace(chain, state)
