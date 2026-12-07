import math
import struct
import unittest

from invariants import inv004 as m


class MirrorTests(unittest.TestCase):
    def test_exhaustive_balanced(self):
        count = 0
        for n in range(3, 64, 2):
            for t, (full, reduced) in enumerate(zip(m.full(n, 256), m.reduced(n, 256))):
                self.assertEqual(full, reduced, (n, t))
                p = m.probabilities(full)
                self.assertLessEqual(max(abs(x-y) for x, y in zip(p, reversed(p))), 2e-15)
                self.assertLessEqual(abs(sum(p)-1), 1e-12)
                count += 1
        self.assertEqual(count, 7967)

    def test_zero_coin(self):
        for n in range(3, 64, 2):
            for full, reduced in zip(m.full(n, 256, 'zero'), m.reduced(n, 256, 'zero')):
                self.assertEqual(full, reduced)
        p = m.probabilities(tuple(m.full(7, 3, 'zero'))[-1])
        self.assertNotEqual(p, p[::-1])

    def test_exact_generalized_coins(self):
        for n in (3, 5, 9, 63):
            for a, b in ((1, 1), (3, 4), (4, -3), (1, 0), (0, 1), (-2, -3)):
                for t, state in enumerate(m.integer_states(n, 32, a, b)):
                    p = (-1)**t
                    for x, (r, i, s, j) in enumerate(state):
                        rr, _, ss, _ = state[n-1-x]
                        self.assertEqual((i, j), (-p*ss, p*rr))
                    self.assertEqual(sum(v*v for row in state for v in row),
                                     2*(a*a+b*b)**t)

    def test_signed_zero_boundary(self):
        f = next(m.full(3, 0))
        r = next(m.reduced(3, 0))
        self.assertEqual(f, r)
        self.assertNotEqual(struct.pack('>12d', *(v for row in f for v in row)),
                            struct.pack('>12d', *(v for row in r for v in row)))
        self.assertNotEqual(math.atan2(-0.0, -1.0), math.atan2(0.0, -1.0))

    def test_invalid_domains(self):
        for n, t, initial in ((2, 1, 'balanced'), (4, 1, 'balanced'), (65, 1, 'balanced'),
                              (3, 257, 'balanced'), (3, -1, 'zero'), (3, True, 'zero'),
                              (3, 1, 'other'), (3.0, 1, 'zero')):
            for fn in (m.full, m.reduced):
                with self.assertRaises(ValueError):
                    list(fn(n, t, initial))

    def test_wrong_parity_and_center(self):
        state = tuple(m.full(7, 1))[-1]
        self.assertTrue(any(row[1] != -state[6-x][2] for x, row in enumerate(state)))
        self.assertTrue(any(row[1] != state[-x % 7][2] for x, row in enumerate(state)))


if __name__ == '__main__':
    unittest.main()
