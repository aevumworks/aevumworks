"""Independent two-library SQLite restoration acceptance trial."""
import argparse
from contextlib import closing
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import sqlite3
import stat
import subprocess
import sys
import tempfile
from zipfile import ZipFile

PACK = ("packreceipt", "de2a2aa8a3dd3492978b0c7b6edadb6c72bbfb17",
        "101ae313ae9b7b8698a78aae1ff2310e721d7bdfd71080e96261f0d31f2776b3")
DIGIT = ("digitwitness", "419ff7d0f2f82e96c8362abb75b542ebb1335be5",
         "4ef48146b79c324305bdc7f8d428ee5ee35edcf4ee09bcb3c20645e480a83783")
CONTRACT = b'{"tables":{"task_ids":[],"parent":[],"child":[{"parent":"parent","columns":[["parent_id","id"]],"on_update":"NO ACTION","on_delete":"CASCADE"}]}}'
# Independent truth table, not either archive's stored output.
EXPECTED = {
    "native_backup": (0, 0, 0, 0, 0, 0),
    "truncated_text": (0, 1, 0, 1, 0, 0),
    "missing_fk": (1, 0, 0, 0, 0, 0),
    "both_changes": (1, 1, 0, 1, 0, 0),
    "orphan": (1, 0, 1, 0, 0, 0),
    "delete_action": (1, 0, 0, 0, 0, 0),
    "changed_key": (0, 1, 0, 0, 1, 1),
    "changed_numeric_type": (0, 1, 0, 1, 0, 0),
    "allocator_history_lost": (0, 0, 0, 0, 0, 0),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def extract(path, root, pin):
    name, rev, sha = pin
    with Path(path).open("rb") as f:
        raw = f.read(32 * 1024 * 1024 + 1)
    require(len(raw) <= 32 * 1024 * 1024 and hashlib.sha256(raw).hexdigest() == sha,
            "unapproved source archive")
    prefix = name + "-" + rev
    with ZipFile(io.BytesIO(raw)) as archive:
        infos = archive.infolist()
        require(len(infos) <= 4096 and sum(i.file_size for i in infos) <= 128 * 1024 * 1024,
                "archive budget")
        seen = set()
        for i in infos:
            p = PurePosixPath(i.filename)
            require(not p.is_absolute() and p.parts and p.parts[0] == prefix
                    and all(x not in (".", "..") and "\\" not in x and ":" not in x for x in p.parts)
                    and i.filename.casefold() not in seen and not stat.S_ISLNK(i.external_attr >> 16),
                    "invalid source entry")
            seen.add(i.filename.casefold())
        archive.extractall(root)
    return root / prefix


def create(path, *, fk="CASCADE", payload="section\0revision", parent_id=1,
           key=1, number=1.0, keep_history=True):
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TABLE parent(id INTEGER PRIMARY KEY)")
        clause = "" if fk is None else f", FOREIGN KEY(parent_id) REFERENCES parent(id) ON DELETE {fk}"
        db.execute("CREATE TABLE child(id INTEGER PRIMARY KEY,parent_id INTEGER,value" + clause + ")")
        db.execute("INSERT INTO parent VALUES(1)")
        db.executemany("INSERT INTO child VALUES(?,?,?)", [(key, parent_id, payload), (2, 1, number)])
        db.execute("CREATE TABLE task_ids(id INTEGER PRIMARY KEY AUTOINCREMENT, label TEXT)")
        db.executemany("INSERT INTO task_ids(label) VALUES (?)",[(str(i),) for i in range(10 if keep_history else 2)])
        db.execute("DELETE FROM task_ids WHERE id>2")
        db.commit()


def invoke(command, cwd, optimized):
    # The pinned package is imported only from its fixed working directory.
    prefix = [sys.executable, "-E", "-s", "-S", "-B"]
    if optimized:
        prefix.append("-O")
    p = subprocess.run(prefix + command, cwd=cwd, capture_output=True, timeout=30)
    require(p.returncode in (0, 1) and not p.stderr, "receipt command failed")
    return p.returncode, json.loads(p.stdout)


def trial(pack_zip, digit_zip):
    with tempfile.TemporaryDirectory(prefix="sqlite-delivery-") as directory:
        root = Path(directory)
        pack, digit = extract(pack_zip, root, PACK), extract(digit_zip, root, DIGIT)
        contract = root / "approved.json"
        contract.write_bytes(CONTRACT)
        src = root / "original.db"
        create(src)
        backups = {}
        cases = {
            "truncated_text": {"payload": "section"},
            "missing_fk": {"fk": None},
            "both_changes": {"fk": None, "payload": "section"},
            "orphan": {"parent_id": 999},
            "delete_action": {"fk": "RESTRICT"},
            "changed_key": {"key": 3},
            "changed_numeric_type": {"number": 1},
            "allocator_history_lost": {"keep_history": False},
        }
        back = root / "native_backup.db"
        with closing(sqlite3.connect(src)) as source, closing(sqlite3.connect(back)) as dest:
            source.backup(dest)
        backups["native_backup"] = back
        for name, options in cases.items():
            path = root / (name + ".db")
            create(path, **options)
            backups[name] = path
        before = {p: p.read_bytes() for p in [src, contract, *backups.values()]}
        result = []
        for optimized in (False, True):
            for name, want in EXPECTED.items():
                path = backups[name]
                a, schema = invoke(["-m", "packreceipt", "sqlite-fk-review", str(path), str(contract),
                                    "--require-contract-sha256", hashlib.sha256(CONTRACT).hexdigest()], pack, optimized)
                b, values = invoke([str(digit / "sqlite_text_restore_receipt.py"), str(src), str(path),
                                    "--table", "child", "--key", "id", "--column", "value"], digit, optimized)
                c, allocator = invoke([str(digit / "sqlite_sequence_receipt.py"),str(src),str(path),
                                       "--table","task_ids","--key","id"],digit,optimized)
                expected_next=3 if name=="allocator_history_lost" else 11
                with closing(sqlite3.connect(path)) as settled, closing(sqlite3.connect(":memory:")) as probe:
                    settled.backup(probe)
                    next_id=probe.execute("INSERT INTO task_ids(label) VALUES ('next')").lastrowid
                    require(next_id==expected_next,"native allocator mismatch")
                require(c==int(name=="allocator_history_lost") and allocator["same_current_key_roster"]
                        and allocator["same_table_schema"] and allocator["same_allocator_history"]==(c==0),
                        "allocator gate mismatch")
                actual = (a, b, schema["foreign_key_violations"], values["changed_rows"],
                          values["missing_rows"], values["extra_rows"])
                require(actual == want and schema["integrity_ok"] is True
                        and values["expected_rows"] == values["received_rows"] == 2
                        and schema["artifact_sha256"] == hashlib.sha256(before[path]).hexdigest()
                        and schema["contract_sha256"] == hashlib.sha256(CONTRACT).hexdigest(),
                        f"unexpected acceptance: {name}")
                result.append({"case": name, "optimized": optimized, "integrity": True,
                               "schema_exit": a, "scalar_exit": b, "allocator_exit": c, "next_allocated_id": next_id, "foreign_key_violations": actual[2],
                               "changed_rows": actual[3], "missing_rows": actual[4], "extra_rows": actual[5]})
        require(all(p.read_bytes() == v for p, v in before.items()), "source bytes changed")
        return {"checks": result, "source_unchanged": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packreceipt_zip", type=Path)
    parser.add_argument("digitwitness_zip", type=Path)
    args = parser.parse_args()
    print(json.dumps(trial(args.packreceipt_zip, args.digitwitness_zip), indent=2, sort_keys=True))
