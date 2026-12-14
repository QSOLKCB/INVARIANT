from fractions import Fraction as Q
from itertools import product
import unittest

from invariants.inv016 import transform

I = ((1,0,0),(0,1,0),(0,0,1))
R = ((0,-1,0),(1,0,0),(0,0,1))
P = ((Q(3,5),-Q(4,5),0),(Q(4,5),Q(3,5),0),(0,0,1))
Z = (0,0,0)


class MovingFrameTests(unittest.TestCase):
    def test_forward_oracle_and_inverse(self):
        count = 0
        for r,o,u,w,p,v in product((I,R,P), (Z,(7,-9,2)), (Z,(2,3,-1)),
                (Z,(0,0,2),(Q(1,3),-2,1)), product(range(-1,2), repeat=3),
                (Z,(1,-2,3))):
            x,y,z = (sum(p[j]*r[i][j] for j in range(3)) for i in range(3))
            a,b,c = w
            expected = (tuple(o[i]+q for i,q in enumerate((x,y,z))),
                        tuple(u[i]+sum(v[j]*r[i][j] for j in range(3))+q
                              for i,q in enumerate((b*z-c*y,c*x-a*z,a*y-b*x))))
            actual = transform(r,o,u,w,p,v)
            self.assertEqual(actual, expected)
            self.assertEqual(transform(r,o,u,w,*actual,inverse=True), (p,v))
            count += 1
        self.assertEqual(count, 1944)

    def test_analytic_path_derivative(self):
        # Rational circle parameter t, angle 2 atan(t). Differentiate the
        # expanded world-coordinate quotients directly, without a cross product.
        count = 0
        for axis,t,k in product(range(3), map(Q,(-2,-1,0,1,2)), (0,1,2)):
            i,j = (axis+1)%3,(axis+2)%3
            d = 1+t*t
            rows = [list(row) for row in I]
            rows[i][i]=rows[j][j]=(1-t*t)/d
            rows[i][j]=-2*t/d
            rows[j][i]=2*t/d
            r = tuple(map(tuple, rows))
            o=(t*t,2*t,3*t+1); u=(2*t,2,3)
            p=[Q(k+1)]*3; v=[Q(0)]*3
            p[i]=t*t+k; p[j]=2*t+1; v[i]=2*t; v[j]=2
            w=[Q(0)]*3; w[axis]=2/d
            n=(1-t*t)*p[i]-2*t*p[j]
            m=2*t*p[i]+(1-t*t)*p[j]
            nd=-2*t*p[i]+(1-t*t)*v[i]-2*p[j]-2*t*v[j]
            md=2*p[i]+2*t*v[i]-2*t*p[j]+(1-t*t)*v[j]
            q=list(o); speed=list(u)
            q[i]+=n/d; q[j]+=m/d; q[axis]+=p[axis]
            speed[i]+=(nd*d-n*2*t)/(d*d); speed[j]+=(md*d-m*2*t)/(d*d)
            self.assertEqual(transform(r,o,u,tuple(w),tuple(p),tuple(v)), (tuple(q),tuple(speed)))
            count += 1
        self.assertEqual(count,45)

    def test_stationary_local_and_inverse_counterexamples(self):
        p,v=transform(I,Z,(5,0,0),(0,0,2),(3,0,0),Z)
        self.assertEqual((p,v), ((3,0,0),(5,6,0)))
        self.assertNotEqual(v,(5,0,0))  # omitting rotation
        self.assertNotEqual(transform(I,Z,(5,0,0),Z,p,v,inverse=True)[1], Z)
        self.assertEqual(transform(I,Z,(5,0,0),(0,0,2),p,v,inverse=True)[1], Z)
        self.assertEqual(transform(I,Z,Z,(0,0,2),(0,0,3),Z)[1],Z)
        self.assertNotEqual(transform(R,Z,Z,(1,0,0),(1,0,0),Z)[1], Z)

    def test_invalid_domain(self):
        for r in (((1,0,0),(0,1,0),(0,0,-1)), ((2,0,0),(0,1,0),(0,0,1))):
            with self.assertRaises(ValueError):
                transform(r,Z,Z,Z,Z,Z)
        for w in ((0,0,float('nan')),(0,0,1.0),(0,0,True),(0,0)):
            with self.assertRaises(ValueError):
                transform(I,Z,Z,w,Z,Z)
        with self.assertRaises(ValueError):
            transform(I,Z,Z,Z,Z,Z,inverse=1)
