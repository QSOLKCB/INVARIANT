"""Check reviewed cross-repository bindings in trusted local Git checkouts."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path


SHA = re.compile(r'[0-9a-f]{40}')
PATH = re.compile(r'[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*')


def git(root, *args):
    run = subprocess.run(['git', '-C', str(root), *args],
                         capture_output=True, text=True, timeout=30)
    if run.returncode:
        raise ValueError('Git check failed: ' + ' '.join(args))
    return run.stdout.strip()


def check_binding(root, binding):
    root = Path(root).resolve(strict=True)
    commit, tree, files = (binding[k] for k in ('commit', 'tree', 'files'))
    if (not isinstance(commit, str) or not SHA.fullmatch(commit)
            or not isinstance(tree, str) or not SHA.fullmatch(tree)
            or type(files) is not dict or not files or len(files) > 64):
        raise ValueError('invalid binding')
    if Path(git(root, 'rev-parse', '--show-toplevel')).resolve() != root:
        raise ValueError('expected checkout root')
    if git(root, 'rev-parse', commit + '^{tree}') != tree:
        raise ValueError('pinned tree mismatch')
    git(root, 'merge-base', '--is-ancestor', commit, 'HEAD')
    for path, expected in sorted(files.items()):
        if (not PATH.fullmatch(path) or any(p in ('.', '..', '.git') for p in path.split('/'))
                or not isinstance(expected, str) or not SHA.fullmatch(expected)):
            raise ValueError('invalid file binding')
        if git(root, 'rev-parse', commit + ':' + path) != expected:
            raise ValueError('pinned blob mismatch: ' + path)
        target = root / path
        if target.resolve(strict=True) != target or not target.is_file():
            raise ValueError('expected regular non-symlink path: ' + path)
        data = target.read_bytes()
        actual = hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()
        if actual != expected:
            raise ValueError('working file mismatch: ' + path)
    return len(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--opt-root', required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        manifest = json.loads((root / 'transfer' / 'CONVERGENCE.json').read_text())
        if manifest['schema'] != 'invariant.convergence.v1':
            raise ValueError('unknown manifest schema')
        source = check_binding(root, manifest['invariant'])
        target = check_binding(args.opt_root, manifest['opt'])
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
        parser.exit(2, f'error: {exc}\n')
    print(f'CONVERGENCE_BINDINGS_VERIFIED source_files={source} target_files={target}')
    print('Integrity and ancestry only; no production admission or performance claim.')


if __name__ == '__main__':
    main()
