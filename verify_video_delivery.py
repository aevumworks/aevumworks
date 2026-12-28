"""Offline three-project trial: identify incomplete/wrong clips, approve, freeze, verify."""
import argparse
import hashlib
import io
import json
from pathlib import Path,PurePosixPath
import shutil
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile,BadZipFile

PINS={
    "batchreceipt":("ac71b47391537fdc3edcb96e6c0d27e01ce29320","55cd8dc70a96c31c43daae7e202fa555cd9d57570d44ea2758fa2eebe0fc35b3"),
    "cadencewitness":("b33ef9969027a4b41b71f2b5f0741d68182e7960","66cb9cb52259a012539db7be6d46401c736ef44e5c00b558f9ac06652ad4910b"),
    "packreceipt":("8116cd5800b6837a18d63fcc9fc5a52aab26272d","cd817758cdab98d5c988d59bed5178305f084fb0b716587e173af2c7db0f8785"),
}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def extract(name,path,dest):
    rev,pin=PINS[name]
    with path.open("rb") as f:raw=f.read(16*1024*1024+1)
    if len(raw)>16*1024*1024 or hashlib.sha256(raw).hexdigest()!=pin:raise ValueError("wrong source ZIP")
    prefix=name+"-"+rev
    with ZipFile(io.BytesIO(raw)) as z:
        files=z.infolist()
        if len(files)>4096 or sum(x.file_size for x in files)>128*1024*1024:raise ValueError("ZIP expansion budget")
        seen=set()
        for f in files:
            p=PurePosixPath(f.filename)
            if p.is_absolute() or not p.parts or p.parts[0]!=prefix or any(x in (".","..") or ":" in x or "\\" in x for x in p.parts) or stat.S_ISLNK(f.external_attr>>16) or f.filename.casefold() in seen:
                raise ValueError("unexpected archive member")
            seen.add(f.filename.casefold())
        z.extractall(dest)
    return dest/prefix

def run(cwd,args,expected):
    p=subprocess.run([sys.executable,"-E","-S","-B",*map(str,args)],cwd=cwd,capture_output=True,timeout=90)
    if p.returncode!=expected:raise ValueError(f"unexpected CLI exit {p.returncode}, expected {expected}")
    return p.stdout

def trial(paths):
    with TemporaryDirectory(prefix="video-delivery-trial-") as d:
        root=Path(d);source=root/"source";source.mkdir()
        batch,cadence,pack=[extract(n,p,source) for n,p in zip(PINS,paths)]
        ref=root/"reference";original=root/"original";assembly=root/"assembly";recipient=root/"recipient"
        for p in (ref,original,assembly,recipient):p.mkdir()
        ids=["001","002","003"];names=["镜头 "+i+".mp4" for i in ids]
        for color,name in zip(("red","blue","green"),names):
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",f"color=c={color}:s=64x48:r=4:d=1",
              "-c:v","libx264","-crf","0","-pix_fmt","yuv420p",str(ref/name)],check=True,capture_output=True,timeout=30)
        original_ref={n:sha(ref/n) for n in names}
        inventory=root/"inventory.json"
        inventory.write_text(json.dumps({"version":1,"inputs":[{"id":i,"artifacts":[{"path":n,"kind":"nonempty"}]} for i,n in zip(ids,names)]}),encoding="utf-8")
        timeline=root/"timeline.json"
        timeline.write_text(json.dumps([{"id":i,"reference":n,"candidate":n,"reference_sha256":original_ref[n]} for i,n in zip(ids,names)]),encoding="utf-8")
        inventory_pin=sha(inventory);timeline_pin=sha(timeline)
        shutil.copyfile(ref/names[0],original/names[0])
        shutil.copyfile(ref/names[0],original/names[1])
        original_before={p.name:sha(p) for p in original.iterdir()}
        def count(stage,code):
            run(batch,["batchreceipt.py","--verify-stage","--contract",inventory,"--stage",stage,"--require-contract-sha256",inventory_pin],code)
            return code
        def slots(stage,code):
            return json.loads(run(cadence,["timeline_batch_receipt.py",timeline,ref,stage,"--require-manifest-sha256",timeline_pin],code))["input_ids_by_status"]
        first=count(original,1);a=slots(original,2)
        if a!={"matches":["001"],"differs":["002"],"unverified":["003"]}:raise ValueError("initial slot verdict mismatch")
        # The fixture explicitly authorizes repairing only the two identified
        # slots from its invented, independent source, in a new assembly.
        for i,n in zip(ids,names):shutil.copyfile((original if i in a["matches"] else ref)/n,assembly/n)
        second=count(assembly,0);b=slots(assembly,0)
        if b!={"matches":ids,"differs":[],"unverified":[]}:raise ValueError("repaired slot verdict mismatch")
        manifest=root/"accepted.json"
        run(pack,["-m","packreceipt","scan",assembly,"--out",manifest,"--label","accepted-fixture"],0)
        approved_pin=sha(manifest)
        for n in names:shutil.copyfile(assembly/n,recipient/n)
        def verify(label,code):
            run(pack,["-m","packreceipt","verify",manifest,recipient,"--require-manifest-sha256",approved_pin,
                      "--html",root/(label+".html")],code)
            return code
        good=verify("exact",0)
        shutil.copyfile(assembly/names[0],recipient/names[1])
        bad=verify("replaced",1)
        if original_before!={p.name:sha(p) for p in original.iterdir()} or original_ref!={n:sha(ref/n) for n in names}:raise ValueError("source changed")
        if sha(inventory)!=inventory_pin or sha(timeline)!=timeline_pin:raise ValueError("approval changed")
        return {"initial_inventory_exit":first,"initial_video_slots":a,"repaired_inventory_exit":second,
                "repaired_video_slots":b,"recipient_exact_exit":good,"recipient_replaced_exit":bad,
                "independent_sources_unchanged":True,"synthetic_only":True}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("batchreceipt_zip",type=Path);p.add_argument("cadencewitness_zip",type=Path);p.add_argument("packreceipt_zip",type=Path)
    a=p.parse_args()
    try:r=trial([a.batchreceipt_zip,a.cadencewitness_zip,a.packreceipt_zip])
    except (ValueError,OSError,AssertionError,subprocess.SubprocessError,BadZipFile) as e:
        p.exit(2,"Trial unavailable or verdict mismatch: "+str(e)+"\n")
    print(json.dumps(r,sort_keys=True))
if __name__=="__main__":main()
