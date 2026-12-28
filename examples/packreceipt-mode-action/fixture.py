"""A deterministic fictional launcher and data delivery; no user files."""
from pathlib import Path
import hashlib
import io
import json
import os
import stat
import subprocess
import sys
import tarfile

HERE=Path(__file__).resolve().parent
ROOT=Path("mode-demo")
PAYLOADS={"launch.sh":(b"#!/bin/sh\nprintf 'fixture-ok\\n'\n",0o755),
          "data.txt":(b"fictional-data\n",0o644)}
def sha(data):return hashlib.sha256(data).hexdigest()

# This is a fixed independent approval checked in before the transport runs.
def approvals():
    expected=json.loads((HERE/"mode-contract.json").read_bytes())
    assert set(expected)=={"modes","tar_sha256","manifest_sha256"}
    assert expected["modes"]=={"launch.sh":0o755,"data.txt":0o644}
    assert sha((HERE/"approved.json").read_bytes())==expected["manifest_sha256"]
    return expected

def prepare():
    approved=approvals()
    ROOT.mkdir()
    (ROOT/"stage").mkdir()
    (ROOT/"reports").mkdir()
    for name,(content,mode) in PAYLOADS.items():
        p=ROOT/"stage"/name;p.write_bytes(content);p.chmod(mode)
    with tarfile.open(ROOT/"fixture.tar","x",format=tarfile.USTAR_FORMAT) as tar:
        for name,(content,mode) in sorted(PAYLOADS.items()):
            info=tarfile.TarInfo(name);info.size=len(content);info.mode=mode
            tar.addfile(info,io.BytesIO(content))
    assert sha((ROOT/"fixture.tar").read_bytes())==approved["tar_sha256"]
    assert modes(ROOT/"stage")==approved["modes"]

def modes(folder):
    observed={}
    for p in folder.iterdir():
        info=p.lstat()
        if not stat.S_ISREG(info.st_mode):raise ValueError("nonregular delivery")
        observed[p.name]=stat.S_IMODE(info.st_mode)
    return observed

def extract():
    approved=approvals()
    archive=ROOT/"tar-download/fixture.tar"
    # Only this synthetic byte-exact, independently pinned archive is extracted.
    # No arbitrary archive input or blanket chmod repair.
    assert archive.is_file() and not archive.is_symlink()
    assert sha(archive.read_bytes())==approved["tar_sha256"]
    with tarfile.open(archive,"r:") as tar:
        members=tar.getmembers()
        assert len(members)==len(PAYLOADS)
        assert {m.name for m in members}==set(PAYLOADS)
        assert all(m.isfile() and m.mode==PAYLOADS[m.name][1] and m.size==len(PAYLOADS[m.name][0]) for m in members)
    dest=ROOT/"received-tar";dest.mkdir()
    subprocess.run(["tar","--extract","--file",str(archive),"--same-permissions",
                    "--no-same-owner","-C",str(dest)],check=True)

def check():
    approved=approvals()
    assert os.environ["DIRECT_CODE"]==os.environ["TAR_CODE"]=="0"
    direct,moved=ROOT/"direct-download",ROOT/"received-tar"
    for name in ("direct","tar"):
        result=json.loads((ROOT/f"reports/{name}.json").read_bytes())
        assert result["matches"] and result["verified_manifest_sha256"]==approved["manifest_sha256"]
    direct_modes=modes(direct);tar_modes=modes(moved)
    assert direct_modes=={"launch.sh":0o644,"data.txt":0o644},direct_modes
    assert tar_modes==approved["modes"],tar_modes
    for name,(content,_) in PAYLOADS.items():
        assert (direct/name).read_bytes()==(moved/name).read_bytes()==(ROOT/"stage"/name).read_bytes()==content
    assert not os.access(direct/"launch.sh",os.X_OK)
    assert subprocess.check_output([str((moved/"launch.sh").resolve())])==b"fixture-ok\n"
    print(json.dumps({"direct":{"bytes_match":True,"modes":direct_modes,"mode_match":False},
                      "tar":{"bytes_match":True,"modes":tar_modes,"mode_match":True},
                      "launcher_executed":True},sort_keys=True))

if __name__=="__main__":
    {"prepare":prepare,"extract":extract,"check":check}[sys.argv[1]]()
