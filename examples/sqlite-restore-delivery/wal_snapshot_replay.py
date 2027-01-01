"""Invented WAL-mode databases only: compare backup delivery to approved rows."""
import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile

from check import DIGIT, extract, invoke, require


BASE = [(1, "old revision"), (2, "unchanged")]
# Explicit independently declared intended snapshots, not copied from the source.
CASES = {
    "update_same_count": ("UPDATE child SET value='new revision' WHERE id=1",
                          [(1,"new revision"),(2,"unchanged")], False),
    "replace_key_same_count": ("DELETE FROM child WHERE id=1; INSERT INTO child VALUES(3,'replacement')",
                               [(2,"unchanged"),(3,"replacement")], False),
    "append": ("INSERT INTO child VALUES(3,'added')", BASE+[(3,"added")], False),
    "checkpointed_update": ("UPDATE child SET value='new revision' WHERE id=1",
                             [(1,"new revision"),(2,"unchanged")], True),
    "unchanged": ("", BASE, True),
}


def create_rows(db, rows):
    db.execute("CREATE TABLE child(id INTEGER PRIMARY KEY, value TEXT NOT NULL)")
    db.executemany("INSERT INTO child VALUES(?,?)", rows)
    db.commit()


def settle_and_read(path):
    # Only the newly created disposable copy is changed/settled.
    with closing(sqlite3.connect(path)) as conn:
        require(conn.execute("PRAGMA journal_mode=DELETE").fetchone()[0]=="delete","unable to settle fixture")
        require(conn.execute("PRAGMA integrity_check").fetchone()==("ok",),"fixture integrity")
        return conn.execute("SELECT id,value FROM child ORDER BY id").fetchall()


def trial(digit_zip):
    results=[]
    with tempfile.TemporaryDirectory(prefix="wal-snapshot-evidence-") as tmp:
        root=Path(tmp)
        digit=extract(digit_zip,root,DIGIT)
        for name,(sql,intended,checkpoint) in CASES.items():
            work=root/name;work.mkdir()
            source=work/"source.db";approved=work/"approved.db"
            with closing(sqlite3.connect(approved)) as expected:
                create_rows(expected,intended)
            with closing(sqlite3.connect(source)) as live:
                require(live.execute("PRAGMA journal_mode=WAL").fetchone()[0]=="wal","WAL unavailable")
                live.execute("PRAGMA wal_autocheckpoint=0")
                create_rows(live,BASE)
                live.execute("PRAGMA wal_checkpoint(TRUNCATE)")
                if sql:live.executescript(sql);live.commit()
                if checkpoint:live.execute("PRAGMA wal_checkpoint(TRUNCATE)")
                require(live.execute("SELECT id,value FROM child ORDER BY id").fetchall()==intended,"source intended rows")
                # Intentionally bad synthetic control: copying only the main file
                # while committed WAL exists. Never use this as a backup recipe.
                main_only=work/"main-only.db";shutil.copyfile(source,main_only)
                backup=work/"online-backup.db"
                with closing(sqlite3.connect(backup)) as dest:live.backup(dest)
                vacuum=work/"vacuum-into.db";live.execute("VACUUM INTO ?",(str(vacuum),))
                for method,p in (("main_only_control",main_only),("online_backup",backup),("vacuum_into",vacuum)):
                    got=settle_and_read(p)
                    want=BASE if method=="main_only_control" and not checkpoint else intended
                    require(got==want,"actual native copied rows")
                    before={q:hashlib.sha256(q.read_bytes()).hexdigest() for q in (approved,p)}
                    for optimized in (False,True):
                        code,receipt=invoke([str(digit/"sqlite_text_restore_receipt.py"),str(approved),str(p),"--table","child","--key","id","--column","value"],digit,optimized)
                        require(code==int(got!=intended),"independent scalar check")
                        require(receipt["expected_rows"]==len(intended) and receipt["received_rows"]==len(got),"receipt count")
                        results.append({"case":name,"method":method,"optimized":optimized,"integrity_ok":True,
                                        "expected_rows":len(intended),"received_rows":len(got),"receipt_exit":code,
                                        "changed":receipt["changed_rows"],"missing":receipt["missing_rows"],"extra":receipt["extra_rows"]})
                    require(all(hashlib.sha256(q.read_bytes()).hexdigest()==v for q,v in before.items()),"review altered files")
    return {"records":results,"scope":"invented committed WAL snapshots, reviewed only after temporary copies settle","reviewed_inputs_unchanged":True}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("digitwitness_zip",type=Path);a=p.parse_args()
    print(json.dumps(trial(a.digitwitness_zip),sort_keys=True,indent=2))
