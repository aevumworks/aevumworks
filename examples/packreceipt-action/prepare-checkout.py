"""Reproduce LF approval byte drift using Git in a disposable repository."""
import hashlib
import json
from pathlib import Path
import os
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
PINS = {
    "manifest.json": ("approved.json", "6fef030cabc3e42f80aaf08542f0af4de88d2f314317554b57e90cc2743662a8"),
    "contract.json": ("contract.json", "221d00e2fafa141e99a79a272b5bee3deaa320c5018f34e3eb859afd1adf3e11"),
}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def replay(destination):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix="approval-checkout-") as scratch:
        root = Path(scratch)
        source = root/"source"
        empty = root/"empty-git-config"
        empty.write_bytes(b"")
        env = {**os.environ,"GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":str(empty)}
        def git(*args, cwd=root):
            return subprocess.check_output(["git","-c",f"core.attributesFile={empty}",*args],
                                           cwd=cwd,env=env,stderr=subprocess.STDOUT,timeout=30)
        source.mkdir()
        git("init","-q",cwd=source)
        initial = {}
        for name,(filename,pin) in PINS.items():
            raw = (HERE/filename).read_bytes()
            require(digest(raw)==pin and b"\r" not in raw, f"{filename}: approval changed")
            initial[name]=raw
            for variant in ("plain","preserved"):
                target=source/variant/name
                target.parent.mkdir(exist_ok=True)
                target.write_bytes(raw)
        source.joinpath(".gitattributes").write_bytes(
            b"preserved/manifest.json text eol=lf\npreserved/contract.json text eol=lf\n")
        git("-c","core.autocrlf=false","add",".",cwd=source)
        git("-c","user.name=Fictional Fixture","-c","user.email=fixture@example.invalid",
            "-c","commit.gpgsign=false","commit","-qm","Fictional approval fixtures",cwd=source)
        git("-c","core.autocrlf=true","clone","-q","--no-local","--no-hardlinks",str(source),str(root/"checkout"))
        checkouts={}
        for name,raw in initial.items():
            for variant in ("plain","preserved"):
                actual=(root/"checkout"/variant/name).read_bytes()
                expected=raw.replace(b"\n",b"\r\n") if variant=="plain" else raw
                require(actual==expected, f"{variant}/{name}: checkout behavior differs")
                require(json.loads(actual)==json.loads(raw), f"{variant}/{name}: JSON changed")
                require((digest(actual)==PINS[name][1])==(variant=="preserved"),
                        f"{variant}/{name}: pin verdict mismatch")
                out=destination/variant/name
                out.parent.mkdir(exist_ok=True)
                out.write_bytes(actual)
                checkouts[f"{variant}/{name}"]={"bytes":len(actual),"approval_pin_matches":digest(actual)==PINS[name][1]}
        return checkouts

if __name__=="__main__":
    print(json.dumps(replay(Path("pack-demo/approval-checkout")),sort_keys=True))
