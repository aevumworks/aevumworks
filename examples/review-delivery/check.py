"""One read-only gate for independently approved PDF, DOCX and BWF files."""
import argparse,hashlib,json,re,runpy,subprocess,sys,tempfile
from pathlib import Path
from zipfile import BadZipFile

ROOT=Path(__file__).resolve().parents[2]
extract=runpy.run_path(str(ROOT/"examples/sqlite-restore-delivery/check.py"))["extract"]
PINS={
 "docx":("batchreceipt","8a63e725ec695a8c7e6e47e06c8ff48bef68864d","03eed3477f21efe7ee17bcf3503b3a5283eac4f5c4f55d5add2b5c74b2a32ec0"),
 "pdf":("sheetrelink","514141601620bb9fe160a4315be6f21b6efba74e","938da5dfdd7afe542d615ed15d0b1898d867ff1c9e0c99930d655908c2525b6a"),
 "wav":("onsetwitness","159d623a6a96f8f67236948a4368aca33562c4ae","1dc01f3fb0be9a64e58ad1ae52b12d98657c8a2346a92cdce03f18b72dedec6d"),
}
COMMANDS={"docx":["-m","examples.docx_comment_receipt"],"pdf":["-m","examples.pdf_view_layout_review"],"wav":["wave_bwf_origin_receipt.py"]}

def sha(raw):return hashlib.sha256(raw).hexdigest()

def read_contract(path,pin):
    with path.open("rb") as f:raw=f.read(65537)
    if len(raw)>65536 or sha(raw)!=pin:raise ValueError("contract pin mismatch")
    def distinct(pairs):
        result={}
        for k,v in pairs:
            if k in result:raise ValueError("duplicate contract field")
            result[k]=v
        return result
    doc=json.loads(raw,object_pairs_hook=distinct)
    if not isinstance(doc,dict) or set(doc)!={"version","pairs"} or type(doc["version"]) is not int or doc["version"]!=1:
        raise ValueError("explicit version 1 contract needed")
    rows=doc["pairs"]
    if not isinstance(rows,list) or len(rows)!=3:raise ValueError("exactly three declared pairs required")
    seen=set();result=[]
    for row in rows:
        if not isinstance(row,dict) or set(row)!={"kind","approved","delivered","approved_sha256"}:
            raise ValueError("explicit file pair required")
        kind=row["kind"]
        if not isinstance(kind,str) or kind not in PINS or kind in seen:raise ValueError("unique known file kind required")
        seen.add(kind);digest=row["approved_sha256"]
        if not isinstance(digest,str) or not re.fullmatch("[0-9a-f]{64}",digest):raise ValueError("approved digest required")
        paths=[]
        for field in ("approved","delivered"):
            value=row[field]
            if not isinstance(value,str) or not value or "\0" in value:raise ValueError("explicit local path needed")
            candidate=path.parent/value
            paths.append(candidate.resolve())
        result.append((kind,*paths,digest))
    return result

def verify(archives,contract,pin):
    rows=read_contract(contract,pin)
    with tempfile.TemporaryDirectory(prefix="review-delivery-") as d:
        roots={k:extract(archives[k],Path(d),PINS[k]) for k in PINS}
        outcomes=[]
        for kind,approved,delivered,digest in rows:
            prefix=[sys.executable,"-E","-B"]+([] if kind=="pdf" else ["-S"])
            try:
                p=subprocess.run(prefix+COMMANDS[kind]+[str(approved),str(delivered),"--require-approved-sha256",digest],
                                 cwd=roots[kind],capture_output=True,timeout=30)
                code=2
                if p.returncode in (0,1) and len(p.stdout)<=65536:
                    report=json.loads(p.stdout)
                    if isinstance(report,dict) and report.get("matches") is (p.returncode==0):code=p.returncode
            except (OSError,ValueError,subprocess.TimeoutExpired):code=2
            outcomes.append({"kind":kind,"exit":code,"status":{0:"match",1:"different",2:"unavailable"}[code]})
        overall=2 if any(v["exit"]==2 for v in outcomes) else int(any(v["exit"]==1 for v in outcomes))
        return {"exit":overall,"pairs":outcomes,"scope":"three_explicit_local_delivery_checks","producer_executed":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for kind in PINS:p.add_argument("--"+kind+"-source",type=Path,required=True)
    p.add_argument("--contract",type=Path,required=True);p.add_argument("--require-contract-sha256",required=True);a=p.parse_args()
    try:r=verify({k:getattr(a,k+"_source") for k in PINS},a.contract,a.require_contract_sha256)
    except (OSError,ValueError,TypeError,KeyError,BadZipFile):p.exit(2,"delivery evidence unavailable\n")
    print(json.dumps(r,sort_keys=True));return r["exit"]
if __name__=="__main__":raise SystemExit(main())
