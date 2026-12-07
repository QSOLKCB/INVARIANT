"""Frozen Generation I catalog and historical evidence integrity check."""
import copy
import hashlib
import json
from pathlib import Path

from hunter.core import hunt, verify, digest
from scripts.check_convergence import git

BASE='e63929358190045d91c7d9146395da292bfe810f'
TREE='c88b01bdfcd088522ff34f8d08d44d479a8f1ad4'
OWNER='evidence/INV-GEN-007-owner.json'
MUTABLE={'README.md','AGENTS.md','CATALOG.json'}


def blob(root, path):
    p=root/path
    if p.resolve(strict=True)!=p or not p.is_file():
        raise ValueError('not an ordinary file: '+path)
    data=p.read_bytes()
    return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()


def check_catalog(current, previous, manifest):
    expected=copy.deepcopy(previous)
    for row in expected['records']:
        row['transfer']['status']='owner_reported_binding_verified'
        row['transfer']['qualification_evidence']=OWNER
    if current!=expected:
        raise ValueError('catalog differs from authorized evidence update')
    rows=current['records']
    if [r['id'] for r in rows]!=[f'INV-{i:03}' for i in range(1,6)]:
        raise ValueError('catalog ID coverage mismatch')
    if len(manifest['mappings'])!=5:
        raise ValueError('transfer coverage mismatch')
    for record,mapping in zip(rows,manifest['mappings'],strict=True):
        t=record['transfer']
        if mapping['invariant']!=record['id'] or any(t[k]!=v for k,v in mapping.items()):
            raise ValueError('mapping mismatch')
        if t['target_commit']!=manifest['opt']['commit'] or t['target_path'] not in manifest['opt']['files']:
            raise ValueError('unbound transfer')


def check(root):
    root=root.resolve(strict=True)
    if git(root,'rev-parse',BASE+'^{tree}')!=TREE:
        raise ValueError('baseline tree mismatch')
    git(root,'merge-base','--is-ancestor',BASE,'HEAD')
    # Freeze every previously tracked file except these three living indexes.
    baseline={}
    for line in git(root,'ls-tree','-r',BASE).splitlines():
        meta,path=line.split('\t',1)
        mode,kind,sha=meta.split()
        if kind!='blob' or mode!='100644':
            raise ValueError('unexpected historical tree entry')
        if path not in MUTABLE:
            if blob(root,path)!=sha:
                raise ValueError('historical bytes changed: '+path)
            baseline[path]=sha
    current=json.loads((root/'CATALOG.json').read_text())
    previous=json.loads(git(root,'show',BASE+':CATALOG.json'))
    manifest=json.loads((root/'transfer/CONVERGENCE.json').read_text())
    check_catalog(current,previous,manifest)
    bindings={}
    for path in sorted((root/'evidence').glob('*-local.json')):
        data=json.loads(path.read_text())
        for name,sha in data.get('source_git_blobs',{}).items():
            if baseline.get(name)!=sha or blob(root,name)!=sha:
                raise ValueError('historical receipt mismatch: '+name)
            bindings[name]=sha
    owner=json.loads((root/OWNER).read_text())
    if (owner['invariant']['commit']!=BASE or owner['invariant']['tree']!=TREE
            or owner['invariant']['tests']!=35 or owner['invariant']['lean_theorems']!=28
            or owner['opt']['tree']!=manifest['opt']['tree'] or owner['opt']['tests']!=173
            or owner['convergence']['marker']!='CONVERGENCE_BINDINGS_VERIFIED source_files=14 target_files=9'
            or owner['production']!='not_admitted'):
        raise ValueError('owner evidence boundary mismatch')
    formal=json.loads((root/'evidence/INV-GEN-005-owner.json').read_text())
    if blob(root,'proofs/Invariant.lean')!=formal['proof_source_git_blob']:
        raise ValueError('formal source mismatch')
    old=json.loads((root/'evidence/INV-GEN-006-local.json').read_text())
    for name in ('finite','matrices'):
        spec=json.loads((root/f'examples/hunt-{name}.json').read_text())
        receipt=hunt(spec);exp=old['examples'][name]
        if not verify(receipt) or receipt['receipt_sha256']!=exp['receipt_sha256']:
            raise ValueError('Hunter replay mismatch: '+name)
    print(f'CODEX_INTEGRITY_OK records=5 frozen_files={len(baseline)} evidence_sources={len(bindings)} hunter_replays=2')


if __name__=='__main__':
    check(Path(__file__).resolve().parents[1])
