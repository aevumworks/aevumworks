"""Verify a fixed-source native workbook workflow as an independent consumer."""
import argparse
import hashlib
import importlib.metadata
import io
import json
from pathlib import Path,PurePosixPath
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

REV="ca09f4ab3ce0c64cdfafd496cabd26282e38f126"
PIN="110c3fc13212bb25ee6367de91ea4dc7a3760ca49fc52ae9866e9d7dcef61c96"
VERSIONS={"openpyxl":"3.1.5","pandas":"2.2.3"}

def extract(path,root):
    with Path(path).open("rb") as f:raw=f.read(32*1024*1024+1)
    if len(raw)>32*1024*1024 or hashlib.sha256(raw).hexdigest()!=PIN:
        raise ValueError("pinned BatchReceipt source archive differs")
    prefix="batchreceipt-"+REV
    with ZipFile(io.BytesIO(raw)) as z:
        infos=z.infolist()
        if len(infos)>4096 or sum(i.file_size for i in infos)>128*1024*1024:
            raise ValueError("archive expansion budget")
        seen=set()
        for i in infos:
            p=PurePosixPath(i.filename)
            if (p.is_absolute() or not p.parts or p.parts[0]!=prefix or
                any(x in (".","..") or "\\" in x or ":" in x for x in p.parts)
                or i.filename.casefold() in seen or stat.S_ISLNK(i.external_attr>>16)):
                raise ValueError("invalid source member")
            seen.add(i.filename.casefold())
        z.extractall(root)
    return root/prefix

CHECKS=("legacy-note","validation","print-scope","chart-binding")
EXPECTED=[
    ("copy",0,("match","match","match","match")),
    ("note_loss",1,("different","match","match","match")),
    ("print_change",1,("match","match","different","match")),
    ("chart_source_change",1,("match","match","match","different")),
    ("table_export",1,("different","different","different","different")),
]

def expected():
    return {"cases":[{"candidate":name,"exit":code,"all_selected_table_values_equal":True,
            "checks":dict(zip(CHECKS,values))} for name,code,values in EXPECTED],
            "originals_preserved":True,"wrong_approval_pin_exit":2}

def check(path):
    if {n:importlib.metadata.version(n) for n in VERSIONS}!=VERSIONS:
        raise ValueError("expected documented native dependency versions")
    with TemporaryDirectory(prefix="xlsx-chart-consumer-") as d:
        source=extract(path,Path(d))
        got=[]
        for mode in ("ordinary","optimized"):
            q=subprocess.run([sys.executable,"-E","-B",*(["-O"] if mode=="optimized" else []),
                "-m","examples.try_xlsx_review","--json","--with-chart"],cwd=source,
                capture_output=True,timeout=90)
            if q.returncode!=0 or q.stderr or json.loads(q.stdout)!=expected():
                raise ValueError("consumer verdict mismatch: "+mode)
            got.append({"mode":mode,"verified_cases":5,"exit":q.returncode})
    return {"source_commit":REV,"dependencies":VERSIONS,"modes":got,"observed":expected()}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("source_zip",type=Path)
    print(json.dumps(check(p.parse_args().source_zip),sort_keys=True,indent=2))
