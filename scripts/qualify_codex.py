"""Owner-operated offline release gate. Writes an exclusive external receipt, never tags."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from scripts.check_convergence import git

OPT_TREE='c9816e14b8cdc76d125cfda7a97fe4c0de22e5bf'


def snapshot(root):
    if git(root,'status','--porcelain','--untracked-files=all'):
        raise ValueError('dirty checkout: '+str(root))
    files={}
    for path in git(root,'ls-files').splitlines():
        p=root/path
        if p.resolve(strict=True)!=p or not p.is_file():
            raise ValueError('non-regular tracked file: '+path)
        files[path]=hashlib.sha256(p.read_bytes()).hexdigest()
    return dict(commit=git(root,'rev-parse','HEAD'),tree=git(root,'rev-parse','HEAD^{tree}'),files=files)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--opt-root',type=Path,required=True)
    p.add_argument('--receipt',type=Path,required=True)
    p.add_argument('--repeat',type=int,choices=range(1,8),default=3)
    a=p.parse_args()
    root=Path(__file__).resolve().parents[1];opt=a.opt_root.resolve()
    dest=a.receipt.resolve()
    if dest.is_relative_to(root) or dest.is_relative_to(opt):
        p.error('receipt must be outside both checkouts')
    # Reserve receipt before any gate, never clobber earlier evidence.
    fd=os.open(dest,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    result={'schema':'invariant.codex.qualification.v1','status':'failed','gates':[],
            'claim':'owner-run reference qualification only; no production admission or release'}
    py=sys.executable
    def run(name,cmd,cwd,marker=None,timeout=180):
        row=dict(name=name,command=cmd,cwd=str(cwd));result['gates'].append(row)
        start=time.perf_counter_ns()
        try:
            r=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True,timeout=timeout)
            row.update(exit_code=r.returncode,stdout=r.stdout,stderr=r.stderr)
            if r.returncode or (marker and not re.search(marker,r.stdout+'\n'+r.stderr,re.M)):
                raise ValueError('gate failed: '+name)
            print('PASS: '+name,flush=True)
        finally:
            row['elapsed_ns']=time.perf_counter_ns()-start
    try:
        result['invariant']=snapshot(root);result['opt']=snapshot(opt)
        if result['opt']['tree']!=OPT_TREE:
            raise ValueError('OPT tree differs from owner-validated baseline; independent review required')
        run('python-version',[py,'--version'],root)
        run('uv-version',['uv','--version'],root)
        run('bun-version',['bun','--version'],root)
        run('lean-version',['lean','--version'],root,r'Lean \(version 4\.33\.1,')
        run('codex-integrity',[py,'-m','scripts.check_codex'],root,r'^CODEX_INTEGRITY_OK records=5 .*hunter_replays=2$')
        run('native-bun',['bun','test','./bun-tests/codex.test.mjs'],root,r'6 pass',timeout=180)
        run('python-oracle',[py,'-m','unittest','discover','-s','tests','-v'],root,r'^Ran 39 tests in ')
        run('cross-runtime',[py,'-m','scripts.compare_runtimes','--repeat',str(a.repeat)],root,timeout=1800)
        run('lean',['lean','proofs/Invariant.lean'],root,r'INVARIANT_FORMAL_AUDIT_COMPLETE theorems=28')
        run('opt-catalog',[py,'scripts/check_catalog.py'],opt,r'CATALOG_INTEGRITY_OK records=33 frozen_v1=5')
        run('opt-reference',[py,'-m','unittest','discover','-s','tests','-p','test_invariant_convergence.py','-v'],opt,r'^Ran 4 tests in ')
        run('convergence',[py,'-m','scripts.check_convergence','--opt-root',str(opt)],root,
            r'^CONVERGENCE_BINDINGS_VERIFIED source_files=14 target_files=9$')
        if snapshot(root)!=result['invariant'] or snapshot(opt)!=result['opt']:
            raise ValueError('checkout changed during qualification')
        result['status']='pass'
    except (OSError,ValueError,subprocess.SubprocessError) as exc:
        result['error']=str(exc)
        print('FAIL: '+str(exc),file=sys.stderr)
    finally:
        payload=json.dumps(result,sort_keys=True,separators=(',',':')).encode()
        result['receipt_sha256']=hashlib.sha256(payload).hexdigest()
        with os.fdopen(fd,'w',encoding='utf-8') as out:
            json.dump(result,out,indent=2,sort_keys=True);out.write('\n')
    if result['status']=='pass':
        print('INVARIANT_CODEX_QUALIFIED receipt_sha256='+result['receipt_sha256'])
    return 0 if result['status']=='pass' else 1


if __name__=='__main__':
    raise SystemExit(main())
