"""Pinned two-library RAG handoff consumer, fictional explicit capture only."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[2]
# Same independently checked ZIP extraction used by the existing restore trial.
extract=runpy.run_path(str(ROOT/"examples/sqlite-restore-delivery/check.py"))["extract"]
PACK=("packreceipt","3e4bb895fa398fef4cada09dff285245fc71b5c8","f2499bac7c29e57708628bdbe3be244727af5851977fd03ef3bd4de0861deaab")
RANK=("ranklineage","ad3124309c5ba9a91d02f6d77fed454c825e3c42","a19633ed83e611fa385881840f2f0fb0af1e2105dc1e415fadd2881a3cd8e282")

def require(condition,message):
    if not condition:raise ValueError(message)

def save(path,obj):
    raw=json.dumps(obj,sort_keys=True,separators=(",",":")).encode()
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()

def invoke(cmd,cwd,optimized):
    prefix=[sys.executable,"-I","-S","-B"]
    if optimized:prefix.append("-O")
    # Source execution deliberately selects only the pinned local directory.
    cmd=[*prefix,*cmd]
    proc=subprocess.run(cmd,cwd=cwd,capture_output=True,timeout=30)
    require(proc.returncode in (0,1,2),"unexpected CLI status")
    return proc.returncode,json.loads(proc.stdout) if proc.stdout else None

def trial(pack_zip,rank_zip):
    with tempfile.TemporaryDirectory(prefix="rag-evaluation-") as td:
        root=Path(td)
        pack=extract(pack_zip,root,PACK);rank=extract(rank_zip,root,RANK)
        # Stable chunk IDs are generated from the approved source/window roster,
        # never inferred from identical text or the received source labels.
        approved=[]
        for doc,n in (("A",4),("B",4),("C",1),("D",1)):
            for i in range(n):
                approved.append({"source_id":doc,"window":i,"input_ids":[11,12],
                                 "offset_mapping":[[i*2,i*2+1],[i*2+1,i*2+2]]})
        registry=[{"id":r["source_id"]+"."+str(r["window"]),"source_id":r["source_id"]} for r in approved]
        ground={"k":3,"chunks":registry,"queries":[{"id":"query","relevant_source_ids":["A","B","C"]}]}
        approved_file=root/"approved-windows.json";truth_file=root/"truth.json"
        ap=save(approved_file,approved);tp=save(truth_file,ground)
        ranking=[x["id"] for x in registry]
        swapped=[{**r,"source_id":{"A":"B","B":"A"}.get(r["source_id"],r["source_id"])} for r in approved]
        shifted=[{**approved[0],"offset_mapping":[[0,2],[2,3]]},*approved[1:]]
        low=["D.0","A.0","B.0"]+[c for c in ranking if c not in {"D.0","A.0","B.0"}]
        cases=[
            ("complete",approved,ranking,0,0,True,"1/3","1"),
            ("short",approved,ranking[:3],0,1,False,"1/3",None),
            ("wrong_owner",swapped,ranking,1,None,False,None,None),
            ("offset_shift",shifted,ranking,1,None,False,None,None),
            ("unknown_chunk",approved,["missing",*ranking[1:]],0,2,False,None,None),
            ("low_document_coverage",approved,low,0,0,False,"2/3","2/3"),
        ]
        out=[]
        # -I to ignore environment paths, then explicitly add the pinned
        # source before importing the actual PackReceipt CLI.
        pcmd=["-c","import sys;sys.path.insert(0,sys.argv.pop(1));from packreceipt.__main__ import main;raise SystemExit(main())",str(pack)]
        for optimized in (False,True):
            for name,rows,ranked,expected_p,expected_r,expected_admitted,cr,dr in cases:
                delivered=root/"delivered.json";ranking_file=root/"ranking.json"
                save(delivered,rows);save(ranking_file,{"queries":[{"id":"query","ranked_chunk_ids":ranked}]})
                before={p:p.read_bytes() for p in (approved_file,truth_file,delivered,ranking_file)}
                p,p_report=invoke(pcmd+["overflow-window-review",str(approved_file),str(delivered),"--require-approved-sha256",ap],
                                  root,optimized)
                require(p==expected_p,"unexpected provenance verdict")
                r=None;metrics=None
                if p==0:
                    r,r_report=invoke([str(rank/"retrieval_document_receipt.py"),str(truth_file),str(ranking_file),
                                       "--require-approved-sha256",tp],root,optimized)
                    if r in (0,1):metrics=r_report["queries"][0]
                require(r==expected_r,"unexpected ranking verdict")
                chunk=metrics["chunk_slot_document_recall"] if metrics else None
                doc=metrics["unique_document_recall"] if metrics else None
                admitted=p==0 and r==0 and doc is not None and Fraction(doc)>=1
                require((admitted,chunk,doc)==(expected_admitted,cr,dr),"unexpected selected policy")
                require(all(path.read_bytes()==data for path,data in before.items()),"input changed")
                out.append({"case":name,"optimized":optimized,"provenance_exit":p,"score_exit":r,
                            "score_published":metrics is not None,"admitted":admitted,
                            "chunk_slot_document_recall":chunk,"unique_document_recall":doc})
        return {"cases":out,"source_unchanged":True,"policy":"three distinct documents, exact recall >=1","rank_invocations":sum(r["score_exit"] is not None for r in out)}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pack_zip",type=Path);p.add_argument("rank_zip",type=Path);a=p.parse_args()
    print(json.dumps(trial(a.pack_zip,a.rank_zip),sort_keys=True,indent=2))
