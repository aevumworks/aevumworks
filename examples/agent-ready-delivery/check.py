"""Compose pinned readiness, artifact receipt and graph commit using only fictional tasks."""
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
HANDOFF=("handoffcut","ae7d5eb96a509e3353b159e33d3267b88c0daa2a","743bdb0cef10a9cfd44ac433518a8f442905dba8bc0702b3e2a0fcb9bba0f5b6")
ROWS=[{"id":k,"status":s,"dependencies":d} for k,s,d in [
    ("prepare","closed",[]),("report","open",["prepare"]),("review","open",["report"]),
    ("archive","open",["review"]),("independent","open",[]),("blocked","blocked",[])]]
COSTS={"prepare":1,"report":3,"review":5,"archive":7,"independent":4,"blocked":100}
PAYLOAD=b'{"id":"report","total":17}\n'


def require(condition,message):
    if not condition:raise ValueError(message)


def save(path,obj):
    raw=json.dumps(obj,sort_keys=True,separators=(",",":")).encode()
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def tok(s):return {k:s[k] for k in ("store_id","revision","sha256")}


def trial(batch_zip,handoff_zip):
    with tempfile.TemporaryDirectory(prefix="agent-ready-delivery-") as tmp:
        root=Path(tmp);batch=extract(batch_zip,root,BATCH);handoff=extract(handoff_zip,root,HANDOFF)
        initial=root/"initial.json";save(initial,ROWS)
        contract=root/"contract.json"
        cpin=save(contract,{"version":1,"inputs":[{"id":"report","artifacts":[{"path":"report.json","kind":"json","identity_key":"id","expected_sha256":hashlib.sha256(PAYLOAD).hexdigest()}]}]})
        results=[]
        for name, model in [("exact",(0,0,0,0,1)),("missing",(0,1,None,0,0)),("wrong_bytes",(0,1,None,0,0)),
                            ("changed_plan",(1,None,None,0,0)),("stale_revision",(1,None,None,0,0)),
                            ("race_after_artifact",(0,0,1,0,0))]:
            here=root/name;here.mkdir();stage=here/"stage";stage.mkdir()
            if name!="missing":(stage/"report.json").write_bytes(PAYLOAD if name!="wrong_bytes" else b'{"id":"report","total":71}\n')
            before={p.name:p.read_bytes() for p in stage.iterdir()}
            db=here/"graph.sqlite";request=here/"request.json";approved=here/"approved.json";delivery=here/"delivery.json"
            proposal=here/"proposal.json"
            def invoke(script,*args):
                # Use only explicitly pinned code and temporary local fixtures.
                p=subprocess.run([sys.executable,"-E","-s","-S","-B",str(script),*map(str,args)],cwd=here,capture_output=True,timeout=30)
                require(p.returncode in (0,1,2),"unexpected CLI exit")
                return p.returncode,json.loads(p.stdout)
            def graph(*args):return invoke(handoff/"task_graph_store.py",*args)
            def project(snap):
                save(request,{"expected":tok(snap),"costs":COSTS})
                code,report=invoke(handoff/"task_ready_plan.py",db,request)
                require(code==0,"projection unavailable")
                return report
            def accept(snap,report):
                pin=save(approved,{"snapshot":snap,"costs":COSTS})
                save(delivery,report)
                return invoke(handoff/"task_ready_acceptance.py",approved,delivery,"--require-approved-sha256",pin)[0]
            code,snap=graph("init",db,initial);require(code==0,"create failed")
            first=project(snap)
            require([r["id"] for r in first["ready"]]==["report","independent"],"initial queue differs")
            if name=="changed_plan":first["ready"][0]["priority"]+=2
            if name=="stale_revision":
                changed=[{**r,"status":"in_progress"} if r["id"]=="report" else r for r in ROWS]
                save(proposal,{"expected":tok(snap),"proposed":changed})
                require(graph("commit",db,proposal)[0]==0,"competing fixture update failed")
            code,current=graph("read",db);require(code==0,"read failed")
            ready_gate=accept(current,first);artifact_gate=commit=None
            if ready_gate==0:
                require(first["ready"][0]["id"]=="report","wrong top ready task")
                artifact_gate,receipt=invoke(batch/"batchreceipt.py","--verify-stage","--contract",contract,"--stage",stage,"--require-contract-sha256",cpin)
                if artifact_gate==0:
                    require(receipt["artifacts_match"] and not receipt["producer_executed"],"invalid artifact receipt")
                    if name=="race_after_artifact":
                        changed=[{**r,"status":"in_progress"} if r["id"]=="report" else r for r in ROWS]
                        save(proposal,{"expected":tok(current),"proposed":changed})
                        require(graph("commit",db,proposal)[0]==0,"competing fixture update failed")
                    save(proposal,{"expected":tok(current),"proposed":[{**r,"status":"closed"} if r["id"]=="report" else r for r in ROWS]})
                    commit,_=graph("commit",db,proposal)
            code,settled=graph("read",db);require(code==0,"final read failed")
            fresh=project(settled)
            fresh_gate=accept(settled,fresh)
            ids=[r["id"] for r in fresh["ready"]]
            advanced=int("review" in ids)
            require((ready_gate,artifact_gate,commit,fresh_gate,advanced)==model,"different acceptance result")
            # A previous exact projection cannot be used after a successful close.
            old_after_close=accept(settled,first) if commit==0 else None
            if commit==0:require(old_after_close==1 and ids==["review","independent"],"stale plan or successor")
            require(before=={p.name:p.read_bytes() for p in stage.iterdir()},"stage changed")
            results.append({"case":name,"ready_gate":ready_gate,"artifact_gate":artifact_gate,
                            "commit":commit,"fresh_gate":fresh_gate,"ready_ids":ids,
                            "revision":settled["revision"],"prior_plan_after_close":old_after_close})
        # No producer or actual task dispatch was performed; only explicitly fictional state was changed.
        return {"cases":results,"accepted_close_count":sum(r["commit"]==0 for r in results),
                "stage_bytes_unchanged":True,"actual_dispatch":False}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("batch_zip");p.add_argument("handoff_zip");a=p.parse_args()
    print(json.dumps(trial(a.batch_zip,a.handoff_zip),sort_keys=True,indent=2))
