"""Build a reproducible small archive from one reviewed source ZIP."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_STORED

PIN="d819997c703bd4e9ca8160293f9e74e1ef1ec4a6d7edf7dd0ef3dc367e8e18b9"
COMMIT="08fd83b449c35f0f2426299ed7318b921572bd9d"
FILES=("CAUSAL-PREFIX-RECEIPT.md","LICENSE","causal-prefix-demo.json","causal_prefix_receipt.py","try_causal_prefix.py")


def build(source,out):
    raw=source.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PIN:raise ValueError("source ZIP pin mismatch")
    import io
    with ZipFile(io.BytesIO(raw)) as src, out.open("xb") as dest, ZipFile(dest,"w",compression=ZIP_STORED) as result:
        for filename in FILES:
            info=ZipInfo(filename,(2020,1,1,0,0,0));info.create_system=3;info.external_attr=0o100644<<16
            result.writestr(info,src.read(f"digitwitness-{COMMIT}/{filename}"))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("source",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args();build(a.source,a.output)
