from itertools import product
import unittest

from invariants.inv015 import settle


class SingleHitTests(unittest.TestCase):
    def test_all_short_histories_against_first_occurrence_oracle(self):
        alphabet = tuple(product(range(2), range(2), (False, True)))
        count = 0
        for length in range(6):
            for history in product(alphabet, repeat=length):
                seen = frozenset()
                admitted = []
                for j, (a, e, ok) in enumerate(history):
                    old = seen
                    seen, accepted = settle(seen, a, e, ok)
                    expected = ok and not any(
                        pa == a and pe == e and pok
                        for pa, pe, pok in history[:j])
                    self.assertEqual(accepted, expected)
                    self.assertTrue(old <= seen)
                    self.assertEqual(len(seen) - len(old), int(accepted))
                    if accepted:
                        admitted.append((a, e))
                self.assertEqual(len(admitted), len(set(admitted)))
                self.assertEqual(seen, frozenset(admitted))
                count += 1
        self.assertEqual(count, 37449)

    def test_rejection_does_not_consume_future_eligibility(self):
        empty = frozenset()
        state, ok = settle(empty, 0, 0, False)
        self.assertIs(state, empty)
        self.assertFalse(ok)
        state, ok = settle(state, 0, 0, True)
        self.assertTrue(ok)
        self.assertEqual(settle(state, 0, 0, True), (state, False))

    def test_distinct_attacks_and_targets_are_independent(self):
        seen = frozenset()
        for a, e in ((0, 0), (0, 1), (1, 0), (2**100, 2**100)):
            seen, ok = settle(seen, a, e, True)
            self.assertTrue(ok)
        self.assertEqual(len(seen), 4)

    def test_invalid_domain(self):
        for state, a, e, ok in ((set(), 0, 0, True),
                                (frozenset({(0,)}), 0, 0, True),
                                (frozenset({(True, 0)}), 0, 0, True),
                                (frozenset(), True, 0, True),
                                (frozenset(), 0, -1, True),
                                (frozenset(), 0, 0, 1)):
            with self.assertRaises(ValueError):
                settle(state, a, e, ok)

    def test_counterexamples_to_stronger_claims(self):
        empty = frozenset()
        state, first = settle(empty, 0, 0, True)
        # Two workers using the same old snapshot can both admit the pair.
        other, second = settle(empty, 0, 0, True)
        self.assertTrue(first and second)
        self.assertEqual(state, other)
        # Dropping history while the attack remains live permits duplication.
        self.assertTrue(settle(empty, 0, 0, True)[1])
        # Stable identity is required: recycled IDs suppress legitimate hits.
        self.assertFalse(settle(state, 0, 0, True)[1])
        # At-most-once does not imply at-least-once or correct damage.
        self.assertFalse(settle(empty, 0, 0, False)[1])
        self.assertEqual(len(state), 1)
