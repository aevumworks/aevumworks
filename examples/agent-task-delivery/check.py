"""Actual BatchReceipt and HandoffCut CLI composition on fictional local tasks."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[2]
extract=runpy.run_path(str(ROOT/"examples/sqlite-restore-delivery/check.py"))["extract"]
BATCH=("batchreceipt","e4578d28fd94b1450baedabc3699272048d4879f","fbb826aa0aff4b7461642e7acf10d46b2b950d7293e8fb964f915d545422a954")
HANDOFF=("handoffcut","a043601edbebaa5158c8a873c87333369a18b8d7","ff132579f2ff54bfeb335be82bd5d58acecac5604d8fe4384831836776569b7c")
APPROVED={"a.json":b'{"id":"a","total":17}\n',"b.json":b'{"id":"b","total":71}\n'}
INITIAL=[{"id":"prepare","status":"closed","dependencies":[]},
         {"id":"deliver","status":"open","dependencies":["prepare"]}]
PROPOSED=[INITIAL[0],{**INITIAL[1],"status":"closed"}]

def require(condition,message):
    if not condition:raise ValueError(message)

def save(path,obj):
    data=json.dumps(obj,sort_keys=True,separators=(",",":")).encode()
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()

def token(state):return {k:state[k] for k in ("store_id","revision","sha256")}

def invoke(argv,cwd,optimized):
    prefix=[sys.executable,"-I","-S","-B"]+(["-O"] if optimized else [])
    p=subprocess.run(prefix+list(map(str,argv)),cwd=cwd,capture_output=True,timeout=30)
    require(p.returncode in (0,1,2),"unexpected CLI exit")
    return p.returncode,json.loads(p.stdout) if p.stdout else None

def trial(batch_zip,handoff_zip):
    with tempfile.TemporaryDirectory(prefix="agent-task-delivery-") as td:
        root=Path(td);batch=extract(batch_zip,root,BATCH);handoff=extract(handoff_zip,root,HANDOFF)
        contract=root/"contract.json"
        pin=save(contract,{"version":1,"inputs":[{"id":name[0],"artifacts":[{"path":name,"kind":"json","identity_key":"id","expected_sha256":hashlib.sha256(data).hexdigest()}]} for name,data in APPROVED.items()]})
        initial=root/"initial.json";save(initial,INITIAL)
        results=[]
        for optimized in (False,True):
            for name,expected_first,expected_final,expected_commit,closed in (
                    ("exact",0,0,0,True),
                    ("missing",1,None,None,False),
                    ("wrong_bytes",1,None,None,False),
                    ("extra",1,None,None,False),
                    ("wrong_contract_pin",2,None,None,False),
                    ("changed_after_first_check",0,1,None,False),
                    ("stale_graph_revision",0,0,1,False),
                    ("wrong_store",0,0,1,False)):
                case=root/(name+("-opt" if optimized else "-normal"));case.mkdir()
                stage=case/"stage";stage.mkdir()
                for artifact,data in APPROVED.items():
                    if name=="missing" and artifact=="b.json":continue
                    (stage/artifact).write_bytes(data if name!="wrong_bytes" or artifact!="b.json" else b'{"id":"b","total":17}\n')
                if name=="extra":(stage/"other.txt").write_text("fictional extra")
                db=case/"graph.sqlite"
                def graph(*args):
                    return invoke([handoff/"task_graph_store.py",*args],case,optimized)
                status,snapshot=graph("init",db,initial);require(status==0,"init failed")
                expected=token(snapshot)
                if name=="wrong_store":
                    status,foreign=graph("init",case/"other.sqlite",initial)
                    require(status==0,"foreign init failed")
                    expected=token(foreign)
                proposal=case/"proposal.json"
                save(proposal,{"expected":expected,"proposed":PROPOSED})
                def verify():
                    return invoke([batch/"batchreceipt.py","--verify-stage","--contract",contract,
                                   "--stage",stage,"--require-contract-sha256","0"*64 if name=="wrong_contract_pin" else pin],
                                  case,optimized)
                first,b1=verify();require(first==expected_first,"unexpected first receiver check")
                if first==0:
                    require(b1["artifacts_match"] and not b1["producer_executed"],"wrong verification mode")
                if name=="changed_after_first_check":
                    (stage/"b.json").write_bytes(b'{"id":"b","total":10}\n')
                if name=="stale_graph_revision":
                    mutation=case/"competing.json"
                    save(mutation,{"expected":token(snapshot),"proposed":[INITIAL[0],{**INITIAL[1],"status":"in_progress"}]})
                    require(graph("commit",db,mutation)[0]==0,"competing commit failed")
                # The explicit policy in this demonstration rechecks a quiet stage
                # before submitting the already authorized proposal. It is not
                # an atomic cross-resource transaction and does not retry.
                final=commit=None
                before={p.name:p.read_bytes() for p in stage.iterdir()}
                if first==0:
                    final,b2=verify();require(final==expected_final,"unexpected final receiver check")
                    if final==0:
                        require(b2["artifacts_match"] and not b2["producer_executed"],"wrong final check")
                        commit,_=graph("commit",db,proposal)
                require((final,commit)==(expected_final,expected_commit),"unexpected admission outcome")
                code,settled=graph("read",db)
                require(code==0 and next(r for r in settled["graph"] if r["id"]=="deliver")["status"]==("closed" if closed else ("in_progress" if name=="stale_graph_revision" else "open")),"unexpected settled graph")
                require(settled["revision"]==int(closed or name=="stale_graph_revision"),"unexpected graph revision")
                require(before=={p.name:p.read_bytes() for p in stage.iterdir()},"receiver files changed")
                results.append({"case":name,"optimized":optimized,"first_verification":first,"final_verification":final,"graph_commit":commit,"closed":closed,"settled_revision":settled["revision"]})
        return {"results":results,"closed_count":sum(r["closed"] for r in results),
                "artifact_verifications":sum(1+(r["final_verification"] is not None) for r in results),
                "commit_attempts":sum(r["graph_commit"] is not None for r in results),
                "stage_bytes_unchanged_by_gate":True,"producer_executed":False}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("batch_zip",type=Path);p.add_argument("handoff_zip",type=Path);a=p.parse_args()
    print(json.dumps(trial(a.batch_zip,a.handoff_zip),sort_keys=True,indent=2))
