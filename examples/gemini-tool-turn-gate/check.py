"""Three pinned actual CLI receipts on one captured Gemini request sequence."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
extract=runpy.run_path(str(ROOT/"examples/sqlite-restore-delivery/check.py"))["extract"]
CUE=("cuetax","7aaee9c06cda7049a5965754c3bbdb6ebddadbcc","fe504fa717eea1a1ce4bbafd0a74e5b62f26b890ccdc7f3b8b5cc6cb6e68a783")
HANDOFF=("handoffcut","f813ad241fa6bf9fa019244509aa32ae50c028c3","0fc57b2d5bb1a8c83241d0ec0ec028a0591f53b863b01e8442480525cdba9bdd")
ROSTER={"max_declarations":1,"groups":[{"required":True,"names":["lookup"]}]}
DECLARATIONS=[{"name":"lookup","description":"Look up a fictional value.",
    "parameters_json_schema":{"type":"object","properties":{"value":{"type":"string"}},"required":["value"]},
    "response_json_schema":{"additionalProperties":True,"type":"object"}}]


def text(role,*parts):return {"role":role,"parts":[{"text":p} for p in parts]}


POLICY={"request_count":2,"systemInstruction":text("user","Fictional scope: echo only.")}

TURN={"schema":"handoffcut.turn-prefix.v1",
      "initial":[text("user","first"),text("model","mid"),text("user","second")],
      "continuation":[{"role":"model","parts":[{"functionCall":{"name":"lookup","args":{"value":"x"}}}]},
          {"role":"user","parts":[{"functionResponse":{"name":"lookup","response":{"result":{"echo":"x"}}}}]}]}


def require(ok,message):
    if not ok:raise ValueError(message)


def write(path,value):
    data=json.dumps(value,sort_keys=True,separators=(",",":")).encode()
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def invoke(script,args,cwd,opt):
    # Keep the exact pinned script directory importable while disabling
    # inherited Python environment and site packages.
    p=subprocess.run([sys.executable,"-E","-s","-S","-B"]+(["-O"] if opt else [])+
                     [str(script),*map(str,args)],cwd=cwd,capture_output=True,timeout=30)
    require(p.returncode in (0,1,2),"unexpected CLI exit")
    return p.returncode,json.loads(p.stdout) if p.stdout else None


def trial(cue_zip,handoff_zip,capture_path):
    def unique(pairs):
        result={}
        for key,value in pairs:
            require(key not in result,"duplicate capture member")
            result[key]=value
        return result
    with Path(capture_path).open("rb") as stream:
        data=stream.read(2*1024*1024+1)
    require(len(data)<=2*1024*1024,"capture budget")
    capture=json.loads(data.decode("utf8"),object_pairs_hook=unique)
    require(isinstance(capture,dict) and set(capture)=={"sdk","httpx2","rows","network_requests"}
            and capture["sdk"]=="3.12.0" and capture["httpx2"]=="2.18.2"
            and type(capture["network_requests"]) is int and capture["network_requests"]==0
            and isinstance(capture["rows"],list) and len(capture["rows"])==24,
            "incomplete native fixture")
    rows=capture["rows"]
    for row in rows:
        require(isinstance(row,dict) and set(row)=={"mode","typed","description_changed","policy","fictional_tool_calls","requests"}
                and row["mode"] in ("sync","async")
                and type(row["typed"]) is bool and type(row["description_changed"]) is bool
                and row["policy"] in ("approved","changed","missing")
                and type(row["fictional_tool_calls"]) is int and row["fictional_tool_calls"]==1
                and isinstance(row["requests"],list) and len(row["requests"])==2,
                "invalid native fixture record")
    require(len({(r["typed"],r["description_changed"],r["mode"],r["policy"]) for r in rows})==24,
            "duplicate fixture condition")
    samples=[(f'{r["mode"]}-{"typed" if r["typed"] else "dict"}-{"changed" if r["description_changed"] else "approved"}-{r["policy"]}',
              r["requests"],[int(r["description_changed"])]*2,int(not r["typed"]),{"approved":0,"changed":1,"missing":2}[r["policy"]]) for r in rows]
    exact=next(r["requests"] for r in rows if r["typed"] and not r["description_changed"] and r["mode"]=="sync" and r["policy"]=="approved")
    second=copy.deepcopy(exact);second[1]["tools"][0]["functionDeclarations"][0]["description"]="injected fixture drift"

    second_policy=copy.deepcopy(exact);second_policy[1]["systemInstruction"]["parts"][0]["text"]="injected policy drift"
    missing_policy=copy.deepcopy(exact);del missing_policy[1]["systemInstruction"]
    samples+=[("synthetic_second_declaration_change",second,[0,1],0,0),
              ("synthetic_missing_second_request",exact[:1],[0],2,2),
              ("synthetic_second_policy_change",second_policy,[0,0],0,1),
              ("synthetic_missing_second_policy",missing_policy,[0,0],0,2)]

    out=[]
    with TemporaryDirectory(prefix="gemini-turn-gate-") as td:
        root=Path(td);cue=extract(cue_zip,root,CUE);handoff=extract(handoff_zip,root,HANDOFF)
        r=root/"roster.json";a=root/"declarations.json";t=root/"turn.json";capture_file=root/"captured.json"
        rp=write(r,ROSTER);ap=write(a,DECLARATIONS);tp=write(t,TURN);pol=root/"policy.json";pp=write(pol,POLICY)
        for opt in (False,True):
            for name,requests,expected_declarations,expected_turn,expected_policy in samples:
                results=[]
                for request in requests:
                    write(capture_file,request)
                    code,res=invoke(cue/"pilots/tool-roster-budget/declaration_receipt.py",
                        [r,a,capture_file,"--require-roster-sha256",rp,"--require-declaration-sha256",ap],root,opt)
                    require(res is not None and res["roster_matches"] and not res["dispatch_authorized"],
                            "unexpected declaration control")
                    results.append(code)
                write(capture_file,{"requests":[request["contents"] for request in requests]})
                code,res=invoke(handoff/"turn_prefix_receipt.py",
                    [t,capture_file,"--require-contract-sha256",tp],root,opt)
                require(results==expected_declarations and code==expected_turn,"combined fixture differs "+name)
                require((res is not None and res["matched"])==(code==0),"unexpected turn receipt")
                turn_code=code
                write(capture_file,{"requests":requests})
                code,res=invoke(cue/"pilots/tool-roster-budget/system_instruction_receipt.py",
                    [pol,capture_file,"--require-contract-sha256",pp],root,opt)
                require(code==expected_policy and res is not None and not res["dispatch_authorized"]
                        and res["matched"]==(code==0),"system instruction receipt differs "+name)
                out.append({"case":name,"optimized":opt,"declaration_exits":results,"turn_exit":turn_code,
                            "policy_exit":code,"matched":results==[0,0] and turn_code==0 and code==0,"dispatch_authorized":False})
        # Do not repair or silently re-pin any approval.
        require(hashlib.sha256(r.read_bytes()).hexdigest()==rp and hashlib.sha256(a.read_bytes()).hexdigest()==ap
                and hashlib.sha256(t.read_bytes()).hexdigest()==tp and hashlib.sha256(pol.read_bytes()).hexdigest()==pp,"approval changed")
    return {"rows":out,"matched":sum(row["matched"] for row in out),
            "blocked":sum(not row["matched"] for row in out),
            "declaration_checks":sum(len(row["declaration_exits"]) for row in out)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("cuetax_zip",type=Path);p.add_argument("handoffcut_zip",type=Path)
    p.add_argument("--capture",type=Path,default=HERE/"captured.json")
    a=p.parse_args()
    print(json.dumps(trial(a.cuetax_zip,a.handoffcut_zip,a.capture),sort_keys=True,indent=2))


if __name__=="__main__":main()
