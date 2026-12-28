"""Independently verify actual PackReceipt build artifacts after transport."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile
import zipfile

SOURCE_SHA="507fc9a5982d78fdd30cce5f28b1d00a2aa096d7"
ZIP_SHA="e81c1aae7dfdf188e813035146309d236328198453eec6e2c8e8357261439a93"
VERSION="0.1.1.dev0"
STEM=f"packreceipt-{VERSION}"
WHEEL=STEM+"-py3-none-any.whl"
VARIANTS=("approved","wrong_dependency","wrong_identity")
EXPECTED={f"{name}/{WHEEL}" for name in VARIANTS} | {f"assets/{STEM}.pyz",f"assets/{STEM}.zip","assets/SHA256SUMS.txt"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source(archive, root):
    if digest(archive)!=ZIP_SHA:
        raise ValueError("independent source archive pin mismatch")
    with zipfile.ZipFile(archive) as z:
        prefix=f"packreceipt-{SOURCE_SHA}/"
        for member in z.infolist():
            if not member.filename.startswith(prefix) or ".." in PurePosixPath(member.filename).parts:
                raise ValueError("unexpected pinned source path")
        z.extractall(root)
    checkout=root/prefix
    if not checkout.is_dir():
        raise ValueError("pinned source missing")
    return checkout


def cli(checkout, *args, expected=0):
    r=subprocess.run([sys.executable,"-B",*map(str,args)],cwd=checkout,
                     capture_output=True,text=True,timeout=120)
    if r.returncode!=expected:
        raise RuntimeError(f"unexpected source command exit {r.returncode}, expected {expected}: {r.stderr}")
    return r.stdout


def file_roster(root):
    return {p.relative_to(root).as_posix():digest(p) for p in sorted(root.rglob("*"))
            if p.is_file() and p != root/"transport.json"}


def prepare(archive,out):
    out.mkdir()
    with tempfile.TemporaryDirectory() as td:
        checkout=source(archive,Path(td))
        cli(checkout,"scripts/build_release.py","--out-dir",out/"assets")
        approved=out/"approved";approved.mkdir()
        cli(checkout,"scripts/build_wheel.py","--out-dir",approved,"--source-date-epoch","1700000000")
        # Use the pinned producer's existing benign RECORD-repair fixture helper.
        sys.path.insert(0,str(checkout))
        try:
            from examples.wheel_tag_replay import write_variant
            with zipfile.ZipFile(approved/WHEEL) as z:
                parts={n:z.read(n) for n in z.namelist()}
            meta,=[n for n in parts if n.endswith(".dist-info/METADATA")]
            record,=[n for n in parts if n.endswith(".dist-info/RECORD")]
            for name,old,new in (
                ("wrong_dependency",b"Requires-Python: >=3.10",b"Requires-Python: >=99"),
                ("wrong_identity",f"Version: {VERSION}".encode(),b"Version: 9.9.9")):
                target=out/name;target.mkdir()
                if old not in parts[meta]:
                    raise ValueError("approved metadata control absent")
                changed={**parts,meta:parts[meta].replace(old,new,1)}
                write_variant(target/WHEEL,changed,record)
        finally:
            sys.path.pop(0)
    (out/"transport.json").write_text(json.dumps(file_roster(out),sort_keys=True)+"\n",encoding="utf8")


def verify(archive,received):
    # Producer evidence proves transport equivalence, not independent acceptance.
    transported=json.loads((received/"transport.json").read_text(encoding="utf8"))
    if set(transported)!=EXPECTED or file_roster(received)!=transported:
        raise ValueError("producer transport roster or bytes differ")
    before=file_roster(received)
    report={}
    with tempfile.TemporaryDirectory() as td:
        checkout=source(archive,Path(td))
        for name,failed in zip(VARIANTS,(None,"wheel_dependencies","wheel_identity")):
            command=("scripts/release_set_review.py","--zipapp",received/"assets"/f"{STEM}.pyz",
                     "--bundle",received/"assets"/f"{STEM}.zip","--wheel",received/name/WHEEL)
            result=json.loads(cli(checkout,*command,expected=int(failed is not None)))
            mismatches=[k for k,v in result["checks"].items() if not v["matched"]]
            if len(result["checks"])!=8 or mismatches!=([failed] if failed else []):
                raise ValueError("unexpected independent release verdict")
            report[name]={"transport_matches":True,"release_matches":result["matched"],"mismatch":mismatches}
    if file_roster(received)!=before:
        raise ValueError("receiver changed supplied artifact")
    print(json.dumps({"source_sha":SOURCE_SHA,"source_zip_sha256":ZIP_SHA,
                      "transport_file_count":len(before),"results":report},sort_keys=True))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("prepare","verify"))
    p.add_argument("archive",type=Path)
    p.add_argument("folder",type=Path)
    a=p.parse_args()
    (prepare if a.mode=="prepare" else verify)(a.archive.resolve(),a.folder.resolve())
