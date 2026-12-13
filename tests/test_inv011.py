"""Independent finite oracles use integer products and primitive gap words."""
from fractions import Fraction as F
from itertools import combinations, product
from math import gcd
import unittest

from invariants.inv011 import compose, coordinates, ratio, reconstruct, transform, witness


def primitive(times):
    gaps = [b - a for a, b in zip(times, times[1:])]
    return tuple(d // gcd(*gaps) for d in gaps)


class TemporalRatioTests(unittest.TestCase):
    def test_integer_oracle_all_triples_and_maps(self):
        # Offsets and scales in thirds. Use integer numerators for the oracle.
        count = 0
        for i, j, k in product(range(-3, 4), repeat=3):
            if i == k:
                with self.assertRaises(ValueError):
                    ratio(i, j, k)
                continue
            before = ratio(i, j, k)
            self.assertEqual(before.numerator * (k - i), before.denominator * (j - i))
            for a, b in product(range(1, 6), range(-2, 3)):
                mapped = [F(a * t + b, 3) for t in (i, j, k)]
                self.assertEqual(ratio(*mapped), before)
                count += 1
        self.assertEqual(count, 7350)

    def test_all_sequence_pairs_against_gap_words(self):
        rows = [t for n in range(2, 8) for t in combinations(range(-3, 4), n)]
        self.assertEqual(len(rows), 120)
        for x, y in product(rows, repeat=2):
            same = primitive(x) == primitive(y)
            self.assertEqual(coordinates(x) == coordinates(y), same, (x, y))
            params = witness(x, y)
            self.assertEqual(params is not None, same, (x, y))
            if same:
                a, b = params
                self.assertGreater(a, 0)
                self.assertEqual(tuple(a * i + b for i in x), y)
                self.assertEqual(reconstruct(coordinates(x), y[0], y[-1]), y)

    def test_order_and_composition(self):
        times = (-7, F(1, 13), 1, 2**80)
        maps = list(product([F(2, 7), 1, 5], [-11, 0, F(1, 3)]))
        for f, g in product(maps, repeat=2):
            out = transform(transform(times, *f), *g)
            self.assertEqual(out, transform(times, *compose(f, g)))
            self.assertTrue(all(a < b for a, b in zip(out, out[1:])))
            self.assertEqual(coordinates(out), coordinates(times))
            self.assertEqual(witness(times, out), compose(f, g))
        self.assertNotEqual(compose((2, 1), (1, 3)), compose((1, 3), (2, 1)))

    def test_falsifiers(self):
        source = (0, 2, 5, 9)
        for case, target in {
            "local tempo": (0, 2, 6, 10),
            "missing": (0, 5, 9),
            "insertion": (0, 2, 4, 5, 9),
            "floor half": tuple(t // 2 for t in source),
            "wrong middle onset": (0, 3, 5, 9),
        }.items():
            self.assertIsNone(witness(source, target), case)
        self.assertEqual(ratio(0, 2, 5), ratio(0, -2, -5))
        with self.assertRaises(ValueError):
            witness(source, (0, -2, -5, -9))
        # Deletion at opposite ends can hide a mismatch under index pairing.
        self.assertEqual(witness((0, 1, 2), (1, 2, 3)), (1, 1))
        self.assertIsNone(witness((0, 1, 2**80), (0, 1, 2**80 + 1)))

    def test_reject_out_of_domain(self):
        for x in ([], [3], [0, 0], [0, 2, 1]):
            with self.assertRaises(ValueError):
                coordinates(x)
        for x in (True, 1.0, "1", None):
            for fn, args in [(ratio, (0, x, 2)), (transform, ((1, 2), x, 0)),
                             (coordinates, ((0, x),)), (compose, ((1, 0), (2, x)))]:
                with self.assertRaises(TypeError):
                    fn(*args)
        for s in (-1, 0):
            with self.assertRaises(ValueError):
                transform((0, 1), s, 0)
            with self.assertRaises(ValueError):
                reconstruct((0, 1), 0, s)
        with self.assertRaises(ValueError):
            reconstruct((0, 2), 1, 2)
