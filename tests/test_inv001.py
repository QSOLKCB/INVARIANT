import itertools
import math
import struct
import sys
import unittest
from unittest.mock import patch

from invariants import inv001 as ref


def bits(value):
    return struct.pack('>d', value)


class IdentityTests(unittest.TestCase):
    def test_binary64_identity(self):
        magnitudes = (0.0, -0.0, math.ulp(0.0), sys.float_info.min,
                      0.1, 1.0, 17.0, sys.float_info.max)
        scales = (0.0, -0.0, math.ulp(0.0), -1.0, 0.25, 1.0, 2.0)
        for sign, magnitude, scale in itertools.product((-1, 1), magnitudes, scales):
            with self.subTest(sign=sign, magnitude=magnitude, scale=scale):
                expected = bits(ref.baseline(sign, magnitude, scale))
                self.assertEqual(bits(ref.reweighted(sign, magnitude, 1.0, scale)), expected)
                self.assertEqual(bits(ref.candidate(sign, magnitude, 1.0, scale)), expected)

    def test_near_one_is_not_one(self):
        for rho in (math.nextafter(1.0, 0.0), 0.85, 0.7):
            self.assertNotEqual(bits(ref.baseline(1, 1.0)), bits(ref.reweighted(1, 1.0, rho)))
            self.assertEqual(bits(ref.candidate(1, 1.0, rho)), bits(ref.reweighted(1, 1.0, rho)))

    def test_branch_selection(self):
        with patch.object(ref, 'reweighted', wraps=ref.reweighted) as weighted:
            ref.candidate(1, 2.0, 1.0)
            weighted.assert_not_called()
            ref.candidate(1, 2.0, 0.85)
            weighted.assert_called_once_with(1, 2.0, 0.85, 1.0)

    def test_invalid_inputs(self):
        for args in ((True, 1.0, 1.0), (0, 1.0, 1.0), (1, -1.0, 1.0),
                     (1, 1, 1.0), (1, 1.0, True), (1, 1.0, 0.0),
                     (1, 1.0, math.nextafter(1.0, 2.0)), (1, 1.0, math.nan),
                     (1, math.inf, 1.0), (1, 1.0, 1.0, math.inf)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                ref.candidate(*args)


if __name__ == '__main__':
    unittest.main()
