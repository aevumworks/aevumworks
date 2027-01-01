"""Run explicitly selected, previously reviewed source-ZIP trials as one local receipt.

No downloads. Requires a trusted quiet folder and exact catalog pins.
This is not a sandbox. Unrecognized archives are never executed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import time
from zipfile import BadZipFile
from verify_trial import CATALOG, inventory, identify, trial

def report_digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def run_set(directory,names,*,timed=False):
    directory=Path(directory)
    names=list(names)
    if not names or len(names)!=len(set(names)) or any(n not in CATALOG for n in names):
        raise ValueError('explicit distinct reviewed trials required')
    names.sort()
    preflight=inventory(directory,names)
    results=[]
    report=dict(requested_trials=names,inventory_status=preflight['status'],
                missing=preflight['missing_required_trials'],downloaded_archives=0,
                trials=results,attempted_trials=0,matching_trials=0)
    if timed:report['timing_scope']='local trial execution including archive pin, extraction, child process and result comparison; excludes download and inventory'
    if preflight['status']!='complete':
        return dict(report,status='unavailable' if preflight['status']=='partial' else 'missing')
    for name in names:
        candidates=preflight['available_trials'][name]
        filename=candidates[0]  # inventory sorts filenames; duplicates share exact bytes.
        path=directory/filename
        row=dict(trial=name,file=filename,duplicate_copies=len(candidates)-1,
                 archive_sha256=CATALOG[name]['sha256'],status='unavailable',source_unchanged=None)
        results.append(row)
        try:
            # Recheck the chosen regular file immediately before the existing
            # verifier independently reads, pins, extracts and executes it.
            if not stat.S_ISREG(path.lstat().st_mode):continue
            before=identify(path)
            if before.get('archive_sha256')!=row['archive_sha256']:continue
            report['attempted_trials']+=1
            if timed:
                start=time.perf_counter_ns()
                try:evidence=trial(name,path)
                finally:row['elapsed_ms']=(time.perf_counter_ns()-start)//1000000
            else:evidence=trial(name,path)
            row['result_sha256']=report_digest(evidence)
            after=identify(path) if stat.S_ISREG(path.lstat().st_mode) else {}
            row['source_unchanged']=after.get('archive_sha256')==row['archive_sha256']
            if row['source_unchanged']:
                row['status']=evidence['status']
        except (OSError,ValueError,TypeError,KeyError,RecursionError,BadZipFile,subprocess.TimeoutExpired):
            continue
    report['matching_trials']=sum(r['status']=='match' for r in results)
    report['status']=('unavailable' if any(r['status'] in ('unavailable','partial') for r in results)
                      else 'different' if report['matching_trials']!=len(names) else 'match')
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    selection=p.add_mutually_exclusive_group(required=True)
    selection.add_argument('--trial',action='append',choices=CATALOG)
    selection.add_argument('--all-reviewed',action='store_true',help='explicitly run every exact reviewed catalog entry')
    p.add_argument('--timed',action='store_true',help='report local observed per-trial duration; does not change verdicts')
    a=p.parse_args()
    try:r=run_set(a.directory,sorted(CATALOG) if a.all_reviewed else a.trial,timed=a.timed)
    except (ValueError,OSError,RecursionError):p.exit(2,'trial set unavailable\n')
    print(json.dumps(r,sort_keys=True,indent=2))
    return {'match':0,'different':1,'missing':1,'unavailable':2}[r['status']]
if __name__=='__main__':raise SystemExit(main())
