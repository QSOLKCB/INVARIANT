import base64
import contextlib
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import compare_runtimes, qualify_codex
from scripts.capture_process import capture_run


class TimeoutTests(unittest.TestCase):
    def assert_timeout(self, row, seconds):
        self.assertEqual(row['outcome'], 'timeout')
        self.assertIsNone(row['exit_code'])
        self.assertEqual(row['timeout_seconds'], seconds)
        self.assertEqual(row['stdout'], 'progress\n')
        self.assertEqual(row['stderr'], 'diagnostic\ufffd')
        self.assertEqual(base64.b64decode(row['stdout_base64']), b'progress\n')
        self.assertEqual(base64.b64decode(row['stderr_base64']), b'diagnostic\xe2')

    @staticmethod
    def expired(seconds):
        return subprocess.TimeoutExpired(['gate'], seconds, b'progress\n', b'diagnostic\xe2')

    def test_real_timeout_retains_both_streams(self):
        row = {}
        cmd = [sys.executable, '-u', '-c',
               "import os,time; os.write(1,b'progress\\n'); os.write(2,b'diagnostic\\xe2'); time.sleep(30)"]
        with self.assertRaises(subprocess.TimeoutExpired):
            capture_run(cmd, row, cwd=Path.cwd(), timeout=5)
        self.assert_timeout(row, 5)

    def test_missing_and_text_streams(self):
        row = {}
        with patch('subprocess.run', side_effect=subprocess.TimeoutExpired(['gate'], 2, None, 'text')):
            with self.assertRaises(subprocess.TimeoutExpired):
                capture_run(['gate'], row, cwd=Path.cwd(), timeout=2)
        self.assertEqual(row, dict(outcome='timeout', exit_code=None, timeout_seconds=2,
                                   stdout='', stderr='text'))
        json.dumps(row)

    def test_qualification_receipt_preserves_failed_gate(self):
        with tempfile.TemporaryDirectory() as d:
            opt = Path(d)/'opt'; opt.mkdir()
            dest = Path(d)/'receipt.json'
            args = ['qualify', '--opt-root', str(opt), '--receipt', str(dest)]
            stdout = io.StringIO()
            completed = subprocess.CompletedProcess(['python'], 0, 'Python 3.13\n', '')
            with patch.object(sys, 'argv', args), \
                 patch.object(qualify_codex, 'snapshot', return_value={'tree': qualify_codex.OPT_TREE}), \
                 patch('subprocess.run', side_effect=[completed, self.expired(180)]) as run, \
                 contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(qualify_codex.main(), 1)
            receipt = json.loads(dest.read_text())
            self.assertEqual(receipt['status'], 'failed')
            self.assertEqual(run.call_count, 2)
            self.assertEqual(receipt['gates'][0]['exit_code'], 0)
            self.assertEqual(receipt['gates'][1]['name'], 'uv-version')
            self.assert_timeout(receipt['gates'][1], 180)
            self.assertGreaterEqual(receipt['gates'][1]['elapsed_ns'], 0)
            self.assertNotIn('INVARIANT_CODEX_QUALIFIED', stdout.getvalue())
            seal = receipt.pop('receipt_sha256')
            self.assertEqual(seal, hashlib.sha256(json.dumps(receipt, sort_keys=True,
                             separators=(',', ':')).encode()).hexdigest())

    def test_comparison_preserves_prior_trial_and_timeout(self):
        workload = {k: {'cases': n, 'sha256': '0'*64} for k, n in
                    {'INV-001':115,'INV-002':1703,'INV-003':13,'INV-004-float':15934,
                     'INV-004-int':792,'INV-005':8404}.items()}
        version = subprocess.CompletedProcess(['version'], 0, 'version\n', '')
        success = subprocess.CompletedProcess(['python'], 0, json.dumps(workload), '')
        out = io.StringIO()
        with patch.object(sys, 'argv', ['compare', '--repeat', '2']), \
             patch('subprocess.run', side_effect=[version, version, success, self.expired(120)]) as run, \
             contextlib.redirect_stdout(out):
            self.assertEqual(compare_runtimes.main(), 1)
        report = json.loads(out.getvalue())
        self.assertEqual(report['status'], 'failed')
        self.assertEqual(run.call_count, 4)
        self.assertEqual(report['samples'][0]['exit_code'], 0)
        self.assertEqual(report['samples'][1]['runtime'], 'bun')
        self.assert_timeout(report['samples'][1], 120)
        self.assertGreaterEqual(report['samples'][1]['elapsed_ns'], 0)
        self.assertNotIn('median_ns', report)

    def test_version_probe_timeout_is_retained(self):
        out = io.StringIO()
        with patch.object(sys, 'argv', ['compare']), \
             patch('subprocess.run', side_effect=self.expired(30)) as run, \
             contextlib.redirect_stdout(out):
            self.assertEqual(compare_runtimes.main(), 1)
        report = json.loads(out.getvalue())
        self.assertEqual(report['status'], 'failed')
        self.assertEqual(run.call_count, 1)
        self.assertEqual(report['samples'], [])
        self.assert_timeout(report['version_probes'][0], 30)
        self.assertGreaterEqual(report['version_probes'][0]['elapsed_ns'], 0)
