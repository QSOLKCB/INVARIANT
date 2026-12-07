import copy
import json
import unittest
from pathlib import Path

from scripts.check_codex import check_catalog, OWNER


class CodexTests(unittest.TestCase):
    def setUp(self):
        self.current=json.loads(Path('CATALOG.json').read_text())
        self.previous=copy.deepcopy(self.current)
        for row in self.previous['records']:
            row['transfer']['status']='review_candidate'
            row['transfer'].pop('qualification_evidence')
        self.manifest=json.loads(Path('transfer/CONVERGENCE.json').read_text())

    def test_expected_catalog(self):
        check_catalog(self.current,self.previous,self.manifest)

    def test_production_promotion_rejected(self):
        self.current['records'][0]['evidence']['production']='pass'
        with self.assertRaises(ValueError):
            check_catalog(self.current,self.previous,self.manifest)

    def test_missing_record_rejected(self):
        self.current['records'].pop()
        with self.assertRaises(ValueError):
            check_catalog(self.current,self.previous,self.manifest)

    def test_transfer_drift_rejected(self):
        self.manifest['mappings'][0]['target']='OPT-ID-001'
        with self.assertRaises(ValueError):
            check_catalog(self.current,self.previous,self.manifest)
