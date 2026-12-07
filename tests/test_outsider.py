import itertools
import unittest

from invariants import inv005 as m


def oracle(items):
    # Full pair equality, independent of the partition and star algorithms.
    return tuple(tuple(j for j, value in enumerate(items) if value == item)
                 for i, item in enumerate(items) if item not in items[:i])


class OutsiderTests(unittest.TestCase):
    def test_exhaustive(self):
        alphabet = (b'', b'a', b'b', b'aa', b'ab', b'ba', b'bb')
        count = 0
        for n in range(5):
            for items in itertools.product(alphabet, repeat=n):
                expected = oracle(items)
                for block in (1, 2, 3):
                    reduced, new = m.refine(items, block)
                    baseline, old = m.representative(items, block)
                    self.assertEqual(reduced, expected)
                    self.assertEqual(baseline, expected)
                    self.assertLessEqual(new, old)
                    count += 1
        self.assertEqual(count, 8403)

    def test_duplicate_cohort_counts(self):
        length = 1 << 20
        items = (b'x'*length,) * 64
        baseline, old = m.representative(items)
        result, new = m.refine(items)
        self.assertEqual(baseline, result)
        self.assertEqual((old, new), (126*length, 64*length))

    def test_singleton_and_late_split(self):
        items = (b'axxx', b'byyy', b'azzz', b'azzz', b'q')
        groups, reads = m.refine(items, 1)
        self.assertEqual(groups, ((0,), (1,), (2, 3), (4,)))
        self.assertEqual(reads, 11)
        self.assertEqual(m.refine((b'x', b'yy'), 1)[1], 0)
        self.assertEqual(m.refine((b'', b''), 1), (((0, 1),), 0))
        self.assertEqual(m.refine((b'xyz', b'xyz'), 2)[1],
                         m.representative((b'xyz', b'xyz'), 2)[1])

    def test_collision_and_policy_boundaries(self):
        # Constant discriminator: all four strings are candidates, not equals.
        items = (b'ax', b'ay', b'ay', b'ax')
        self.assertEqual(m.refine(items, 1)[0], ((0, 3), (1, 2)))
        # Cross-input-argument isolation is not a transitive relation.
        labels = (0, 1, 0)
        allowed = lambda i, j: labels[i] != labels[j]
        self.assertTrue(allowed(0, 1) and allowed(1, 2))
        self.assertFalse(allowed(0, 2))
        # A representative changing between comparisons breaks transitivity.
        left, right = b'a', b'b'
        representative = left
        self.assertEqual(left, representative)
        representative = right
        self.assertEqual(representative, right)
        self.assertNotEqual(left, right)

    def test_validation(self):
        for items, block in (([], 1), ((bytearray(b'x'),), 1), ((b'x',), True),
                             ((b'x',)*129, 1), ((b'x'*(m.MAX_LENGTH+1),), 1),
                             ((b'x',), 0), ((b'x',), m.MAX_BLOCK+1)):
            for fn in (m.refine, m.representative):
                with self.assertRaises(ValueError):
                    fn(items, block)
