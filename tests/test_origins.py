import itertools
import math
import struct
import unittest
import zlib

from invariants import inv002, inv003


class TraceTests(unittest.TestCase):
    def test_sign_bytes(self):
        row = (-1.0, -0.0, 0.0, math.ulp(0.0), -math.ulp(0.0))
        expected = struct.pack('5b', -1, 1, 1, 1, -1)
        self.assertEqual(inv002.sign_bytes(row), expected)
        self.assertEqual(inv002.signature(expected), zlib.crc32(expected))

    def test_asymmetric_windows(self):
        for n in range(7):
            trace = tuple((float(i % 3 - 1), float(1 - i % 2)) for i in range(n))
            for windows in itertools.product((1, 2, 7), repeat=5):
                with self.subTest(n=n, windows=windows):
                    raw, _ = inv002.observe(trace, windows)
                    cached, counts = inv002.observe(trace, windows, reuse=True)
                    self.assertEqual(raw, cached)
                    self.assertEqual(counts, (n, n))

    def test_work_count(self):
        trace = tuple((float(i), -1.0) for i in range(20))
        raw, uncached = inv002.observe(trace, (12,) * 5)
        cached, reused = inv002.observe(trace, (12,) * 5, reuse=True)
        self.assertEqual(raw, cached)
        self.assertEqual(uncached, (81, 24))
        self.assertEqual(reused, (20, 20))
        # Precomputing all rows is not universally a work reduction.
        self.assertGreater(inv002.observe(trace, (1,) * 5, reuse=True)[1][0],
                           inv002.observe(trace, (1,) * 5)[1][0])

    def test_reject_mutable_or_invalid(self):
        for trace in ([], ([1.0],), ((1,),), ((math.nan,),), ((1.0,), (1.0, 2.0)), ((),)):
            with self.assertRaises(ValueError):
                inv002.observe(trace, (1,) * 5, reuse=True)


class CacheTests(unittest.TestCase):
    trace = ((1.0, -1.0), (2.0, 0.0))
    energy = (1.0, 2.0)

    def test_reuse_and_isolation(self):
        c = inv003.Cache()
        expected = inv003.evaluate(self.trace, self.energy)
        first = c.evaluate(self.trace, self.energy)
        first['trace'][0][0] = 'corrupted'
        second = c.evaluate(self.trace, self.energy, ())
        self.assertEqual(second, expected)
        second['energy'].clear()
        self.assertEqual(c.evaluate(self.trace, self.energy), expected)
        self.assertEqual((c.hits, c.misses), (2, 1))

    def test_key_distinctions(self):
        key = inv003.key
        a = key(self.trace, self.energy, ((2,), (2,)), 12)
        for args in ((self.trace, self.energy, ((2.0,), (2.0,)), 12),
                     (self.trace, self.energy, ((2,), (2,)), 1),
                     (self.trace, (1.0, -0.0), ((2,), (2,)), 12),
                     (((1.0, -1.0), (2.0, -0.0)), self.energy, ((2,), (2,)), 12)):
            self.assertNotEqual(a, key(*args))
        self.assertNotEqual(key(self.trace, self.energy, ((2,), (2, 2)), 12),
                            key(self.trace, self.energy, ((2, 2), (2,)), 12))

    def test_validate_before_warm_lookup(self):
        c = inv003.Cache()
        c.evaluate(self.trace, self.energy)
        for args in ((self.trace, (1.0,), None, 12), (self.trace, self.energy, ((2,),), 12),
                     (((1.0,), (-1.0, 2.0, 0.0)), self.energy, None, 12),
                     (self.trace, self.energy, None, True)):
            with self.assertRaises(ValueError):
                c.evaluate(*args)
        self.assertEqual((c.hits, c.misses), (0, 1))

    def test_lru(self):
        c = inv003.Cache(2)
        for window in (1, 2, 1, 3, 2):
            self.assertEqual(c.evaluate(self.trace, self.energy, window=window),
                             inv003.evaluate(self.trace, self.energy, window=window))
        self.assertEqual((c.hits, c.misses), (1, 4))

    def test_flattening_counterexamples(self):
        # Independent model of the historical key's discarded information.
        def flattened(rows):
            return b''.join(struct.pack('>d', float(v)) for row in rows for v in row)
        self.assertEqual(flattened(((1, 2), (3, 4))), flattened(((1,), (2, 3, 4))))
        self.assertEqual(flattened(((2,), (2,))), flattened(((2.0,), (2.0,))))
        self.assertEqual(sum(v != 0 for v in (2,)), 1)
        self.assertEqual(math.hypot(2.0), 2.0)
        self.assertNotEqual(inv003.evaluate(self.trace, self.energy, ((2,), (2,))),
                            inv003.evaluate(self.trace, self.energy, ((2.0,), (2.0,))))
