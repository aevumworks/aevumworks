"""Verify and run one explicitly selected fixed compact trial ZIP. No downloads."""
import argparse,hashlib,io,json,os
from pathlib import Path,PurePosixPath
import subprocess,sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

KITS={
 "gemini-content": ("23d1e227a55fd6823d93d86035cc5e3c693711f7cdf66f3de7dc81ac857af85c",35491,
                    "gemini_content_trial.py"),
 "classifier-csv": ("24701cb7fc46a4c160bdc3c3a8a40142bfbd1fbfcbe7d515238a3a7c31f21358",14443,
                     "classifier_file_trial.py"),
}

def verify_archive(kind, raw):
    pin,size,script=KITS[kind]
    if len(raw)!=size or hashlib.sha256(raw).hexdigest()!=pin:
        raise ValueError("archive does not match the selected reviewed pin")
    return script

def check(kind, output):
    if kind=="classifier-csv":
        expected=[{"case":f"{v}-{case}-{kind}.csv","exit":int(kind=="roc" and case!="ordinary")}
                  for v in ("1.9.1","1.10.0") for case in ("ordinary","binary64-boundary","large-integer")
                  for kind in ("roc","confusion")]
        return output=={"comparisons":12,"accepted":8,"rejected":4,"results":expected}
    expected={"3.11.1":"681035447778df4ccd7866cc4d9f201faf16fa43506175080f22417875e85336",
              "3.12.0":"7583c3a0f756a3de93befc0fd2ac3b376cc888e572eb82a884f8463083dbe1fd"}
    return isinstance(output,list) and len(output)==2 and {r["version"]:r["capture_sha256"] for r in output}==expected and all(r["incorrect_native"]==18 and r["accepted_adapted"]==18 for r in output)

def run(kind,path):
    with Path(path).open("rb") as f:
        raw=f.read(KITS[kind][1]+1)
    script=verify_archive(kind,raw)
    with TemporaryDirectory(prefix="compact-trial-") as temp,ZipFile(io.BytesIO(raw)) as z:
        seen=set()
        for info in z.infolist():
            name=PurePosixPath(info.filename)
            if name.is_absolute() or ".." in name.parts or len(name.parts)!=1 or info.filename in seen or info.is_dir():
                raise ValueError("unexpected pinned archive file roster")
            seen.add(info.filename)
            if info.file_size>1000000:raise ValueError("unexpected size")
            (Path(temp)/info.filename).write_bytes(z.read(info))
        env={k:v for k,v in os.environ.items() if not k.startswith("PYTHON")}
        proc=subprocess.run([sys.executable,"-E","-S","-B",str(Path(temp)/script)],cwd=temp,env=env,capture_output=True,text=True,timeout=30)
        if proc.returncode!=0:raise ValueError("trial returned nonzero")
        result=json.loads(proc.stdout)
        if not check(kind,result):raise ValueError("trial result differs from approved receipt")
        return {"kit":kind,"sha256":KITS[kind][0],"matched":True,"receipt":result}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("kit",choices=KITS);p.add_argument("zip")
    a=p.parse_args()
    try:r=run(a.kit,a.zip)
    except (OSError,ValueError,KeyError,TypeError,subprocess.TimeoutExpired) as e:p.exit(2,f"Trial unavailable: {e}\n")
    print(json.dumps(r,sort_keys=True))

