"""Build a reproducible small archive from one reviewed source ZIP."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_STORED

PIN="1394fe01988317a29b3a01eebe81f326a5d811d376b5409f43ce1ffb76b21e79"
COMMIT="273f0255028d59f0a116263f6d642341429719a4"
FILES=("LICENSE","OCR-BOX-SEARCH.md","ocr-box-demo.json","ocr_box_search.py","ocr_box_search_native.py","ocr_box_search_benchmark.py","test_ocr_box_search.py","ocr-box-native-observed.json","ocr-box-benchmark-observed.json")


def build(source,out):
    raw=source.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PIN:raise ValueError("source ZIP pin mismatch")
    import io
    with ZipFile(io.BytesIO(raw)) as src, out.open("xb") as dest, ZipFile(dest,"w",compression=ZIP_STORED) as result:
        for filename in FILES:
            info=ZipInfo(filename,(2020,1,1,0,0,0));info.create_system=3;info.external_attr=0o100644<<16
            result.writestr(info,src.read(f"byteboundary-{COMMIT}/{filename}"))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("source",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args();build(a.source,a.output)
