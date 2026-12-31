"""Fictional native writer/PCM fixture controls for the three-CLI gate."""
import argparse,hashlib,io,json,struct,tempfile
from pathlib import Path
from check import verify,sha,PINS

def word(changed):
    from docx import Document
    d=Document();p=d.add_paragraph();p.add_run("Reviewed ");r=p.add_run("copy")
    d.add_comment(r,text="Please verify",author="Fixture")
    if changed:p.text=p.text
    b=io.BytesIO();d.save(b);return b.getvalue()

def pdf(changed):
    from pypdf import PdfWriter,PdfReader
    from pypdf.generic import NameObject
    w=PdfWriter();w.add_blank_page(180,120)
    w.root_object[NameObject("/PageLayout")]=NameObject("/TwoPageLeft")
    w.root_object[NameObject("/PageMode")]=NameObject("/UseOutlines")
    b=io.BytesIO();w.write(b)
    if not changed:return b.getvalue()
    r=PdfReader(io.BytesIO(b.getvalue()));w=PdfWriter();w.add_page(r.pages[0]);out=io.BytesIO();w.write(out);return out.getvalue()

def wav(changed):
    def chunk(n,b):return n+struct.pack("<I",len(b))+b+b"\0"*(len(b)%2)
    fmt=chunk(b"fmt ",struct.pack("<HHIIHH",1,1,48000,96000,2,16))
    data=chunk(b"data",struct.pack("<4h",0,1,2,3))
    bext=bytearray(602);struct.pack_into("<QH",bext,338,4600+int(changed),1)
    body=b"WAVE"+fmt+chunk(b"bext",bext)+data
    return b"RIFF"+struct.pack("<I",len(body))+body

def run(archives):
    with tempfile.TemporaryDirectory(prefix="文件复验 ") as d:
        root=Path(d);source={k:f(False) for k,f in (("docx",word),("pdf",pdf),("wav",wav))}
        changed={k:f(True) for k,f in (("docx",word),("pdf",pdf),("wav",wav))}
        rows=[]
        for kind,raw in source.items():
            a=root/("approved "+kind+"."+kind);a.write_bytes(raw)
            rows.append({"kind":kind,"approved":a.name,"delivered":"delivered "+kind+"."+kind,"approved_sha256":sha(raw)})
        c=root/"contract.json";c.write_text(json.dumps({"version":1,"pairs":rows}),encoding="utf-8");pin=sha(c.read_bytes())
        cases=[]
        for target in ("exact","docx","pdf","wav","all","unavailable"):
            expected=[]
            for row in rows:
                k=row["kind"];raw=changed[k] if target in (k,"all") else source[k]
                path=root/row["delivered"];path.write_bytes(b"not a PDF" if target=="unavailable" and k=="pdf" else raw)
                expected.append(2 if target=="unavailable" and k=="pdf" else int(target in (k,"all")))
            before={p.name:p.read_bytes() for p in root.iterdir()}
            r=verify(archives,c,pin)
            if [x["exit"] for x in r["pairs"]]!=expected or r["exit"]!=max(expected):raise ValueError("unexpected composite result")
            if before!={p.name:p.read_bytes() for p in root.iterdir()}:raise ValueError("receiver changed files")
            cases.append({"case":target,**r})
        try:verify(archives,c,"0"*64)
        except ValueError:pass
        else:raise ValueError("wrong contract digest accepted")
        return {"cases":cases,"wrong_contract_pin_refused":True,"all_fixture_files_unchanged":True}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for kind in PINS:p.add_argument("--"+kind+"-source",type=Path,required=True)
    a=p.parse_args();print(json.dumps(run({k:getattr(a,k+"_source") for k in PINS}),sort_keys=True,indent=2))
