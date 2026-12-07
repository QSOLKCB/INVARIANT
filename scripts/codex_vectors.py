"""Independent Python side of the fixed cross-language workload."""
import hashlib
import itertools
import json
import math
import struct
import sys

from invariants import inv001, inv002, inv003, inv004, inv005


def bits(v):
    return struct.pack('>d', v).hex()


def normalize(v):
    if isinstance(v, bytes):
        return list(v)
    if isinstance(v, (list, tuple)):
        return [normalize(x) for x in v]
    if isinstance(v, dict):
        return {k: normalize(x) for k, x in v.items()}
    return v


def workload():
    output = {}

    def family(name, rows):
        h = hashlib.sha256()
        count = 0
        for row in rows:
            h.update(json.dumps(normalize(row), separators=(',', ':'), ensure_ascii=True).encode() + b'\n')
            count += 1
        output[name] = dict(cases=count, sha256=h.hexdigest())

    def scalar():
        for sign, m, s in itertools.product(
                (-1, 1), (0., -0., math.ulp(0.), sys.float_info.min, .1, 1., 17., sys.float_info.max),
                (0., -0., math.ulp(0.), -1., .25, 1., 2.)):
            yield [bits(inv001.baseline(sign,m,s)), bits(inv001.reweighted(sign,m,1.,s)),
                   bits(inv001.candidate(sign,m,1.,s))]
        for rho in (math.nextafter(1.,0.), .85, .7):
            yield [bits(inv001.baseline(1,1.)), bits(inv001.reweighted(1,1.,rho)),
                   bits(inv001.candidate(1,1.,rho))]

    def traces():
        for n in range(7):
            t = tuple((float(i%3-1),float(1-i%2)) for i in range(n))
            for w in itertools.product((1,2,7),repeat=5):
                yield [inv002.observe(t,w),inv002.observe(t,w,reuse=True)]
        t=tuple((float(i),-1.) for i in range(20))
        for w in (12,1):
            yield [inv002.observe(t,(w,)*5),inv002.observe(t,(w,)*5,reuse=True)]

    def caches():
        t=((1.,-1.),(2.,0.));e=(1.,2.);c=inv003.Cache(2)
        cases=[(t,e,None,12),(t,e,(),12),(t,e,((2,),(2,)),12),
               (t,e,((2.,),(2.,)),12),(t,e,((2,),(2,2)),12),
               (t,e,((2,2),(2,)),12),(((1.,-1.),(2.,-0.)),e,None,12),
               (t,(1.,-0.),None,12)]
        cases.extend((t,e,None,w) for w in (1,2,1,3,2))
        for tr,en,cv,w in cases:
            value=c.evaluate(tr,en,cv,w)
            for row in value['corrections']:
                if row[0]=='int':
                    row[1]=list(map(str,row[1]))
            yield [value,c.hits,c.misses]
            value['trace'].clear()

    def floats():
        for initial in ('balanced','zero'):
            for n in range(3,64,2):
                for f,r in zip(inv004.full(n,256,initial),inv004.reduced(n,256,initial),strict=True):
                    yield [[[bits(v) for v in row] for row in s] for s in (f,r)]

    def integers():
        for n in (3,5,9,63):
            for a,b in ((1,1),(3,4),(4,-3),(1,0),(0,1),(-2,-3)):
                for s in inv004.integer_states(n,32,a,b):
                    yield [[str(v) for v in row] for row in s]

    def prefixes():
        for n in range(5):
            for items in itertools.product((b'',b'a',b'b',b'aa',b'ab',b'ba',b'bb'),repeat=n):
                for block in (1,2,3):
                    yield [inv005.representative(items,block),inv005.refine(items,block)]
        items=(b'x'*(1<<20),)*64
        yield [inv005.representative(items),inv005.refine(items)]

    for name,rows in (('INV-001',scalar()),('INV-002',traces()),('INV-003',caches()),
                      ('INV-004-float',floats()),('INV-004-int',integers()),('INV-005',prefixes())):
        family(name,rows)
    return output


if __name__ == '__main__':
    print(json.dumps(workload(),separators=(',',':')))
