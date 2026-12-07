import itertools
import json
from pathlib import Path
import subprocess
import sys
import unittest

from hunter import core


def finite(t, obs, maps, target):
    return dict(schema='invariant.hunt.v1', kind='finite', next=t,
                observations=obs, maps=maps, target=target)


def results(spec):
    return {r['hypothesis']: r for r in core.hunt(spec)['results']}


class HunterTests(unittest.TestCase):
    def test_exhaustive_finite_oracle(self):
        n = 3
        states = range(n)
        count = 0
        for t in itertools.product(states, repeat=n):
            for values in itertools.product((0, 1), repeat=n):
                for target in itertools.product((0, 1), repeat=n):
                    mapping = [2, 1, 0]
                    r = results(finite(list(t), {'v': list(values), 'y': list(target)},
                                       {'r': mapping}, 'y'))
                    expected = {
                        'conserved:v': all(values[i] == values[t[i]] for i in states),
                        'sufficient_key:v': all(values[i] != values[j] or target[i] == target[j]
                                                for i in states for j in states),
                        'necessary_discriminator:v': all(target[i] != target[j] or values[i] == values[j]
                                                         for i in states for j in states),
                        'commutes:r': all(t[mapping[i]] == mapping[t[i]] for i in states),
                        'invariant:r:v': all(values[mapping[i]] == values[i] for i in states),
                        'anti_invariant:r:v': all(values[mapping[i]] == -values[i] for i in states),
                    }
                    for name, holds in expected.items():
                        self.assertEqual(r[name]['status'] == 'holds_on_domain', holds)
                        witness = r[name]['counterexample']
                        self.assertEqual(witness is None, holds)
                        if witness is not None:
                            self.assertNotEqual(witness['left'], witness['right'])
                    count += 1
        self.assertEqual(count, 1728)

    def test_matrix_oracle(self):
        j = [[0, -1], [1, 0]]
        for a, b, c, d in itertools.product((-1, 0, 1), repeat=4):
            spec = dict(schema='invariant.hunt.v1', kind='matrices',
                        operators={'a': [[a, b], [c, d]], 'j': j})
            r = results(spec)
            self.assertEqual(r['commutes:a:j']['status'] == 'holds_on_domain', a == d and b == -c)
            self.assertEqual(r['anticommutes:a:j']['status'] == 'holds_on_domain', a == -d and b == c)
            self.assertEqual(r['commutes:a:j']['checks'], 4)

    def test_key_witness_and_vacuity(self):
        r = results(finite([1, 0, 2], {'id': [0, 1, 2], 'key': [4, 4, 5],
                                        'target': [1, 2, 2]}, {}, 'target'))
        self.assertEqual(r['sufficient_key:key']['counterexample'],
                         {'location': [0, 1], 'left': 1, 'right': 2})
        self.assertEqual(r['sufficient_key:id']['checks'], 0)
        self.assertEqual(r['sufficient_key:id']['singleton_keys'], 3)
        self.assertEqual(r['necessary_discriminator:key']['counterexample']['location'], [1, 2])

    def test_receipt_replay_and_tampering(self):
        spec = finite([1, 0], {'x': [3, -3]}, {'swap': [1, 0]}, 'x')
        receipt = core.hunt(spec)
        reordered = dict(reversed(list(spec.items())))
        self.assertEqual(core.canonical(receipt), core.canonical(core.hunt(reordered)))
        self.assertTrue(core.verify(receipt))
        spec['observations']['x'][0] = 9
        self.assertTrue(core.verify(receipt))
        receipt['results'][0]['status'] = 'holds_on_domain'
        payload = {k: v for k, v in receipt.items() if k != 'receipt_sha256'}
        receipt['receipt_sha256'] = core.digest(payload)
        self.assertFalse(core.verify(receipt))

    def test_admission(self):
        bad = [finite([], {'x': []}, {}, 'x'), finite([True], {'x': [0]}, {}, 'x'),
               finite([0], {'x': [False]}, {}, 'x'), finite([0], {'x': [0]}, {}, 'z'),
               finite([0, 1], {'x': [0, 1]}, {'bad': [0, 0]}, 'x'),
               finite([0], {'x': [core.MAX_INTEGER+1]}, {}, 'x'),
               finite([0]*257, {'x': [0]*257}, {}, 'x'),
               finite([0], {'x': [0]}, {'bad-name': [0]}, 'x'),
               dict(schema='invariant.hunt.v1', kind='matrices', operators={'a': [[1]], 'b': [[1, 2]]})]
        for spec in bad:
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                core.hunt(spec)
        for raw in (b'{"x":1,"x":2}', b'{"x":1.0}', b'{"x":NaN}', b'\xff',
                    b' '* (core.MAX_BYTES+1), b'['*2000):
            with self.assertRaises(ValueError):
                core.load(raw)

    def test_maximum_finite_budget(self):
        n = core.MAX_STATES
        obs = {f'x{i}': [0]*n for i in range(core.MAX_NAMES)}
        maps = {f'm{i}': list(range(n)) for i in range(core.MAX_NAMES)}
        receipt = core.hunt(finite(list(range(n)), obs, maps, 'x0'))
        self.assertEqual(receipt['hypotheses'], 576)
        self.assertEqual(receipt['checks'], 147424)
        self.assertLess(len(core.canonical(receipt)), core.MAX_BYTES)
        self.assertTrue(core.verify(receipt))

    def test_cli(self):
        for path in ('examples/hunt-finite.json', 'examples/hunt-matrices.json'):
            spec = json.loads(Path(path).read_text())
            run = subprocess.run([sys.executable, '-m', 'hunter', 'hunt', path],
                                 capture_output=True, check=True)
            self.assertEqual(json.loads(run.stdout), core.hunt(spec))
            check = subprocess.run([sys.executable, '-m', 'hunter', 'verify', '-'],
                                   input=run.stdout, capture_output=True, check=True)
            self.assertEqual(check.stdout, b'HUNT_RECEIPT_VERIFIED\n')
        invalid = subprocess.run([sys.executable, '-m', 'hunter', 'hunt', '-'],
                                 input=b'{}', capture_output=True)
        self.assertEqual(invalid.returncode, 2)
        self.assertEqual(invalid.stdout, b'')
