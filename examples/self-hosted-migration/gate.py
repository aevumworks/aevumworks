"""Independent Compose declaration and selected SQLite snapshot acceptance."""
import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"sqlite-restore-delivery"))
from check import extract,require,DIGIT

PACK=("packreceipt","45390a91cd9f288dad5b75ccaede803c60e5020c",
      "ea99eadabfa711c8175b031f67a4cb65e8a7da3668bbfa7da18478c228a00698")
CONFIG_PIN="b5afa6096587ac5c6b09e772c2f12e586c26bc26274f30140ceea98f7729a0bb"


def digest(path,limit):
    path=Path(path)
    if not path.is_file() or path.stat().st_size>limit:
        raise ValueError("bounded file required")
    h=hashlib.sha256()
    total=0
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            total+=len(chunk)
            if total>limit:raise ValueError("bounded file required")
            h.update(chunk)
    return h.hexdigest()


def settled(path):
    path=Path(path).resolve(strict=True)
    if any(Path(str(path)+s).exists() for s in ("-wal","-shm","-journal")):
        raise ValueError("settled snapshot required")
    with path.open("rb") as f:header=f.read(100)
    if len(header)!=100 or header[:16]!=b"SQLite format 3\0" or header[18:20]!=b"\x01\x01":
        raise ValueError("ordinary rollback-journal SQLite snapshot required")
    return path


def invoke(cwd,args):
    r=subprocess.run([sys.executable,"-E","-S","-B",*args],cwd=cwd,capture_output=True,timeout=60,check=False)
    if r.returncode not in (0,1):raise ValueError("child receipt unavailable")
    data=json.loads(r.stdout)
    if type(data) is not dict or data.get("matches") is not (r.returncode==0):
        raise ValueError("inconsistent receipt")
    return {"status":"match" if r.returncode==0 else "mismatch","receipt":data}


def get_axis(call):
    try:return call()
    except (OSError,ValueError,TypeError,KeyError,RecursionError,OverflowError,subprocess.SubprocessError):
        return {"status":"unavailable"}


def gate(pack,digit,approved_config,candidate_config,approved_db,candidate_db,config_pin,db_pin,table,key,column):
    approved_config,candidate_config,approved_db,candidate_db=map(lambda p:Path(p).resolve(),(approved_config,candidate_config,approved_db,candidate_db))
    def storage():
        paths=(approved_config,candidate_config)
        before=[digest(x,2*1024*1024) for x in paths]
        if before[0]!=config_pin:raise ValueError("unapproved reference config")
        r=invoke(pack,["-m","packreceipt","compose-storage-review",str(paths[0]),str(paths[1]),"--require-approved-sha256",config_pin])
        require(before==[digest(x,2*1024*1024) for x in paths],"config changed")
        return r
    def data():
        paths=(settled(approved_db),settled(candidate_db))
        before=[digest(x,64*1024*1024) for x in paths]
        if before[0]!=db_pin:raise ValueError("unapproved reference snapshot")
        r=invoke(digit,[str(digit/"sqlite_text_restore_receipt.py"),str(paths[0]),str(paths[1]),"--table",table,"--key",key,"--column",column])
        require(before==[digest(settled(x),64*1024*1024) for x in paths],"snapshot changed")
        return r
    a=get_axis(storage);b=get_axis(data)
    states=(a["status"],b["status"])
    status="unavailable" if "unavailable" in states else "mismatch" if "mismatch" in states else "match"
    return {"status":status,"exit_code":{"match":0,"mismatch":1,"unavailable":2}[status],
            "storage":a,"selected_data":b,
            "scope":"saved storage declarations and one selected scalar column of separate settled snapshots only"}


def toy_tables(root):
    source=root/"live-fixture.db"
    approved=root/"approved.db";stale=root/"stale.db"
    with closing(sqlite3.connect(source)) as live:
        require(live.execute("PRAGMA journal_mode=WAL").fetchone()[0]=="wal","WAL unavailable")
        live.execute("PRAGMA wal_autocheckpoint=0")
        live.execute("CREATE TABLE archive(id INTEGER PRIMARY KEY, value TEXT)")
        live.executemany("INSERT INTO archive VALUES(?,?)",[(1,"old"),(2,"same")]);live.commit()
        live.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        live.execute("UPDATE archive SET value='current' WHERE id=1");live.commit()
        # Deliberately incomplete toy control, never copy a real live DB this way.
        shutil.copyfile(source,stale)
        with closing(sqlite3.connect(approved)) as dest:live.backup(dest)
    for p,expected in ((approved,[(1,"current"),(2,"same")]),(stale,[(1,"old"),(2,"same")])):
        with closing(sqlite3.connect(p)) as db:
            require(db.execute("PRAGMA journal_mode=DELETE").fetchone()[0]=="delete","settle fixture")
            require(db.execute("PRAGMA integrity_check").fetchone()==("ok",),"fixture integrity")
            require(db.execute("SELECT * FROM archive ORDER BY id").fetchall()==expected,"native approved rows")
    good=root/"restored-good.db";shutil.copyfile(approved,good)
    return approved,good,stale


def demo(pack,digit,root):
    approved,good,stale=toy_tables(root)
    db_pin=digest(approved,64*1024*1024)
    unsettled=root/"unsettled.db";shutil.copyfile(good,unsettled)
    Path(str(unsettled)+"-wal").write_bytes(b"fictional sidecar presence control")
    records=[]
    for case,candidate,db,cp,dp,want in (
      ("both_ok","personal.json",good,CONFIG_PIN,db_pin,("match","match",0)),
      ("different_volume","restored.json",good,CONFIG_PIN,db_pin,("mismatch","match",1)),
      ("stale_snapshot","personal.json",stale,CONFIG_PIN,db_pin,("match","mismatch",1)),
      ("both_wrong","restored.json",stale,CONFIG_PIN,db_pin,("mismatch","mismatch",1)),
      ("wrong_config_pin","restored.json",stale,"0"*64,db_pin,("unavailable","mismatch",2)),
      ("wrong_db_pin","restored.json",good,CONFIG_PIN,"0"*64,("mismatch","unavailable",2)),
      ("unsettled_snapshot","personal.json",unsettled,CONFIG_PIN,db_pin,("match","unavailable",2)),
    ):
        r=gate(pack,digit,HERE/"personal.json",HERE/candidate,approved,db,cp,dp,"archive","id","value")
        require((r["storage"]["status"],r["selected_data"]["status"],r["exit_code"])==want,"unexpected migration verdict")
        records.append({"case":case,**r})
    return {"demo_ok":True,"cases":records,"note":"both successful checks are required, but not sufficient for a full restore"}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("packreceipt_zip",type=Path);p.add_argument("digitwitness_zip",type=Path)
    p.add_argument("--demo",action="store_true")
    for name in ("approved-config","candidate-config","approved-db","candidate-db","approved-config-sha256","approved-db-sha256","table","key","column"):
        p.add_argument("--"+name)
    a=p.parse_args()
    keys=("approved_config","candidate_config","approved_db","candidate_db","approved_config_sha256","approved_db_sha256","table","key","column")
    if a.demo and any(getattr(a,k) is not None for k in keys):p.error("demo takes no file arguments")
    if not a.demo and not all(getattr(a,k) for k in keys):p.error("supply both approved and candidate files, pins and selected columns")
    try:
        with tempfile.TemporaryDirectory(prefix="self-hosted-review-") as td:
            root=Path(td);pack=extract(a.packreceipt_zip,root,PACK);digit=extract(a.digitwitness_zip,root,DIGIT)
            if a.demo:r=demo(pack,digit,root);code=0
            else:r=gate(pack,digit,*(getattr(a,k) for k in keys));code=r["exit_code"]
    except (OSError,ValueError,TypeError,KeyError,RecursionError,OverflowError,sqlite3.Error,subprocess.SubprocessError):
        r={"status":"unavailable","exit_code":2};code=2
    print(json.dumps(r,sort_keys=True,indent=2))
    return code

if __name__=="__main__":raise SystemExit(main())
