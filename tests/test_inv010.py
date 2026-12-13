import hashlib
import itertools
import subprocess
import sys
import unittest

from invariants.inv010 import isolate, require_exact


class EvidenceIsolationTests(unittest.TestCase):
    def test_finite_projection_oracle(self):
        alphabet = tuple(itertools.product(('evidence', 'diagnostic'),
                                           (b'', b'A', b'\x00\xff')))
        for length in range(5):
            for events in itertools.product(alphabet, repeat=length):
                expected = tuple(bytes(byte for channel, payload in events
                                       if channel == target for byte in payload)
                                 for target in ('evidence', 'diagnostic'))
                self.assertEqual(isolate(events), expected)

    def test_diagnostic_insertion_preserves_evidence(self):
        events = (('evidence', b'first'), ('evidence', b'\x00'),
                  ('evidence', b'last\n'))
        expected = b'first\x00last\n'
        for position in range(len(events) + 1):
            for noise in (b'', b'./\n../\n', b'\x1b[31mnoise\x1b[0m\n',
                          b'0' * 64 + b'  plausible.txt\n'):
                changed = events[:position] + (('diagnostic', noise),) + events[position:]
                evidence, diagnostics = isolate(changed)
                self.assertEqual(require_exact(expected, evidence), expected)
                self.assertEqual(diagnostics, noise)
                self.assertEqual(hashlib.sha256(evidence).digest(),
                                 hashlib.sha256(expected).digest())

    def test_no_cleanup_or_digest_only_admission(self):
        evidence = b'0' * 64 + b'  file.txt\n'
        for observed in (b'./\n' + evidence, evidence + b'\n',
                         evidence.replace(b'\n', b'\r\n'), evidence[:-1],
                         b'1' * 64 + b'  plausible.txt\n' + evidence):
            with self.assertRaises(ValueError):
                require_exact(evidence, observed)
        self.assertEqual(require_exact(b'', b''), b'')
        self.assertEqual(require_exact(evidence, evidence), evidence)

    def test_evidence_order_and_multiplicity(self):
        original = (('evidence', b'A'), ('evidence', b'B'))
        for changed in (original[::-1], original[:1], original + original[:1]):
            with self.assertRaises(ValueError):
                require_exact(isolate(original)[0], isolate(changed)[0])
        # Same bytes can have different event boundaries; no trace identity claim.
        self.assertEqual(isolate(original)[0], isolate((('evidence', b'AB'),))[0])
        # Mislabelled noise is evidence to this model and is not silently removed.
        self.assertEqual(isolate((('evidence', b'./\n'),))[0], b'./\n')

    def test_real_process_separate_vs_merged_channels(self):
        code = ('import os; os.write(2, b"./\\n../\\n"); '
                'os.write(1, b"canonical\\x00bytes\\n")')
        command = [sys.executable, '-I', '-c', code]
        isolated = subprocess.run(command, capture_output=True, check=True)
        merged = subprocess.run(command, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, check=True)
        expected = b'canonical\x00bytes\n'
        self.assertEqual(isolated.stdout, expected)
        self.assertEqual(isolated.stderr, b'./\n../\n')
        self.assertEqual(merged.stdout, isolated.stderr + expected)
        with self.assertRaises(ValueError):
            require_exact(expected, merged.stdout)

    def test_invalid_events_and_bytes(self):
        for value in ([], (('unknown', b'x'),), (('evidence', 'x'),),
                      (('diagnostic', bytearray(b'x')),), (('evidence',),),
                      (['evidence', b'x'],), ((True, b'x'),), None):
            with self.assertRaises(ValueError):
                isolate(value)
        for expected, observed in (('x', b'x'), (b'x', bytearray(b'x'))):
            with self.assertRaises(ValueError):
                require_exact(expected, observed)
