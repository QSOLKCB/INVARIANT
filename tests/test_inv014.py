from fractions import Fraction as Q
from itertools import product
import unittest

from invariants.inv014 import transform

I = ((1,0,0),(0,1,0),(0,0,1))
R = ((0,-1,0),(1,0,0),(0,0,1))
P = ((Q(3,5),-Q(4,5),0),(Q(4,5),Q(3,5),0),(0,0,1))
Z = (0,0,0)


class FrameEquivalenceTests(unittest.TestCase):
    def test_round_trip_and_forward_oracle(self):
        count = 0
        for r, o, u, t, p, v in product(
                (I,R,P), (Z,(7,-9,2)), (Z,(2,3,-1)), (-2,0,Q(1,3)),
                tuple(product(range(-1,2), repeat=3)), (Z,(1,-2,3))):
            result = transform(r,o,u,t,p,v)
            # Independent forward construction by column/basis expansion.
            expected = []
            for x, b, d in ((p,o,u),(v,u,Z)):
                expected.append(tuple(b[i]+t*d[i]+sum(x[j]*r[i][j] for j in range(3))
                                      for i in range(3)))
            self.assertEqual(result, tuple(expected))
            self.assertEqual(transform(r,o,u,t,*result,inverse=True), (p,v))
            count += 1
        self.assertEqual(count, 1944)

    def test_constant_velocity_commutes(self):
        for r, t, dt in product((I,R,P), (-2,0,Q(1,3)), (0,Q(1,7),3)):
            o,u,p,v = (2,3,4),(1,-2,3),(8,5,-1),(4,0,-2)
            advance = lambda a,b: tuple(x+dt*y for x,y in zip(a,b,strict=True))
            q,w = transform(r,o,u,t,p,v)
            self.assertEqual(transform(r,o,u,t+dt,advance(p,v),v), (advance(q,w),w))

    def test_counterexamples(self):
        # Missing frame drift, wrong paired transform, and float cancellation.
        self.assertEqual(transform(I,Z,(1,0,0),0,Z,Z)[1], (1,0,0))
        self.assertNotEqual(transform(I,Z,Z,0,(1,0,0),Z), transform(R,Z,Z,0,(1,0,0),Z))
        self.assertEqual((float(1)+2**53)-2**53, 0.0)
        self.assertNotEqual((float(1)+2**53)-2**53, 1.0)

    def test_invalid_domain(self):
        for r in (((1,0,0),(0,1,0),(0,0,-1)), ((2,0,0),(0,1,0),(0,0,1))):
            with self.assertRaises(ValueError):
                transform(r,Z,Z,0,Z,Z)
        for t in (float('inf'),float('nan'),0.0,True):
            with self.assertRaises(ValueError):
                transform(I,Z,Z,t,Z,Z)
