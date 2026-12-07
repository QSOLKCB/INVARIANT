"""Compare fixed workload digests and complete process elapsed time; no auto-promotion."""
import argparse
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repeat',type=int,default=3,choices=range(1,8))
    args=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    commands={'python':[sys.executable,'-m','scripts.codex_vectors'],
              'bun':['bun','bun/workload.mjs']}
    expected={'INV-001':115,'INV-002':1703,'INV-003':13,'INV-004-float':15934,
              'INV-004-int':792,'INV-005':8404}
    report={'schema':'invariant.codex.parity.v1','samples':[],'versions':{},'status':'failed'}
    reference=None
    try:
        for name,cmd in commands.items():
            report['versions'][name]=subprocess.check_output([cmd[0],'--version'],text=True,timeout=30).strip()
        for i in range(args.repeat):
            for name in (('python','bun') if i%2==0 else ('bun','python')):
                row={'trial':i,'runtime':name};report['samples'].append(row)
                start=time.perf_counter_ns()
                try:
                    r=subprocess.run(commands[name],cwd=root,capture_output=True,text=True,timeout=120)
                    row.update(exit_code=r.returncode,stdout=r.stdout,stderr=r.stderr)
                    if r.returncode:raise ValueError('workload failed: '+name)
                    result=json.loads(r.stdout)
                    if {k:v['cases'] for k,v in result.items()}!=expected:
                        raise ValueError('workload coverage mismatch')
                    if reference is None:reference=result
                    if result!=reference:raise ValueError('cross-runtime digest mismatch: '+name)
                finally:
                    row['elapsed_ns']=time.perf_counter_ns()-start
        report['status']='pass';report['workload']=reference
        report['median_ns']={name:statistics.median(row['elapsed_ns'] for row in report['samples']
                                                    if row['runtime']==name) for name in commands}
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as exc:
        report['error']=str(exc)
    print(json.dumps(report,sort_keys=True))
    return 0 if report['status']=='pass' else 1


if __name__=='__main__':
    raise SystemExit(main())
