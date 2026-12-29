"""Qualify the pinned BatchReceipt quickstart in a reader-only environment."""
import importlib.util
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
extract=runpy.run_path(str(HERE.parent/"sqlite-restore-delivery/check.py"))["extract"]
PIN=("batchreceipt","770c7b471d6e91891cf0ea62857d205438cac3d7",
     "510d27de6de946049a62967a7fe3c159d9bf496e6c8c086fe43fc2dc2e4ee029")
SECOND={
    "fixed_only":(0,0,"unchanged_accepted","recovered"),
    "fixed_plus_metadata_change":(0,1,"changed_still_matching","recovered"),
    "missing_b":(1,1,"unchanged_accepted","unresolved"),
    "unreadable_a":(2,2,"unavailable","recovered")}
FIRST={
    "complete":(0,"present","match","match","match"),
    "changed":(1,"present","different","different","match"),
    "missing":(1,"missing","not_run","not_run","not_run")}


def need(condition,message):
    if not condition:raise ValueError(message)


def run(source,mod,opt):
    p=subprocess.run([sys.executable,"-E","-s","-B"]+(["-O"] if opt else [])+
                     ["-m","examples."+mod,"--json"],cwd=source,capture_output=True,timeout=90)
    need(p.returncode==0,"quickstart failed")
    r=json.loads(p.stdout)
    need(r["demo_ok"] is True and r["fixtures_unchanged"] is True and r["producer_executed"] is False,
         "quickstart did not preserve source")
    return r


def trial(archive):
    import openpyxl
    need(sys.prefix!=sys.base_prefix and openpyxl.__version__=="3.1.5"
         and importlib.util.find_spec("xlsxwriter") is None and importlib.util.find_spec("pandas") is None,
         "reader-only virtual environment required")
    outcomes=[]
    with TemporaryDirectory(prefix="reader-only-workbook-") as td:
        source=extract(archive,Path(td),PIN)
        for opt in (False,True):
            first=run(source,"try_xlsx_batch",opt)
            second=run(source,"try_xlsx_resubmission",opt)
            f={r["case"]:(r["exit"],r["b_inventory"],r["b_checks"]["cells"],
                         r["b_checks"]["edit-policy"],r["b_checks"]["print-scope"]) for r in first["cases"]}
            s={r["case"]:(r["current_exit"],r["reconciliation_exit"],r["a"],r["b"]) for r in second["cases"]}
            need(len(first["cases"])==len(FIRST) and f==FIRST,"first-delivery calibration differs")
            need(len(second["cases"])==len(SECOND) and s==SECOND,"second-delivery calibration differs")
            outcomes.append({"optimized":opt,"first":first,"second":second})
    return {"source_sha256":PIN[2],"reader":"openpyxl==3.1.5","writer_installed":False,
            "pandas_installed":False,"outcomes":outcomes}


if __name__=="__main__":print(json.dumps(trial(sys.argv[1]),sort_keys=True,indent=2))
