import tempfile
import unittest
from pathlib import Path

from scripts.check_convergence import check_binding, git


class TransferTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        git(self.root, 'init', '-q')
        git(self.root, 'config', 'user.email', 'test@example.invalid')
        git(self.root, 'config', 'user.name', 'Test')
        (self.root / 'record.md').write_text('record\n')
        git(self.root, 'add', 'record.md')
        git(self.root, 'commit', '-qm', 'record')
        self.binding = dict(commit=git(self.root, 'rev-parse', 'HEAD'),
                            tree=git(self.root, 'rev-parse', 'HEAD^{tree}'),
                            files={'record.md': git(self.root, 'rev-parse', 'HEAD:record.md')})

    def test_descendant_and_exact_binding(self):
        self.assertEqual(check_binding(self.root, self.binding), 1)
        git(self.root, 'commit', '--allow-empty', '-qm', 'descendant')
        self.assertEqual(check_binding(self.root, self.binding), 1)

    def test_mutation(self):
        (self.root / 'record.md').write_text('changed\n')
        with self.assertRaisesRegex(ValueError, 'working file mismatch'):
            check_binding(self.root, self.binding)

    def test_tree_and_blob(self):
        with self.assertRaisesRegex(ValueError, 'pinned tree mismatch'):
            check_binding(self.root, dict(self.binding, tree='0'*40))
        with self.assertRaisesRegex(ValueError, 'pinned blob mismatch'):
            check_binding(self.root, dict(self.binding, files={'record.md': '0'*40}))

    def test_invalid_path(self):
        with self.assertRaisesRegex(ValueError, 'invalid file binding'):
            check_binding(self.root, dict(self.binding, files={'../record.md': '0'*40}))
