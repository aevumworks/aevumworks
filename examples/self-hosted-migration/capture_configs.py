"""Repeat the two official Compose config-only fixture captures."""
import hashlib,json,os
from pathlib import Path
import shutil,subprocess,sys,tempfile

ROOT=Path(__file__).resolve().parent
PIN="cf2713394ca63900da5d00e0be12045634cea93a504e1ab2f2ae24eed7f2d359"


def main(binary):
    binary=Path(binary).resolve(strict=True)
    if hashlib.sha256(binary.read_bytes()).hexdigest()!=PIN:raise ValueError("binary hash mismatch")
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        shutil.copyfile(ROOT/"compose-model.json",root/"compose-model.json")
        rows=[]
        for name in ("personal","restored"):
            r=subprocess.run([str(binary),"-p",name,"-f",str(root/"compose-model.json"),"config","--format","json"],
                             cwd=root,env={"HOME":str(root),"PATH":os.defpath,"DOCKER_HOST":"unix://"+str(root/"absent.sock")},
                             capture_output=True,check=True,timeout=20)
            if r.stdout!=(ROOT/(name+".json")).read_bytes():raise ValueError("native capture differs")
            rows.append({"case":name,"sha256":hashlib.sha256(r.stdout).hexdigest()})
        print(json.dumps({"compose":"v5.8.1","binary_sha256":PIN,"captures":rows},sort_keys=True))


if __name__=="__main__":main(sys.argv[1])
