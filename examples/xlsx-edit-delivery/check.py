"""Native, fixed-source workbook batch acceptance without rerunning producers."""
import argparse
import hashlib
import io
import importlib.metadata
import json
from pathlib import Path,PurePosixPath
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

REV="2716506b93f9f1154aaf5c5b5bf697b4a90afd12"
PIN="9d5b6b03d72f949d004994a3f40b05c6bc06e29f28bec84901941f32ff8b0004"
VERSIONS={"openpyxl":"3.1.5","XlsxWriter":"3.3.5","pandas":"2.2.3"}
# Each row has separately chosen inventory, literal/formula/cache and
# edit/print declarations. No rerun or overwrite is authorized.
EXPECTED={
    "good":["present","match","match","match"],
    "stale_cache":["present","different","match","match"],
    "stale_input":["present","different","match","match"],
    "edit_policy_loss":["present","match","different","match"],
    "print_change":["present","match","match","different"],
    "combined":["present","different","different","different"],
    "unreadable":["present","unavailable","unavailable","unavailable"],
    "missing":["missing","not_run","not_run","not_run"],
}

def require(condition,message):
    if not condition:raise ValueError(message)

def sha(data):return hashlib.sha256(data).hexdigest()

def extract(path,root):
    with Path(path).open("rb") as f:raw=f.read(32*1024*1024+1)
    require(len(raw)<=32*1024*1024 and sha(raw)==PIN,"source digest differs")
    prefix="batchreceipt-"+REV
    with ZipFile(io.BytesIO(raw)) as z:
        infos=z.infolist()
        require(len(infos)<=4096 and sum(i.file_size for i in infos)<=128*1024*1024,
                "source expansion budget")
        seen=set()
        for i in infos:
            p=PurePosixPath(i.filename)
            require(not p.is_absolute() and p.parts and p.parts[0]==prefix and
                    all(x not in (".","..") and "\\" not in x and ":" not in x for x in p.parts)
                    and i.filename.casefold() not in seen and not stat.S_ISLNK(i.external_attr>>16),
                    "invalid member of pinned source")
            seen.add(i.filename.casefold())
        z.extractall(root)
    return root/prefix

def invoke(cwd,args,optimized):
    cmd=[sys.executable,"-E","-B"]+(["-O"] if optimized else [])
    result=subprocess.run(cmd+list(map(str,args)),cwd=cwd,capture_output=True,timeout=30)
    require(result.returncode in (0,1,2),"unexpected CLI status")
    return result

def check(path):
    import xlsxwriter
    import pandas as pd
    require({n:importlib.metadata.version(n) for n in VERSIONS}==VERSIONS,"native dependency version differs")
    with TemporaryDirectory(prefix="xlsx-edit-delivery-") as d:
        root=Path(d);batch=extract(path,root)
        stage=root/"交付 stage";stage.mkdir()
        approved=root/"approved-template.xlsx"
        # Declare independent cell expectations before creating candidates.
        cells=root/"approved-cells.json"
        cells.write_bytes(json.dumps([{"sheet":"Report","cell":"A2","kind":"literal","value":20},
                                      {"sheet":"Report","cell":"B2","formula":"=A2*2","value":40}],
                                     sort_keys=True).encode())
        cell_pin=sha(cells.read_bytes())
        contract=root/"approved-inventory.json"
        contract.write_bytes(json.dumps({"version":1,"inputs":[{"id":slot,"artifacts":[{
            "path":slot+".xlsx","kind":"nonempty"}]} for slot in EXPECTED]},sort_keys=True).encode())
        contract_pin=sha(contract.read_bytes())
        def make(location,*,literal=20,cache=40,edit=True,crop=False):
            with xlsxwriter.Workbook(location) as book:
                s=book.add_worksheet("Report")
                s.write_row(0,0,["Input","Total"])
                s.write_number(1,0,literal,book.add_format({"locked":False}))
                s.write_formula(1,1,"=A2*2",book.add_format({"locked":True,"hidden":True}),cache)
                if edit:s.protect("")
                s.print_area("A1:A2" if crop else "A1:B2")
        make(approved)
        approved_pin=sha(approved.read_bytes())
        make(stage/"good.xlsx")
        make(stage/"stale_cache.xlsx",cache=0)
        make(stage/"stale_input.xlsx",literal=21)
        make(stage/"edit_policy_loss.xlsx",edit=False)
        make(stage/"print_change.xlsx",crop=True)
        make(stage/"combined.xlsx",literal=21,cache=0,edit=False,crop=True)
        (stage/"unreadable.xlsx").write_bytes(b"fictional non-workbook")
        for label in ("good","edit_policy_loss","print_change"):
            pd.testing.assert_frame_equal(pd.read_excel(approved),pd.read_excel(stage/(label+".xlsx")))
        before={p.name:sha(p.read_bytes()) for p in stage.iterdir()}
        modes=[]
        for optimized in (False,True):
            inventory=invoke(batch,["batchreceipt.py","--verify-stage","--contract",contract,"--stage",stage,
                                    "--require-contract-sha256",contract_pin],optimized)
            report=json.loads(inventory.stdout)
            require(inventory.returncode==1 and report["producer_executed"] is False and
                    report["retry_candidates"]==["missing"],"unexpected inventory receipt")
            statuses={}
            for slot in EXPECTED:
                if slot in report["retry_candidates"]:
                    statuses[slot]=["missing","not_run","not_run","not_run"];continue
                file=stage/(slot+".xlsx")
                require(sha(cells.read_bytes())==cell_pin,"cell contract modified")
                a=invoke(batch,["-m","examples.xlsx_formula_cache_receipt",file,cells],optimized)
                cell_state={0:"match",1:"different",2:"unavailable"}[a.returncode]
                if a.returncode in (0,1):require(json.loads(a.stdout)["matched"]==(a.returncode==0),"cell receipt mismatch")
                b=invoke(batch,["-S","-m","examples.xlsx_declaration_receipt",approved,file,
                               "--sheet","Report","--check","edit-policy","--policy-cell","A2","--policy-cell","B2",
                               "--check","print-scope","--require-approved-sha256",approved_pin],optimized)
                if b.stdout:
                    r=json.loads(b.stdout);edit=r["checks"]["edit-policy"]["status"];printing=r["checks"]["print-scope"]["status"]
                    require(r["approved_sha256"]==approved_pin and r["delivered_sha256"]==before[file.name],
                            "declaration snapshot identity mismatch")
                else:
                    require(b.returncode==2,"missing declaration result");edit=printing="unavailable"
                statuses[slot]=["present",cell_state,edit,printing]
            require(statuses==EXPECTED,"unexpected independent verdicts")
            require(before=={p.name:sha(p.read_bytes()) for p in stage.iterdir()} and
                    contract_pin==sha(contract.read_bytes()) and cell_pin==sha(cells.read_bytes()) and
                    approved_pin==sha(approved.read_bytes()),"review changed a source or approval")
            modes.append({"optimized":optimized,"statuses":statuses,
                          "passed":[slot for slot,state in statuses.items() if state==["present","match","match","match"]]})
        return {"source_commit":REV,"native_dependencies":VERSIONS,"modes":modes,
                "source_unchanged":True,"producer_executed_by_receipt":False}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("source_zip",type=Path)
    print(json.dumps(check(p.parse_args().source_zip),sort_keys=True,indent=2))
