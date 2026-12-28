"""Independent downstream use of a fixed PackReceipt CLI, no provider API."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

REV="b7ef20ad61682213e9c4eba91a31e765646c844a"
SOURCE_PIN="0af268641a3ca5f842ff9e75920dd976463b754ffd91bd1bcfb2463f7c055295"
CONTRACT_PIN="0242bfff91fd94482d3304374be83334c3637575571975a2f620af063f48c29a"
FILES={"google_auth-2.63.7-py3-none-any.whl":"f16b9bebc3ce358cbc1196d2ce052c8aad0742a0ab869ec07f85de586abb6058",
       "google_genai-3.12.0-py3-none-any.whl":"5e4568139b26829212b5925462a3d3d17d76f68958289b44575a9c80fb01103c"}


def check_source(path,root):
    with path.open("rb") as f:raw=f.read(64*1024*1024+1)
    if len(raw)>64*1024*1024 or hashlib.sha256(raw).hexdigest()!=SOURCE_PIN:
        raise ValueError("pinned source archive differs")
    prefix="packreceipt-"+REV
    with ZipFile(io.BytesIO(raw)) as z:
        infos=z.infolist()
        if len(infos)>4096 or sum(x.file_size for x in infos)>128*1024*1024:
            raise ValueError("archive expansion budget")
        seen=set()
        for info in infos:
            p=PurePosixPath(info.filename)
            if (p.is_absolute() or not p.parts or p.parts[0]!=prefix or
                any(x in (".","..") or "\\" in x or ":" in x for x in p.parts) or
                info.filename.casefold() in seen or stat.S_ISLNK(info.external_attr>>16)):
                raise ValueError("unsupported source member")
            seen.add(info.filename.casefold())
        z.extractall(root)
    return root/prefix


def verify_wheelhouse(path):
    files={p.name:p for p in path.iterdir()}
    if set(files)!=set(FILES):raise ValueError("expected exact flat pinned wheelhouse")
    for name,p in files.items():
        if p.is_symlink() or not p.is_file() or p.stat().st_size>4*1024*1024:
            raise ValueError("unsupported wheel")
        if hashlib.sha256(p.read_bytes()).hexdigest()!=FILES[name]:
            raise ValueError("pinned wheel differs")


def check(source_zip,wheelhouse):
    wheelhouse=wheelhouse.resolve()
    verify_wheelhouse(wheelhouse)
    contract=Path(__file__).with_name("approved.json").resolve()
    if hashlib.sha256(contract.read_bytes()).hexdigest()!=CONTRACT_PIN:
        raise ValueError("contract pin mismatch")
    import importlib.metadata
    if importlib.metadata.version("pip")!="26.3":
        raise ValueError("expected actual pip 26.3")
    rows=[]
    with TemporaryDirectory(prefix="pip-target-consumer-") as tmp:
        base=Path(tmp).resolve()
        source=check_source(source_zip,base/"source")
        target=base/"target"
        wheelpaths=[wheelhouse/name for name in FILES]
        def install(paths,upgrade=False):
            res=subprocess.run([sys.executable,"-m","pip","--isolated","--disable-pip-version-check",
                    "install","--no-index","--no-deps","--no-compile","--target",str(target),
                    *(["--upgrade"] if upgrade else []),*[str(x) for x in paths]],
                    cwd=base,check=True,capture_output=True,timeout=60)
            return res.returncode
        def verify(name,install_exit):
            q=subprocess.run([sys.executable,"-E","-S","-B","-m","packreceipt","pip-target-review",
                              str(contract),str(wheelhouse),str(target),"--require-contract-sha256",CONTRACT_PIN],
                             cwd=source,capture_output=True,timeout=60)
            if q.returncode not in (0,1):raise ValueError("target receipt unavailable")
            r=json.loads(q.stdout)
            audit={w["distribution"]:{"matched":w["matched"],
                    "missing_payload":sum(x["group"]=="payload" and x["status"]=="missing" for x in w["issues"])}
                   for w in r["wheels"]}
            rows.append({"stage":name,"install_exit":install_exit,"receipt_exit":q.returncode,
                         "wheelhouse_matched":r["wheelhouse"]["matched"],
                         "metadata_roster_matched":r["metadata_roster_matches"],"wheels":audit})
        verify("initial_pair",install(wheelpaths))
        verify("auth_only_reinstall",install(wheelpaths[:1],True))
        target=base/"new-target"
        verify("rebuilt_pair",install(wheelpaths))
    if [r["receipt_exit"] for r in rows]!=[0,1,0] or not all(
        r["wheelhouse_matched"] and r["metadata_roster_matched"] and r["install_exit"]==0 for r in rows):
        raise AssertionError(rows)
    if rows[1]["wheels"]!={"google-auth":{"matched":True,"missing_payload":0},
                            "google-genai":{"matched":False,"missing_payload":731}}:
        raise AssertionError(rows)
    verify_wheelhouse(wheelhouse)
    return {"source_commit":REV,"contract_sha256":CONTRACT_PIN,"pip":"26.3","cases":rows}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source_zip",type=Path);p.add_argument("wheelhouse",type=Path)
    a=p.parse_args()
    print(json.dumps(check(a.source_zip,a.wheelhouse),sort_keys=True,indent=2))
