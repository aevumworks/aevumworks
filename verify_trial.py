"""Run one explicitly selected, exact pinned Aevum source ZIP trial locally.

Does not download anything. Only reviewed fixed source snapshots are
accepted. Python flags do not make execution a sandbox.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, BadZipFile

def _judge_result(code, matching, findings, numeric):
    if code == 2:return {"exit":2,"output":None}
    return {"exit":code,"output":{"matched":code==0,
        "request":{"expected_rows":2,"matched":not findings,"matching_rows":matching,"findings":findings},
        "numeric":numeric}}


# This reviewed local program uses the exact pinned PackReceipt fixture
# generator and public CLI, not a model, remote service, or candidate script.
GGUF_TRIAL_PROGRAM = r'''
import hashlib,json,subprocess,sys
from pathlib import Path
from tempfile import TemporaryDirectory
from examples.public_gguf_header_replay import fixture
from packreceipt.gguf_header_review import inspect_bytes

with TemporaryDirectory(prefix="gguf-trial-") as td:
    p=Path(td)
    baseline=fixture()
    summary=inspect_bytes(baseline,len(baseline))
    pin=summary["header_sha256"]
    good=p/"complete.gguf";good.write_bytes(baseline)
    header=p/"header.gguf";header.write_bytes(baseline[:summary["header_bytes"]])
    overlap=p/"overlap.gguf";overlap.write_bytes(fixture(0))
    unaligned=p/"unaligned.gguf";unaligned.write_bytes(fixture(17))
    outside=p/"outside.gguf";outside.write_bytes(fixture(64))
    truncated=p/"truncated.gguf";truncated.write_bytes(baseline[:20])
    headers=["--declared-file-size",str(len(baseline)),"--require-header-sha256"]
    cases=[
        ("complete",[str(good)]),
        ("overlap",[str(overlap)]),
        ("unaligned",[str(unaligned)]),
        ("outside",[str(outside)]),
        ("truncated",[str(truncated)]),
        ("exact_header_only",[str(header),*headers,pin]),
        ("wrong_header_pin",[str(header),*headers,"0"*64]),
        ("header_as_complete_file",[str(header)]),
        ("full_file_as_header",[str(good),*headers,pin]),
    ]
    before={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in p.iterdir()}
    rows=[]
    for name,args in cases:
        result=subprocess.run([sys.executable,"-E","-S","-B","-m","packreceipt","gguf-header-review",*args],capture_output=True,timeout=15)
        data=json.loads(result.stdout) if result.returncode==0 else None
        rows.append({"case":name,"exit":result.returncode,"payload_bytes":data["declared_tensor_payload_bytes"] if data else None,"scope":data["scope"] if data else None})
    after={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in p.iterdir()}
    print(json.dumps({"verdict_count":len(rows),"input_unchanged":before==after,"cases":rows}))
'''

RANK_DESIGN_TRIAL_PROGRAM=r'''import io,json,itertools
from exact_rank_intervals import assess
from rankdiff import load_rows
# A exceeds B by one point at both shared starts.
source="model,stage,phase,episode,warmup_ticks,score\nA,x,blind,r0,0,1\nA,x,blind,r1,1,3\nB,x,blind,r0,0,0\nB,x,blind,r1,1,2\n"
rows=load_rows(io.StringIO(source))
result=assess(rows)
reversed_result=assess(dict(reversed(list(rows.items()))))
a=[sum(x) for x in itertools.product([1,3],repeat=2)]
b=[sum(x) for x in itertools.product([0,2],repeat=2)]
def count(pairs):
    out={"A":[0,0],"B":[0,0]}
    for x,y in pairs:
        out["A"][int(y>x)]+=1
        out["B"][int(x>y)]+=1
    return {m:[str(n) for n in ns] for m,ns in out.items()}
oracle={"independent":count(itertools.product(a,b)),"paired":count(zip(a,b))}
assert all({m:stats["rank_counts"] for m,stats in result[k].items()}==v for k,v in oracle.items())
print(json.dumps({"row_order_invariant":result==reversed_result,"oracle":oracle,
    "independent":result["independent"],"paired":result["paired"],
    "ordered_draws_per_model":result["ordered_draws_per_model"],
    "independent_denominator":result["independent_denominator"],"paired_denominator":result["paired_denominator"]}))
'''

BATCH_ROSTER_TRIAL_PROGRAM=r'''
import csv,hashlib,json,subprocess,sys
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def cli(*args):
    return subprocess.run([sys.executable,"-E","-S","-B","batchreceipt.py",*map(str,args)],
                          capture_output=True,timeout=30)
with TemporaryDirectory(prefix="batch-roster-trial-") as td:
    root=Path(td);table=root/"approved.csv";contract=root/"approved.json"
    ids=[f"REQ-{i:05d}" for i in range(50000)]
    roster=json.dumps(ids,separators=(",",":"))
    with table.open("w",encoding="utf8",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["input_id","path","kind","jsonl_identity_key","expected_jsonl_ids_json"])
        writer.writerow(["batch","results.jsonl","jsonl","custom_id",roster])
    table_pin=sha(table)
    refused=cli("--compile-contract",table,"--out",contract)
    default_refused=refused.returncode==2 and not contract.exists()
    compiled=cli("--compile-contract",table,"--out",contract,"--csv-field-limit",len(roster))
    if compiled.returncode:raise RuntimeError("approved contract compilation failed")
    pin=sha(contract)
    compiled_exact=json.loads(contract.read_bytes())["inputs"][0]["artifacts"][0]["expected_jsonl_ids"]==ids
    count_only=root/"count-only.json"
    count_only.write_text(json.dumps({"version":1,"inputs":[{"id":"batch","artifacts":[
        {"path":"results.jsonl","kind":"jsonl","expected_rows":len(ids)}]}]}),encoding="utf8")
    cases=[]
    for name,values in (("reordered",list(reversed(ids))),("missing_and_duplicate",ids[:-1]+[ids[0]])):
        stage=root/name;stage.mkdir();artifact=stage/"results.jsonl"
        with artifact.open("w",encoding="utf8",newline="\n") as stream:
            for value in values:stream.write(json.dumps({"custom_id":value},separators=(",",":"))+"\n")
        before=sha(artifact)
        with artifact.open(encoding="utf8") as stream:observed=Counter(json.loads(line)["custom_id"] for line in stream)
        oracle=observed==Counter(ids)
        simple=cli("--verify-stage","--contract",count_only,"--stage",stage,"--require-contract-sha256",sha(count_only))
        exact=cli("--verify-stage","--contract",contract,"--stage",stage,"--require-contract-sha256",pin)
        d=json.loads(exact.stdout)
        cases.append({"case":name,"count_only_exit":simple.returncode,"roster_exit":exact.returncode,
                      "roster_status":d["inputs"][0]["artifacts"][0]["status"],
                      "oracle_matched":oracle,"artifact_unchanged":sha(artifact)==before,
                      "producer_executed":d["producer_executed"]})
    print(json.dumps({"ids":len(ids),"field_characters":len(roster),"default_refused_without_output":default_refused,
                      "compiled_exact":compiled_exact,"approval_unchanged":sha(table)==table_pin and sha(contract)==pin,
                      "cases":cases}))
'''

NORMALIZATION_SPAN_TRIAL_PROGRAM = r'''import hashlib,json,subprocess,sys
from pathlib import Path
from tempfile import TemporaryDirectory
with TemporaryDirectory(prefix="normalization-trial-") as td:
    d=Path(td);source=d/"original.txt";query=d/"query.txt";rows=[]
    cases=[("compatibility_partial","ﬃ fi ffi","fi","NFKC"),
           ("canonical_reorder","a\u0315\u0300 a\u0300\u0315","à","NFC"),
           ("whole_composed","e\u0301 é","é","NFC"),
           ("isolated_scalar_not_whole_text","e\u0301","e","NFC"),
           ("wrong_source_pin","ﬃ fi ffi","fi","NFKC")]
    unchanged=True
    for name,text,q,form in cases:
        s=text.encode();v=q.encode();source.write_bytes(s);query.write_bytes(v)
        pin=hashlib.sha256(s).hexdigest() if name!="wrong_source_pin" else "0"*64
        p=subprocess.run([sys.executable,"-E","-S","-B","normalization_span_receipt.py",str(source),str(query),"--form",form,"--require-source-sha256",pin],capture_output=True,timeout=10)
        r=json.loads(p.stdout) if p.returncode==0 else None
        rows.append({"case":name,"exit":p.returncode,"spans":r["spans"] if r else None,"normalized_hits":r["normalized_hits"] if r else None,"unmapped_hits":r["unmapped_hits"] if r else None})
        unchanged=unchanged and source.read_bytes()==s and query.read_bytes()==v
    print(json.dumps({"case_count":len(rows),"input_unchanged":unchanged,"cases":rows}))
'''

JSON_ENUM_TRIAL_PROGRAM = r'''import hashlib,json,subprocess,sys
from pathlib import Path
from tempfile import TemporaryDirectory
source=b'{"properties":{"a/b":{"enum":[9007199254740993,1e-400,42.00,true]}}}'
variants=[("exact",source),("equivalent",source.replace(b"42.00",b"4.2e1")),
          ("rounded",source.replace(b"9007199254740993",b"9007199254740992").replace(b"1e-400",b"0")),
          ("boolean_to_number",source.replace(b"true",b"1")),("missing",b"{}"),("wrong_pin",source)]
with TemporaryDirectory(prefix="enum-trial-") as td:
    root=Path(td);a=root/"approved.json";b=root/"received.json";a.write_bytes(source)
    pin=hashlib.sha256(source).hexdigest();cases=[]
    for label,raw in variants:
        b.write_bytes(raw)
        p=subprocess.run([sys.executable,"-E","-S","-B","json_enum_receipt.py",str(a),str(b),"--require-approved-sha256",pin if label!="wrong_pin" else "0"*64,"--pointer","/properties/a~1b/enum"],capture_output=True,timeout=10)
        r=json.loads(p.stdout)["arrays"][0] if p.returncode in (0,1) else None
        cases.append({"case":label,"exit":p.returncode,"status":r["status"] if r else None,"changed_indices":r.get("changed_indices") if r else None,"unchanged":a.read_bytes()==source and b.read_bytes()==raw})
    print(json.dumps({"cases":cases}))
'''

PERSONAL_ARCHIVE_TRIAL_PROGRAM=r"""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
from tempfile import TemporaryDirectory
demo=Path("examples/photo-xmp-demo")
plan=demo/"approved.json"
plan_pin="6b58c2bf903b12e295707c9af2ec22338fcb4676e72945b0846cca6c1ccb56ca"
html=Path("examples/html-fragment-observed.json")
html_pin="256e4cfa28627065b42055011d61a2fc5e05f604e3ff6566a40bad7417452c96"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot(root):return {str(p.relative_to(root)):sha(p) for p in root.rglob("*") if p.is_file()}
assert sha(plan)==plan_pin and sha(html)==html_pin
original=snapshot(demo)
def invoke(module,*args):
    q=subprocess.run([sys.executable,"-E","-S","-B","-m",module,*map(str,args)],capture_output=True,timeout=20)
    return q.returncode,json.loads(q.stdout)
photos=[]
with TemporaryDirectory(prefix="personal-archive-") as tmp:
    for name,code in (("intact",0),("swapped_sidecars",1),("missing_sidecar",1)):
        root=Path(tmp)/name;shutil.copytree(demo,root)
        a=root/"A/IMG.jpg.xmp";b=root/"B/IMG.jpg.xmp"
        if name=="swapped_sidecars":
            aa,bb=a.read_bytes(),b.read_bytes();a.write_bytes(bb);b.write_bytes(aa)
        if name=="missing_sidecar":a.unlink()
        before=snapshot(root)
        status,r=invoke("examples.photo_xmp_pair_receipt",root,plan,"--require-plan-sha256",plan_pin)
        assert status==code and len(r["rows"])==2 and before==snapshot(root)
        photos.append({"case":name,"exit":status,"photo_matches":[x["photo_matches"] for x in r["rows"]],
          "sidecar_matches":[x["sidecar_matches"] for x in r["rows"]]})
status,r=invoke("examples.html_fragment_replay","--captured",html,"--require-capture-sha256",html_pin)
assert status==0
links=[{"case":x["case"],"exit":x["exit"]} for x in r["cases"]]
assert len(links)==12 and snapshot(demo)==original and sha(html)==html_pin
timedemo=Path("examples/photo-time-demo");timeplan=timedemo/"plan.json"
timepin="0a48883eb03202cee69ece43e77c2ee07ae109fab388a70c48252e52365f82f0"
assert sha(timeplan)==timepin
timed_before=snapshot(timedemo);times=[]
for name,code in (("exact",0),("date_only",1),("shift",1)):
    status,r=invoke("examples.photo_capture_time_receipt",timedemo/(name+".png"),timeplan,"--require-plan-sha256",timepin,"--reader","container")
    assert status==code
    delta=r["observed_instant"]["epoch_ns"]-r["approved_instant"]["epoch_ns"] if r["observed_instant"] is not None else None
    times.append({"case":name,"exit":status,"different_fields":r["different_fields"],"offset_from_approved_ns":delta})
assert snapshot(timedemo)==timed_before
print(json.dumps({"photos":photos,"html_links":links,"photo_capture_times":times,"source_fixtures_unchanged":True,"native_pandoc_runs_this_trial":0,"native_photo_encodes_this_trial":0}))
"""

RESEARCH_DELIVERY_TRIAL_PROGRAM = r"""
import json, subprocess, sys
result=subprocess.run([sys.executable,"-E","-S","-B","-m","examples.research_delivery_trial"],capture_output=True,timeout=90)
if result.returncode!=0:raise RuntimeError("research gate trial unavailable")
print(json.dumps({"cases":json.loads(result.stdout)}))
"""

def _research_case(name,code,approved=True,received=True,delivery=True,notebook=True,draws=True):
    if code==2:return {"scenario":name,"exit":code}
    return {"scenario":name,"exit":code,"gates":{"approved_roster":approved,
        "received_roster":received,"delivery_matches":delivery,
        "notebook_evidence_matches":notebook,"draw_blocks_distinct":draws}}

MODEL_INPUT_TRIAL_PROGRAM = r"""import json
from examples.try_model_input_review import trial
r=trial()
print(json.dumps({"cases":[{"weights":x["weights"],"runtime":x["runtime"],"exit":x["exit"],"weight_status":x["report"]["weights"]["status"],"runtime_status":x["report"]["runtime"]["status"]} for x in r["cases"]],"wrong_approval_exit":r["wrong_approval_exit"],"trial_ok":r["trial_ok"]},sort_keys=True))
"""

CATALOG={
    "packreceipt-model-input":{
        "repository":"packreceipt","commit":"7547a5b348fd33302f808d5679a7af8ab4b0521f",
        "sha256":"5622a19b6bebf4488eacb5c06755dea54ebcb17371aee6d738469fa5df5c852c",
        "args":["-c",MODEL_INPUT_TRIAL_PROGRAM],
        "expect":{"cases":[{"weights":w,"runtime":r,"exit":2 if "unavailable" in (ws,rs) else 1 if "mismatch" in (ws,rs) else 0,"weight_status":ws,"runtime_status":rs}
            for w,ws in (("correct","match"),("swapped","mismatch"),("invalid_pin","unavailable"))
            for r,rs in (("correct","match"),("retained","mismatch"),("invalid_metadata","unavailable"))],
            "wrong_approval_exit":2,"trial_ok":True},
    },
    "packreceipt-research-delivery":{
        "repository":"packreceipt","commit":"9ef762962c16e89213542ad174ebaae9c31280e3",
        "sha256":"38d339bb1d26922239e15d1a144092c40d7baf2ea27517291effcfbeebb836ad",
        "args":["-c",RESEARCH_DELIVERY_TRIAL_PROGRAM],
        "expect":{"cases":[
            _research_case("valid",0),
            _research_case("wrong_contract_pin",2),
            _research_case("wrong_companion_source",2),
            _research_case("stale_notebook",1,delivery=False,notebook=False),
            _research_case("repeated_draws",1,delivery=False,draws=False),
            _research_case("changed_attachment",1,delivery=False),
            _research_case("missing_result",1,received=False,delivery=False),
            _research_case("missing_notebook",1,received=False,delivery=False,notebook=False),
            _research_case("missing_samples",1,received=False,delivery=False,draws=False),
            _research_case("stale_before_freeze",1,notebook=False),
            _research_case("repeated_before_freeze",1,draws=False),
            _research_case("missing_before_freeze",1,approved=False,received=False),
        ]},
    },
    "batchreceipt-personal-archive":{
        "repository":"batchreceipt","commit":"041fc8fffbc3eb1cdb802b9bfe11460249a3c624",
        "sha256":"a21b1c1f026016f2020030947d33b1f46c295597a3e4dc5d980eadccb075f4cd",
        "args":["-c",PERSONAL_ARCHIVE_TRIAL_PROGRAM],
        "expect":{"photos":[{"case":"intact","exit":0,"photo_matches":[True,True],"sidecar_matches":[True,True]},
            {"case":"swapped_sidecars","exit":1,"photo_matches":[True,True],"sidecar_matches":[False,False]},
            {"case":"missing_sidecar","exit":1,"photo_matches":[True,True],"sidecar_matches":[False,True]}],
            "html_links":[{"case":n,"exit":c} for n,c in (("unprefixed",0),("prefix_mixed",1),("prefix_repaired",0),("unicode_encoded",0),("unicode_prefixed",0),("duplicate_id",1),("wrong_existing",1),("wrong_target_text",1),("case_diff",1),("missing_link",1),("bad_escape",2),("wrong_pin",2))],
            "photo_capture_times":[{"case":"exact","exit":0,"different_fields":[],"offset_from_approved_ns":0},
                {"case":"date_only","exit":1,"different_fields":["offset_time_original","subsec_time_original"],"offset_from_approved_ns":None},
                {"case":"shift","exit":1,"different_fields":["offset_time_original"],"offset_from_approved_ns":46800000000000}],
            "source_fixtures_unchanged":True,"native_pandoc_runs_this_trial":0,"native_photo_encodes_this_trial":0},
    },
    "cadencewitness-staged-pcm":{
        "repository":"cadencewitness","commit":"92d70500202b5b49ac8a9f23defa2e981ca22cd5",
        "sha256":"1ef79c0c24403de4cc24d11c9406291531bcb3eb424ee82abefeac37fdee1d9e",
        "args":["try_staged_pcm_wav.py"],
        "expect":{"trial_ok":True,"case_count":10,"api_called":False,"input_references_unchanged":True,
                  "cases":[{"case":name,"destination_exists":exists,"prior_retained":retained,"producer_success":success,
                            "receipt_exit":code,"temporary_files_removed":True}
                           for name,exists,retained,success,code in (
                           ("direct_partial",True,False,False,1),("split_success",True,False,True,0),
                           ("cancel_existing",True,True,False,0),("cancel_absent",False,False,False,2),
                           ("producer_close_failed",True,True,False,0),("odd_bytes",True,True,False,0),
                           ("missing_terminal",True,True,False,0),("empty_terminal",True,True,False,0),
                           ("replace_failed",True,True,False,0),("oversize",True,True,False,0))]},
    },
    "digitwitness-stacked-histogram":{
        "repository":"digitwitness","commit":"3e00d081789c6874d192313fce87d521cb05a65b",
        "sha256":"2a75e6f182d7b0847f1be72668a28445e9e01fde64105a5474f6de70f03b02c8",
        "args":["try_stacked_histogram.py"],
        "expect":{"versions":2,"native_plots_this_run":0,"files_unchanged":True,
                  "summary":[{"matplotlib":version,"charts":40,"wrong_charts":24,"wrong_patches":264,"negative_extents":36}
                             for version in ("3.10.8","3.11.2")],
                  "cases":[{"matplotlib":version,"case":name,"exit":code,"changed_patch_count":changed}
                           for version in ("3.10.8","3.11.2") for name,code,changed in (
                           ("none",0,0),("positive",1,12),("negative",1,12),("per_bin",1,9),("zero",0,0),
                           ("reordered",0,0),("missing",1,0),("duplicate",1,0),("wrong_pin",2,None))]},
    },
    "ranklineage-unit-invariance":{
        "repository":"ranklineage","commit":"8f0855f93b63091a23bfb33db691764c2fd322a4",
        "sha256":"b6f1f4e51d64fd97877f34face2d58b864affcd3202d428b30ab2d9f508d5000",
        "args":["try_unit_invariance.py"],
        "expect":{"versions":2,"model_fits_this_run":0,"files_unchanged":True,
                  "cases":[{"sklearn":version,"case":name,"exit":code,"rank_matches":rank,"changed_ids":changed}
                           for version in ("1.8.0","1.9.1") for name,code,rank,changed in (
                           ("axis0_0_default",0,True,[]),
                           ("axis0_7_default",int(version=="1.9.1"),version=="1.8.0",["0","1","2"] if version=="1.9.1" else []),
                           ("axis0_7_low_tol",0,True,[]),
                           ("axis1_7_default",int(version=="1.9.1"),version=="1.8.0",["0","1","3"] if version=="1.9.1" else []),
                           ("axis1_7_explicit_units",0,True,[]),
                           ("reordered",0,True,[]),("missing",1,True,[]),("rank_only",1,False,[]),("wrong_pin",2,None,None))]},
    },
    "digitwitness-literal-replace":{
        "repository":"digitwitness","commit":"97eceacc6e555345db25cb7955f1a7c1b81e916e",
        "sha256":"fa993cd4aab674fdde2c84036f1ac8856d295084eee8de15796944add3ac7a8f",
        "args":["try_literal_replace.py"],
        "expect":{"versions":2,"native_dataframes_this_run":0,"files_unchanged":True,
                  "cases":[{"pandas":version,"case":name,"exit":code,"changed_ids":changed}
                           for version in ("2.2.3","3.1.2") for name,code,changed in (
                           ("zero_sensitive",0,[]),("zero_insensitive",1,["0","1","11","2","3","4","5","8","9"]),
                           ("escaped_newline",1,["0","1","11","2","3","4","5","8","9"]),
                           ("literal_backref",0,[]),("backref_error",2,None),("ordinary_insensitive",0,[]),
                           ("reordered",0,[]),("missing",1,[]),("wrong_pin",2,None))]},
    },
    "digitwitness-duration-unit":{
        "repository":"digitwitness","commit":"66eada9c99e4501965db853febb9de3cc0521b5b",
        "sha256":"c84c1e22ae153bcc3da774d10fa8030e1d2375caee03d089a2ca4ebb479d57fd",
        "args":["try_duration_unit.py"],
        "expect":{"versions":2,"native_serializations_this_run":0,"inputs_unchanged":True,
                  "cases":[{"pydantic":version,"case":name,"exit":code,"different":changed}
                           for version in ("2.13.4","2.14.4") for name,code,changed in (
                           ("seconds-builtin-adapter",0,[]),("seconds-builtin-model",0,[]),
                           ("seconds-subclass-adapter",0,[]),("seconds-subclass-model",0,[]),
                           ("milliseconds-builtin-adapter",0,[]),("milliseconds-builtin-model",0,[]),
                           ("milliseconds-subclass-adapter",1,[str(i) for i in range(1,12)]),
                           ("milliseconds-subclass-model",1,[str(i) for i in range(1,12)]),
                           ("missing",1,[]),("reordered",1,[]),("duplicate-row",2,None),("wrong-pin",2,None))]},
    },
    "ranklineage-exact-endpoint":{
        "repository":"ranklineage","commit":"88d5071947c203d49f72884125a6bbe1d2ee5312",
        "sha256":"846a9c9798d107fcc671fe9dee5604ffb1be0896fad7f2d296d6651c5800c523",
        "args":["try_lars_exact_delivery.py"],
        "expect":{"trial_ok":True,"native_model_fits":0,"files_unchanged":True,
                  "cases":[{"case":name,"exit":code,"status":("match","different","unavailable")[code],
                            "prediction_accepted":pred,"normal_equation_accepted":normal,
                            "missing":missing,"order_changed":order}
                           for name,code,pred,normal,missing,order in (
                           ("exact",0,True,True,[],False),
                           ("orthogonal_wrong",1,False,True,[],False),
                           ("missing",1,None,None,[2],False),
                           ("reordered",1,None,None,[],True),
                           ("duplicate",2,None,None,None,None),
                           ("wrong_pin",2,None,None,None,None),
                           ("rank_deficient",2,None,None,None,None),
                           ("fractional_endpoint",0,True,True,[],False))]},
    },
    "byteboundary-token-ids":{
        "repository":"byteboundary","commit":"5201a5c0f510997fb176c6fa12dd60439a886d9b",
        "sha256":"d1c7d427f169a62ff2155037f762528540ad37dd6c6e5d4e0f3bb37f79f53e22",
        "args":["examples/try_token_id_delivery.py"],
        "expect":{"trial_ok":True,"native_tokenizers_executed":0,"files_unchanged":True,
                  "cases":[{"case":name,"exit":code,"status":("match","different","unavailable")[code],
                            "id_changes":ids,"text_changes":texts,"order_changed":order,"missing":missing}
                           for name,code,ids,texts,order,missing in (
                           ("exact",0,[],[],False,[]),
                           ("id_changed",1,[0],[],False,[]),
                           ("text_changed",1,[],[0],False,[]),
                           ("reordered",1,[],[],True,[]),
                           ("omitted",1,[],[],False,[2]),
                           ("duplicate",2,None,None,None,None),
                           ("wrong_pin",2,None,None,None,None))]},
    },
    "batchreceipt-docx-controls":{
        "repository":"batchreceipt","commit":"7b5e81f06f6cba4de9abcb1a3003e3076ba66fb6",
        "sha256":"f67bedd9f2b65e9c20fac9961d9f83206495b3345ec6d29ba53ce72908c4bfd1",
        "args":["-m","examples.try_docx_content_control_batch"],
        "expect":{"demo_ok":True,"producer_executed":False,"fixtures_unchanged":True,
                  **{name:{"exit":code,"jobs":[{"id":ident,"status":status} for ident,status in
                       [("exact-A","match"),("exact-B","match"),("lost-editability","different"),
                        ("wrong-template","different"),("missing","missing"),("empty","empty"),
                        ("ambiguous","unavailable")][:count]]}
                     for name,code,count in (("exact",0,2),("differences",1,6),("unavailable",2,7))}},
    },
    "ranklineage-parameter-grid":{
        "repository":"ranklineage","commit":"5486776ed8a55967079241fc56079c2d4581fe35",
        "sha256":"f0309fd38df7a2fb9593661b5186f6381b73bccad8987e6153d7794c59ce1319",
        "args":["try_parameter_grid.py"],
        "expect":{"approved_sha256":"167ad2608d341de5602e8ca123231c4dd95da890bac4cc32d0164b85f4840d4c",
                  "native_capture_pins":{"180":["1.8.0","f9a00cecc111daeb1feedb23f71bfe75b4a016423838cb17f825a744500ed2d0"],
                                         "191":["1.9.1","b94c1264228c7d5b9992f9f4cdbddd9cb5f1c62376bece516b4855e6c3f5ce22"]},
                  "outcomes":{name:{"exit":code,"report":None if code==2 else
                              {"accepted":code==0,"grid_size":7,"expected_queries":16,
                               "observed_queries":count,"missing_ids":missing,"extra_ids":extra,
                               "changed_ids":changed}}
                              for name,code,count,missing,extra,changed in (
                                  ("native-1.8.0",1,16,[],[],[f"index--{i}" for i in range(1,10)]),
                                  ("native-1.9.1",1,16,[],[],[f"index--{i}" for i in range(1,10)]),
                                  ("enumerated",0,16,[],[],[]),("reverse-ledger",0,16,[],[],[]),
                                  ("missing",1,15,["index--9"],[],[]),("extra",1,17,[],["unplanned"],[]),
                                  ("duplicate",2,0,[],[],[]),("stale-plan",2,0,[],[],[]))}},
    },
    "digitwitness-visual-chart":{
        "repository":"digitwitness","commit":"d1e99bc132f35d9448f1cab343f12c5fb67a2e9a",
        "sha256":"64ebe7341abd66baaa31ebe20b9f4d2f8c02fb65fd5d60a499a1e8efa166f4d8",
        "args":["try_visual_chart_review.py"],
        "expect":{"native_draws_this_run":0,"captures_unchanged":True,
                  "rows":[{"matplotlib":v,"case":name,"exit":code,"bad_ids":bad,"missing_ids":missing}
                          for v in ("3.11.0","3.11.2")
                          for name,code,bad,missing in (
                          ("captured-control",0,[],[]),("captured-wrong",1,["area","flow","pie"],[]),
                          ("only-flow",1,["flow"],[]),("only-area",1,["area"],[]),("only-pie",1,["pie"],[]),
                          ("reordered",0,[],[]),("missing",1,[],["pie"]),
                          ("wrong-pin",2,None,None),("duplicate",2,None,None),("wrong-kind",2,None,None))]},
    },
    "digitwitness-csv-left-join":{
        "repository":"digitwitness","commit":"118fae1d5dd799b2105462ea994d87df1565dce8",
        "sha256":"7b2c38413761472c19b1e90141b6b9f1449541e88c60db1464ea94d06b7bf75a",
        "args":["csv_left_join_trial.py"],
        "expect":{"rows":[{"name":name,"exit":code,"inputs_unchanged":True,
                           "report":None if code==2 else {"accepted":code==0,"expected_pairs":expected,
                             "observed_pairs":observed,"missing_occurrences":missing,"extra_occurrences":extra,
                             "inner":False,"nulls_match":nulls}}
                          for name,code,expected,observed,missing,extra,nulls in (
                           ("exact",0,5,5,0,0,True),("reordered",0,5,5,0,0,True),
                           ("same-count-wrong",1,5,5,1,1,True),("missing-duplicate",1,5,4,1,0,True),
                           ("empty-conflated",1,5,5,1,1,True),("numeric-coercion",1,5,5,1,1,True),
                           ("null-never",0,4,4,0,0,False),("stale-pin",2,None,None,None,None,True),
                           ("ambiguous-header",2,None,None,None,None,True))]},
    },
    "digitwitness-group-join":{
        "repository":"digitwitness","commit":"a72df612bfbc9d75a5357326ad5925ae883aac2d",
        "sha256":"51f347fd09680c6baec2e734705e39c816af7f29c24356ba44a413c001941944",
        "args":["try_group_join.py"],
        "expect":{"versions":2,"native_dataframes_this_run":0,"files_unchanged":True,
                  "cases":[{"pandas":version,"case":name,"exit":code,"changed_ids":changed}
                           for version in ("2.2.3","3.1.2") for name,code,changed in (
                           ("join",1,["row1","row2"]),("merge",0,[]),("reordered",0,[]),("missing",1,[]),("wrong_pin",2,None))]},
    },
    "ranklineage-percentage-error":{
        "repository":"ranklineage",
        "commit":"dfe2208d44647afd3232616c36fccaa5cf584de5",
        "sha256":"8f3b9c26ec6e69a801e3c488aeaa7a9bdbb89cf6dfacad6c4d1e48bbe6bbdcfa",
        "args":["try_percentage_error.py"],
        "expect":{"captured_seed":3,"rows":111,"models":3,"files_unchanged":True,"model_fits_this_run":0,
                  "cases":[{"case":name,"exit":code,"winners":winners} for name,code,winners in (
                      ("mape",0,["knn"]),("wape",0,["ridge"]),("floor",0,["knn"]),("reordered",0,["ridge"]),("missing",2,None),("wrong_pin",2,None))]},
    },
    "handoffcut-joint-components":{
        "repository":"handoffcut",
        "commit":"b2e6ecb8865e51be87c8bd22f7adaa27d79911db",
        "sha256":"1f6c275b590cf35ff667c19a47a409ee40fdc32a892103fbbc07d7ba490ae2ad",
        "runtime":"node",
        "args":["examples/try-joint-components.mjs"],
        "expect":{"trial_ok":True,"verdict_count":5,"connected_refusal":2,
                  "rows":[{"domains":n,"trial_count":2*n,"evidence_retained":retain,
                           "expected_optimum":2*n if retain else n,"actual_optimum":2*n if retain else n,
                           "independent_policy_correct":2*n if retain else n,"cli_exit":0 if retain else 1}
                          for n in (32,2048) for retain in (False,True)]},
    },
    "digitwitness-json-enum":{
        "repository":"digitwitness",
        "commit":"e93481ec21228fc415d332f03dd144b4f6ca141e",
        "sha256":"2311a8ca94e62e1eaffd59e4772cb5bc4b3ae36d51bd6d083080fb75c3e46723",
        "args":["-c",JSON_ENUM_TRIAL_PROGRAM],
        "expect":{"cases":[{"case":name,"exit":code,"status":status,"changed_indices":indices,"unchanged":True}
                            for name,code,status,indices in (
                                ("exact",0,"match",[]),("equivalent",0,"match",[]),
                                ("rounded",1,"different",[0,1]),("boolean_to_number",1,"different",[3]),
                                ("missing",1,"unavailable",None),("wrong_pin",2,None,None))]},
    },

    "byteboundary-normalization-span":{
        "repository":"byteboundary",
        "commit":"f38f149872a9c1303b70e572eca8e4b6e842ed69",
        "sha256":"b3db0de4f8fb504f03fd223989d8de81174150bbde1434425016ff367a3d20e8",
        "args":["-c",NORMALIZATION_SPAN_TRIAL_PROGRAM],
        "expect":{"case_count":5,"input_unchanged":True,"cases":[
            {"case":name,"exit":code,"spans":spans,"normalized_hits":hits,"unmapped_hits":unmapped}
            for name,code,spans,hits,unmapped in (
                ("compatibility_partial",0,[[4,6],[8,10]],3,1),
                ("canonical_reorder",0,[[6,9]],2,1),
                ("whole_composed",0,[[0,3],[4,6]],2,0),
                ("isolated_scalar_not_whole_text",0,[],0,0),
                ("wrong_source_pin",2,None,None,None))]},
    },
    "cadencewitness-wav-delivery":{
        "repository":"cadencewitness",
        "commit":"fd27f271ed94c49c5f24dad707e8e343dfb4ed21",
        "sha256":"1665ef2d73d9dcb36bc0d8464697ba9ab7d0fca155ce22dad200b7ebd12a0f50",
        "args":["try_wav_delivery.py"],
        "expect":{"trial_ok":True,"case_count":8,"cases":[
            {"case":name,"exit":code,"matched":matched,"exact_mono_sample_repeat":repeat}
            for name,code,matched,repeat in (
                ("correct_delivery",0,True,False),
                ("twice_each_mono_sample",1,False,True),
                ("same_duration_changed_sample",1,False,False),
                ("same_samples_wrong_rate",1,False,False),
                ("two_channels_not_mono",1,False,False),
                ("truncated_pcm",2,None,None),
                ("missing_delivery",2,None,None),
                ("wrong_reference_approval",2,None,None))]},
    },
    "handoffcut-context-proposal":{
        "repository":"handoffcut",
        "commit":"a29ac258455c46727ddadd8f1e96253f3ad9f02e",
        "sha256":"cc4902ea398e471674246b94159c0cd0f0eb007c83b33da204ad9724e7eee332",
        "args":["examples/try-context-proposal.py"],
        "expect":{"old_proposal_sha256":"0a59a84ca01d6096e503d1f5686b85b226f8923fcf76fb4a49432889e04f7ef3","new_proposal_sha256":"2185aa721573e324376f3a17f622bf602604f5b6933a83bce4bc59639e74e2e3",
                  "old_proposal_preserved":True,"explicit_new_approval_required":True,"execution_authorized":False,
                  "cases":[{"case":case,"exit":code} for case,code in (
                    ("propose",0),("proposal_cannot_overwrite",2),("missing_approval",2),("stale_source",2),
                    ("new_proposal",0),("old_approval_does_not_apply",2),("explicit_new_approval",0),
                    ("independent_verification",0),("old_roster_refused",1))]},
    },
    "ranklineage-statistical-evidence":{
        "repository":"ranklineage",
        "commit":"690bb5cf0fba523d8363ce9aa88dd14b703b0519",
        "sha256":"72f3527261ba197ff763e0f07f59afffa4c433c62fc0a06796fa83135ad53b20",
        "args":["try_statistical_evidence.py"],
        "expect":{"scope":"captured_native_no_install_acceptance_trial","large_csv":False,"cli_invocations":5,
                  "cases":[{"case":case,"exit":code,"verdict":verdict} for case,code,verdict in (
                      ("native_grouped_undersized",1,"reject"),("native_scalar_control",0,"pass"),
                      ("native_range_contiguous",0,"pass"),("native_range_halves",1,"reject"),
                      ("native_range_interleaved",0,"pass"))]},
    },
    "ranklineage-qdq":{
        "repository":"ranklineage",
        "commit":"5c8ba571b627c9cae2e9bd736671d5886b7f6170",
        "sha256":"2630544f64dfc83f934fe875077df2fc825c9390e8f705130b6d4a2a95d668e3",
        "args":["try_qdq_topk.py"],
        "expect":{"cli_invocations":12,"scope":"fictional_no_install_acceptance_trial","cases":[
            {"case":"one_step_membership_change","conformant":True,
             "verdicts":{"none":"pass","membership":"reject","order":"reject"}},
            {"case":"same_membership_reordered","conformant":True,
             "verdicts":{"none":"pass","membership":"pass","order":"reject"}},
            {"case":"strict_gap_control","conformant":True,
             "verdicts":{"none":"pass","membership":"pass","order":"pass"}},
            {"case":"incorrect_engine_output","conformant":False,
             "verdicts":{"none":"reject","membership":"reject","order":"reject"}}]},
    },
    "handoffcut-multipart-scope":{
        "repository":"handoffcut",
        "commit":"4b9e583322f5aa4d185c6a2a6da038cfae99c20d",
        "sha256":"f47c33441011fc0a3bea6dbb64dff5d8e115989b9ed6632bbb131570fa80e491",
        "args":["examples/try-multipart-file-range.py"],
        "expect":{"source_bytes":27,"selected_offset":13,"selected_bytes":14,
                  "source_and_contract_unchanged":True,"synthetic_mime_only":True,
                  "verdicts":{"approved_remaining":0,"unexpected_whole":1,"same_length_wrong_slice":1,
                              "duplicate_selected":1,"missing_file":1,"wrong_purpose":1,
                              "out_of_bounds":2,"wrong_contract_pin":2}},
    },
    "batchreceipt-jsonl-roster":{
        "repository":"batchreceipt",
        "commit":"609564bcba45bdf89cd0a8b0ed6e1fcced7b016d",
        "sha256":"1d05dd14e0c360a62c989876f594c61451f341555694d07094138d207a2ac1f2",
        "args":["-c",BATCH_ROSTER_TRIAL_PROGRAM],
        "expect":{"ids":50000,"field_characters":600001,"default_refused_without_output":True,
                  "compiled_exact":True,"approval_unchanged":True,
                  "cases":[
                      {"case":"reordered","count_only_exit":0,"roster_exit":0,"roster_status":"ok",
                       "oracle_matched":True,"artifact_unchanged":True,"producer_executed":False},
                      {"case":"missing_and_duplicate","count_only_exit":0,"roster_exit":1,"roster_status":"wrong_jsonl_ids",
                       "oracle_matched":False,"artifact_unchanged":True,"producer_executed":False}]},
    },
    "ranklineage-paired":{
        "repository":"ranklineage",
        "commit":"586221cfeacf22a2a1cbabb2ba0b4c8d63f4f7ef",
        "sha256":"28509b55c6e66db75ab0de7a92ab32e6bf32cd809dbc3db4ad94ef6d624512c3",
        "args":["-c",RANK_DESIGN_TRIAL_PROGRAM],
        "expect":{"row_order_invariant":True, "ordered_draws_per_model":4,
                  "independent_denominator":"16","paired_denominator":"4",
                  "oracle":{"independent":{"A":["15","1"],"B":["5","11"]},
                            "paired":{"A":["4","0"],"B":["0","4"]}},
                  "independent":{"A":{"interval_90":[1,2],"rank_counts":["15","1"]},
                                 "B":{"interval_90":[1,2],"rank_counts":["5","11"]}},
                  "paired":{"A":{"interval_90":[1,1],"rank_counts":["4","0"]},
                            "B":{"interval_90":[2,2],"rank_counts":["0","4"]}}},
    },
    "handoffcut-first-action":{
        "repository":"handoffcut",
        "commit":"e114e0e96857eeccf6a5d83e4e5f574948631acb",
        "sha256":"d67cda27dba3a73e258b1713d4363c89015f3f4b90f8edd7a2b93323f61481a3",
        "args":["examples/try-first-action.py"],
        "expect":{"inputs_unchanged":True,"dispatch_authorized":False,"provider_calls":0,
                  "cases":[{"case":name,"exit":code,"matches":None if code==2 else code==0} for name,code in (
                    ("exact",0),("late_correction",1),("duplicate_correction",1),("wrong_argument",1),
                    ("wrong_type",1),("reformatted_arguments",1),("wrong_request",1),("wrong_call",1),
                    ("wrong_tool",1),("capture_incomplete",1),("wrong_pin",2),("duplicate_argument_key",2))]},
    },
    "handoffcut-turn-prefix":{
        "repository":"handoffcut",
        "commit":"5d904c0f5bdc4a05b97653cf1c425c42a842fc9e",
        "sha256":"af676b6a22b6fec86f718fb8762710341a43093198186bc0aedf25dcaddfe45a",
        "args":["examples/try-turn-prefix.py"],
        "expect":{"trial_ok":True,"verdict_count":10,"fictional_observations":True,
                  "live_requests":0,"dispatch_authorized":False,"input_unchanged":True,
                  "cases":[{"case":name,"exit":code,"first_matches":a,"continuation_matches":b}
                           for name,code,a,b in (
                    ("exact",0,True,True),("object_key_order",0,True,True),
                    ("merged_turns",1,True,False),("reordered_turns",1,True,False),
                    ("wrong_tool_arg_type",1,True,False),("wrong_tool_result",1,True,False),
                    ("missing_tool_result",1,True,False),("wrong_initial",1,False,True),
                    ("wrong_pin",2,None,None),("duplicate_json_member",2,None,None))]},
    },
    "cuetax-read-budget":{
        "repository":"cuetax",
        "commit":"ea9f2e56f351890b2c4e6503a6a3602e0e1272aa",
        "sha256":"e22f910f346c81a66111357fe515c7d9d6881376e38712bafc14e7ea3bed4164",
        "args":["-c","import runpy,sys,io,contextlib,json; sys.path.insert(0,'pilots/read-progress'); buf=io.StringIO(); cm=contextlib.redirect_stdout(buf); cm.__enter__(); runpy.run_path('pilots/read-progress/admission-replay.py',run_name='__main__'); cm.__exit__(None,None,None); print(json.dumps({'cases':json.loads(buf.getvalue())}))"],
        "expect":{"cases":[
            {"case":name,"status":{"calls":calls,"complete":complete,"covered_bytes":covered,
               "requests":requests,"required_bytes":256,"returned_bytes":returned},"verdicts":verdicts}
            for name,calls,complete,covered,requests,returned,verdicts in (
              ("pages",4,True,256,4,256,["admitted"]*4),
              ("micro_progress",8,False,8,12,8,["admitted"]*8+["call_budget"]*4+["request_budget"]*4),
              ("repeat_then_recover",6,True,256,7,384,["admitted"]*3+["no_progress_budget"]+["admitted"]*3),
              ("byte_budget",2,True,256,3,512,["admitted","admitted","return_byte_budget"]),
              ("outside",1,True,256,2,256,["outside_range","admitted"]))]},
    },
    "packreceipt-gguf": {
        "repository":"packreceipt",
        "commit":"f2a6683b0accfe4eb876e2f587c8e9bf491e1099",
        "sha256":"b5121a1e0bb4d2800e3e3aa9587e0dc0ade6308f1aafc72384ea1b2154353eff",
        "args":["-c",GGUF_TRIAL_PROGRAM],
        "expect":{"verdict_count":9,"input_unchanged":True,
                  "cases":[{"case":name,"exit":code,"payload_bytes":32 if code==0 else None,"scope":scope}
                     for name,code,scope in (
                       ("complete",0,"local_file_declared_extent"),("overlap",2,None),
                       ("unaligned",2,None),("outside",2,None),("truncated",2,None),
                       ("exact_header_only",0,"header_only_declared_extent"),
                       ("wrong_header_pin",2,None),("header_as_complete_file",2,None),
                       ("full_file_as_header",2,None))]},
    },
    "onsetwitness-voice-floor": {
        "repository":"onsetwitness",
        "commit":"c04455fd7c01da30e8493fc88923da3799ba0949",
        "sha256":"288a6f4e6f792123c08e670ec42b7a17db6afd12f8383a88863b05e78fe14813",
        "args":["replay_voice_floor.py"],
        "expect":{"actual_loopback":True,"model_called":False,
                  "legacy_audio_admissions":9,"guarded_audio_admissions":4,"legacy_terminal_admissions":4,
                  "outcomes":[{"label":label,"verdict":verdict} for label,verdict in (
                      ("A_before_interrupt","accepted"),("B_first_same_bytes","accepted"),
                      ("A_late_audio","stale_or_unknown_generation"),("A_late_terminal","stale_or_unknown_generation"),
                      ("wrong_owner","wrong_owner"),("B_gap","gap"),("B_repeat","duplicate"),
                      ("B_early_terminal","incomplete"),("B_second","accepted"),("B_third","accepted"),
                      ("B_correct_terminal","accepted"),("B_duplicate_terminal","closed"),("B_after_terminal","closed"))],
                  "interrupted_receipt":{"generation":1,"owner":"agent-A","accepted_chunks":1,
                    "accepted_bytes":64,"sha256":"f5a5fd42d16a20302798ef6ed309979b43003d2320d9f0e8ea9831a92759fb4b",
                    "closed":False,"declared_expected_chunks":3},
                  "completed_receipt":{"generation":2,"owner":"agent-B","accepted_chunks":3,
                    "accepted_bytes":192,"sha256":"ee07866b0b6b07df3a1d9bc776fac9cfd785ed52b0372258b53b35e28a29da49",
                    "closed":True,"declared_expected_chunks":3}},
    },
    "ranklineage-judge": {
        "repository":"ranklineage",
        "commit":"8fd57eb7f2c6cef64ea7732bb7437d7616e0f3aa",
        "sha256":"3031d4ee8b52b279b81b828ea379a7562613ed5c5f590ebe66566ba91b49429f",
        "args":["try_judge_audit.py"],
        "expect":{
            "exact":_judge_result(0,2,{},{"rows":2,"pass":2,"fail":0,"unsupported":0}),
            "wrong_numeric_answer":_judge_result(1,2,{},{"rows":2,"pass":1,"fail":1,"unsupported":0}),
            "wrong_evidence_annotation":_judge_result(1,2,{},{"rows":2,"pass":1,"fail":1,"unsupported":0}),
            "unsupported_annotation":_judge_result(1,2,{},{"rows":2,"pass":1,"fail":0,"unsupported":1}),
            "lost_question":_judge_result(1,1,{"question":1},None),
            "missing_row":_judge_result(1,1,{"missing":1},None),
            "duplicate_row":_judge_result(1,2,{"duplicate":1},None),
            "inconsistent_gold_contract":_judge_result(2,0,{},None),
            "wrong_contract_pin":_judge_result(2,0,{},None),
        },
    },
    "handoffcut-upload": {
        "repository":"handoffcut",
        "commit":"f317816f9cc6344c781c1d8093bc3ac06ed54df1",
        "sha256":"77ba62317c2da7ab3738a32668aec6f7db7b16f54385ed76c22beb11683a3a25",
        "args":["examples/upload-lifecycle-checks.py"],
        "output":"text",
        "expect":{"stdout":"9 candidate controls, 3 baseline failures, 6 baseline controls, malformed and missing evidence checked\n"},
    },
    "packreceipt-import": {
        "repository":"packreceipt",
        "commit":"3edd29bc4ecb3f071213a4addda02d4b6e9e29ba",
        "sha256":"88e704f8fa2665a09f499ac23312582e68e2ce7c67d55c49f61294dfb9825a0d",
        "args":["-m","examples.try_import_origin"],
        "expect":{"trial_ok":True,"verdict_count":9,"installed_packages":0,"executed_payloads":0,
                  "cases":[{"case":name,"exit":code,"matched":matched} for name,code,matched in
                    (("wrong_wheel_pin",2,None),("approved_wheel",0,None),("refuse_overwrite",2,None),
                     ("approved_binding",0,True),("identical_byte_shadow",1,False),
                     ("different_byte_shadow",1,False),("namespace_only_before_package",0,True),
                     ("wrong_contract_pin",2,None),("missing_binding",1,False))]},
    },
    "handoffcut-audio": {
        "repository":"handoffcut",
        "commit":"95a2f04b2319064fdaf8b0fc5acf5f27b8d48b1b",
        "sha256":"45b6c06e10be9ad6f07b7717e196149ff65368363f476f69ce975c63068f18b3",
        "args":["examples/audio-choice-assemble-checks.py"],
        "output":"text",
        "expect":{"stdout":"66 exact synthetic histories, 12 failure controls and 2 CLI controls passed\n"},
    },
    "digitwitness-npy": {
        "repository":"digitwitness",
        "commit":"d28b82ff04736040176c8ad82bc6a7099da9a73f",
        "sha256":"dc0fce3dfef47d2c7198a30614bd74d1b7c63f0c4db29b4bb19dcf60e9b3f2c2",
        "args":["try_npy_membership.py","--json"],
        "expect":{"rows":10000,"lookup_rows":20,"exact_matches":20,"rounded_matches":5012,
                  "source_arrays_unchanged":True,
                  "cases":[{"case":name,"exit":code,"false_positives":fp,"false_negatives":fn}
                    for name,code,fp,fn in (("exact",0,0,0),("rounded",1,4992,0),
                      ("equal_count_wrong_rows",1,1,1),("short_mask",2,None,None),
                      ("noncanonical_boolean",2,None,None),("wrong_source_pin",2,None,None))]},
    },
    "packreceipt-elf": {
        "repository":"packreceipt",
        "commit":"4f0e2cd6b63fc32eacbd8a517a5b4d12f2d5b11e",
        "sha256":"5de9d15f2e3ec5b06a14dc2a67ccc5054a6967c3ee7a7eead084b45c6b1050e4",
        "args":["-m","examples.try_elf_machine"],
        "expect":{"trial_ok":True,"verdict_count":16,"installed_or_executed_packages":0,
                  "cases":[{"case":name,"prior_self_check_exit":0,"elf_review_exit":code,"issues":issues}
                    for name,code,issues in (
                      ("x86_match",0,[]),("arm_match",0,[]),("arm_relabelled_x86",1,["wrong_machine"]),
                      ("wrong_declared_target",1,["platform_not_requested_machine"]),
                      ("mixed_hidden_elf",1,["wrong_machine"]),
                      ("nonelf_shared_object",1,["shared_object_not_elf","no_elf_members"]),
                      ("no_elf",1,["no_elf_members"]),("truncated_header",2,None))]},
    },
    "batchreceipt-pptx":{
        "repository":"batchreceipt",
        "commit":"9afefb94858594f49aed073e52ad1adc10b718a9",
        "sha256":"38ba8cce74b1142b21faa681fe68f677e1372954b7ddbf70e861984711345619",
        "args":["-m","examples.try_pptx_review"],
        "expect":{"checks":16,"originals_unchanged":True,"synthetic_declaration_fixtures_only":True,
                  "cases":{name:{"exit":code,"matched":None if code==2 else code==0,"changed":count}
                    for name,code,count in (
                      ("exact",0,0),("reordered",1,0),("hidden",1,1),
                      ("note_slide_only",0,0),("note_required",1,1),
                      ("missing_note_slide_only",0,0),("missing_note_required",1,1),
                      ("internal_without_link_review",0,0),("internal_required",1,1),
                      ("external_without_link_review",0,0),("external_required",1,1),
                      ("equivalent_internal_target_spelling",0,0),("bad_note_reciprocal",2,None),
                      ("missing_jump",2,None),("duplicate_slide",2,None),("wrong_approval_pin",2,None))}},
    },
    "digitwitness-group": {
        "repository":"digitwitness",
        "commit":"43b699887b62d4ce5288867e1ab57a6a77b223a5",
        "sha256":"8e7293a6fffc14fce0c0721ba3d5493b386c1519148f79b6c28cf74b82f1d5b9",
        "args":["try_group_delivery.py"],
        "expect":{"checks":11,"source_rows":7,"inputs_unchanged":True,
                  "cases":[{"case":name,"exit":code} for name,code in (
                    ("exact_export",0),("exact_summary",0),("overflow_and_null",1),
                    ("wrong_members_producer",0),("wrong_members_aggregate_passes",0),
                    ("wrong_members_detected",1),("exact_members_reordered",0),
                    ("missing_member",1),("duplicate_member_unavailable",2),
                    ("wrong_source_pin",2),("existing_output_refused",2))]},
    },
    "handoffcut":{
        "commit":"3c8ac80ce95403bf8f2fd301bfca64eb93d85015",
        "sha256":"32a606c760aa9d8036dc3b1b55ea330e70aa39e554689a87f1c3a39af8e00212",
        "args":["examples/try-logprob-contract.py","--json"],
        "expect":{"records":10000,"contract_bytes":775,"wrong_pin_exit":2,"originals_preserved":True},
    },
    "ranklineage":{
        "commit":"2806c338f1f76b54b2c37e4dba1863de4cf9a2e8",
        "sha256":"857808a7414fa499ca8c4342cc6d021098efae6cdc1f18960752aef120796827",
        "args":["try_paired_topk_priority.py","--json"],
        "expect":{"all_match_recorded_native_results":True,"comparisons":30,"false_reversals_separate_bounds":5,"model_fits_this_run":0},
    },
    "packreceipt-ownership":{
        "repository":"packreceipt",
        "commit":"f2be272eeefa2763f1a0e00a81ccf735224fc04e",
        "sha256":"b5e1079ad6b9cb0e1443b8cbd3f5be30a8d8f701bf779f159bcdbf01ebeb0a66",
        "args":["-m","examples.try_wheel_ownership"],
        "expect":{"trial_ok":True,"verdict_count":18,"fictional_plan_evidence":True,
                  "cases":{"distinct":{"individual":True,"plan":True,"wheelhouse":True,"library":True,"collisions":0},
                           "different":{"individual":True,"plan":True,"wheelhouse":True,"library":False,"collisions":1},
                           "identical":{"individual":True,"plan":True,"wheelhouse":True,"library":False,"collisions":1}},
                  "substituted_wheel_exit":1,"missing_approval_pin_exit":2,"wrong_approval_pin_exit":2,
                  "pip_install_or_resolver_invoked":False,"network_used":False},
    },
    "packreceipt":{
        "commit":"369622d8e7e48cf8b57bb6914da1acf786f7a1de",
        "sha256":"37801be3fd4544b0a0b8021c8ef64e2bb3599bbdda86de000a22d2eb2a500672",
        "args":["-m","examples.try_receipts"],
        "expect":{"trial_ok":True,"all_receipts_exercised":True,"verdict_count":17,"skipped":{}},
    },
}
PROBLEMS={
    "packreceipt-model-input":"A model shard index or installed module roster differs even though the other input is valid",
    "packreceipt-research-delivery":"A faithfully frozen research bundle contains stale notebook output, repeated random draw blocks or missing artifacts",
    "batchreceipt-personal-archive":"Original photo bytes or pixels survive but timestamps, XMP pairing or archived document links silently change",
    "digitwitness-duration-unit":"The same two-hour duration becomes 7.2 rather than 7200000 milliseconds",
    "ranklineage-exact-endpoint":"An orthogonal residual alone accepts incorrect full least-squares predictions",
    "byteboundary-token-ids":"Tokenizer declarations stay intact but query encoding IDs or order change",
    "cadencewitness-staged-pcm":"A cancelled streamed audio response overwrites the last complete WAV",
    "digitwitness-stacked-histogram":"Correct histogram counts hide shifted or inverted stacked bars",
    "ranklineage-unit-invariance":"Changing feature units silently changes effective rank and held-out predictions",
    "digitwitness-literal-replace":"Literal replacement at zero limit changes unapproved text / treats backslashes as regex syntax",
    "digitwitness-group-join":"A grouped null-key pandas join assigns the total to a different row",
    "batchreceipt-docx-controls":"Word files preserve visible text but lose editable controls or use the wrong approved template",
    "ranklineage-parameter-grid":"Parameter sweep size is correct but negative lookup indexes select the wrong experiment",
    "digitwitness-visual-chart":"Chart geometry looks valid but color bounds, missing-value support or label direction differ",
    "digitwitness-csv-left-join":"Delivered join CSVs keep the row count but associate the wrong source row IDs",
    "ranklineage-percentage-error":"The same real regression predictions select different winners under MAPE and WAPE",
    "handoffcut-joint-components":"Exact ceiling for independent review domains and a separately retained evidence field",
    "digitwitness-json-enum":"Nested JSON declaration arrays keep their length but numeric values or types change",
    "byteboundary-normalization-span":"A normalized text search hit has no complete original UTF-8 span",
    "cadencewitness-wav-delivery":"PCM audio is too long, has changed samples, or is missing",
    "handoffcut-context-proposal":"A changed context source must not silently inherit an older approval",
    "ranklineage-statistical-evidence":"A successful aggregate ignores minimum evidence or overflows on chunks",
    "ranklineage-qdq":"Correct quantization changes selected IDs or their order",
    "handoffcut-multipart-scope":"A file upload succeeds but its actual byte range differs from approval",
    "batchreceipt-jsonl-roster":"Fifty thousand JSONL rows hide a missing ID and a duplicate",
    "ranklineage-paired":"Shared benchmark starts versus independent draws change exact rank intervals",
    "handoffcut-first-action":"A correction arrives after the first tool, or the action differs from approved raw arguments",
    "handoffcut-turn-prefix":"An automatic tool continuation changes earlier conversation turns",
    "cuetax-read-budget":"An agent reads a byte at a time or repeats a finite file range",
    "packreceipt-gguf":"GGUF model headers hide mixed quantization or overlapping tensor extents",
    "onsetwitness-voice-floor":"Late audio or terminal events after a speaker interruption",
    "ranklineage-judge":"Wrong answers pass, or a judge request loses its question",
    "handoffcut-upload":"Failed SDK batch still admits queued uploads",
    "packreceipt-import":"Earlier modules shadow an approved installed wheel",
    "handoffcut-audio":"Audio choice or terminal reason loses ownership",
    "digitwitness-npy":"Mixed integer/float predicates select wrong NPY rows",
    "packreceipt-elf":"Wheel tags hide an incorrect ELF machine",
    "batchreceipt-pptx":"Slide XML is unchanged but navigation or notes drift",
    "digitwitness-group":"Correct aggregates hide incorrect row membership",
    "handoffcut":"AI token or score sequences silently lose/add records",
    "ranklineage":"Ranking reversal depends on incompatible tie priorities",
    "packreceipt-ownership":"Different selected wheels claim the same path",
    "packreceipt":"Delivery is incomplete or loses required declarations",
}
MAX_ZIP=16*1024*1024


def describe(name):
    item=CATALOG[name]
    repo=item.get("repository",name)
    return {"trial":name,"problem":PROBLEMS[name],
            "repository":repo,"commit":item["commit"],"archive_sha256":item["sha256"],
            "archive_url":f"https://github.com/aevumworks/{repo}/archive/{item['commit']}.zip",
            "command":["python","-S","-B","verify_trial.py",name,f"{repo}.zip"],
            "runtime":"Python 3.10+ and local Node.js 20+" if item.get("runtime")=="node" else "Python 3.10+; loopback TCP permitted" if name=="onsetwitness-voice-floor" else "Python 3.10+; PackReceipt full trial: SQLite 3.37+" if name=="packreceipt" else "Python 3.10+",
            "automated_download":False,"executes_reviewed_code":True}



def same_value(observed,expected):
    """Type-sensitive recursive JSON equality, not Python's bool/int coercion."""
    if type(observed) is not type(expected):return False
    if isinstance(expected,dict):
        return observed.keys()==expected.keys() and all(same_value(observed[k],v) for k,v in expected.items())
    if isinstance(expected,list):
        return len(observed)==len(expected) and all(same_value(a,b) for a,b in zip(observed,expected))
    return observed==expected


def identify(path):
    """Identify downloaded source bytes without opening or executing the ZIP."""
    digest=hashlib.sha256()
    size=0
    with path.open("rb") as f:
        while True:
            chunk=f.read(65536)
            if not chunk:break
            size+=len(chunk)
            if size>MAX_ZIP:
                return {"status":"unavailable","reason":"archive_budget","matches":[]}
            digest.update(chunk)
    sha=digest.hexdigest()
    matches=[describe(name) for name,item in CATALOG.items() if item["sha256"]==sha]
    return {"status":"identified" if matches else "unrecognized",
            "archive_sha256":sha,"archive_bytes":size,"matches":matches}


MAX_INVENTORY_FILES=256
MAX_INVENTORY_BYTES=256*1024*1024


def inventory(directory, required=()):
    """Inspect only direct .zip entries; never extract, execute or download."""
    directory=Path(directory)
    if directory.is_symlink() or not directory.is_dir():raise ValueError("ordinary selected archive directory required")
    if len(required)!=len(set(required)) or any(n not in CATALOG for n in required):raise ValueError("explicit distinct reviewed trials required")
    paths=[]
    for path in directory.iterdir():
        if path.suffix.lower()==".zip":
            paths.append(path)
            if len(paths)>MAX_INVENTORY_FILES:raise ValueError("archive inventory count budget")
    rows=[];available={};groups={};total=0
    for path in sorted(paths,key=lambda p:p.name):
        row={"file":path.name}
        try:
            info=path.lstat()
            if not stat.S_ISREG(info.st_mode):
                r={"status":"unavailable","reason":"not_regular_file","matches":[]}
            elif info.st_size>MAX_ZIP:
                r={"status":"unavailable","reason":"archive_budget","matches":[]}
            elif total+info.st_size>MAX_INVENTORY_BYTES:
                r={"status":"unavailable","reason":"inventory_byte_budget","matches":[]}
            else:
                total+=info.st_size
                r=identify(path)
                if r.get("archive_bytes",info.st_size)!=info.st_size:
                    r={"status":"unavailable","reason":"size_changed","matches":[]}
        except OSError:r={"status":"unavailable","reason":"read_failed","matches":[]}
        row.update({k:v for k,v in r.items() if k!="matches"})
        row["trials"]=[m["trial"] for m in r["matches"]]
        for n in row["trials"]:available.setdefault(n,[]).append(path.name)
        if "archive_sha256" in row:groups.setdefault(row["archive_sha256"],[]).append(path.name)
        rows.append(row)
    missing=sorted(set(required)-available.keys())
    partial=any(r["status"]=="unavailable" for r in rows)
    status="partial" if partial else "missing" if missing else "complete"
    return {"status":status,"required_trials":sorted(required),"missing_required_trials":missing,
            "available_trials":available,"files":rows,"duplicate_archives":[{"sha256":h,"files":names} for h,names in sorted(groups.items()) if len(names)>1],
            "executed_trials":0,"downloaded_archives":0}


def trial(name,path):
    item=CATALOG[name]
    with path.open("rb") as f:raw=f.read(MAX_ZIP+1)
    if len(raw)>MAX_ZIP or hashlib.sha256(raw).hexdigest()!=item["sha256"]:
        raise ValueError("archive bytes do not match selected pinned source")
    prefix=item.get("repository",name)+"-"+item["commit"]
    with TemporaryDirectory(prefix="aevum-trial-") as tmp:
        root=Path(tmp)
        with ZipFile(io.BytesIO(raw)) as archive:
            members=archive.infolist()
            if len(members)>4096 or sum(i.file_size for i in members)>128*1024*1024:
                raise ValueError("archive expansion budget")
            seen=set()
            for i in members:
                p=PurePosixPath(i.filename)
                if (p.is_absolute() or not p.parts or p.parts[0]!=prefix
                    or any(v in ("..",".") or ":" in v or "\\" in v for v in p.parts)
                    or i.filename.casefold() in seen or stat.S_ISLNK(i.external_attr>>16)):
                    raise ValueError("unsupported archive member")
                seen.add(i.filename.casefold())
            archive.extractall(root)
        if item.get("runtime")=="node":
            node=shutil.which("node")
            if not node:
                raise ValueError("this reviewed trial requires local Node.js 20+")
            command=[node,*item["args"]]
        else:
            command=[sys.executable,"-E","-S","-B",*item["args"]]
        q=subprocess.run(command,
                         cwd=root/prefix,capture_output=True,timeout=120)
        if q.returncode!=0 or len(q.stdout)>4*1024*1024:
            raise ValueError("trial execution unavailable")
        if item.get("output")=="text":
            # This reviewed entry prints a single fixed summary line. Normalize
            # only platform newlines; extra/missing lines are discrepancies.
            result={"stdout":q.stdout.decode("utf-8").replace("\r\n","\n")}
        else:
            result=json.loads(q.stdout)
        if not isinstance(result,dict):raise ValueError("unexpected trial output")
        # Older SQLite remains a distinct explicit incomplete outcome.
        if name=="packreceipt" and result.get("trial_ok") is True and result.get("all_receipts_exercised") is False and result.get("verdict_count")==14 and set(result.get("skipped",{}))=={"sqlite_fk"}:
            return {"trial":name,"commit":item["commit"],"archive_sha256":item["sha256"],
                    "status":"partial","matched":None,"executed_verdicts":14,"skipped":["sqlite_fk"]}
        matched=all(k in result and same_value(result[k],v) for k,v in item["expect"].items())
        return {"trial":name,"commit":item["commit"],"archive_sha256":item["sha256"],
                "status":"match" if matched else "different","matched":matched,
                "observed":{k:result.get(k) for k in item["expect"]}}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    actions=p.add_mutually_exclusive_group()
    actions.add_argument("--list",action="store_true",help="list known problems without downloading or executing code")
    actions.add_argument("--catalog-json",action="store_true",help="export all reviewed trial descriptions as JSON without downloading or executing")
    actions.add_argument("--describe",choices=CATALOG,help="print exact archive pin and command")
    actions.add_argument("--identify",type=Path,help="identify a downloaded exact ZIP without extracting or executing it")
    actions.add_argument("--inventory",type=Path,help="identify direct ZIPs in one selected directory without executing")
    p.add_argument("--require-trial",action="append",choices=CATALOG,default=[],help="require a reviewed trial in the archive inventory")
    p.add_argument("trial",choices=CATALOG,nargs="?")
    p.add_argument("archive",type=Path,nargs="?")
    a=p.parse_args()
    if a.require_trial and a.inventory is None:p.error("--require-trial requires --inventory")
    if a.inventory is not None:
        if a.trial is not None or a.archive is not None:p.error("inventory does not take positional arguments")
        try:r=inventory(a.inventory,a.require_trial)
        except (OSError,ValueError):p.exit(2,"archive inventory unavailable\n")
        print(json.dumps(r,sort_keys=True));return {"complete":0,"missing":1,"partial":2}[r["status"]]
    if a.list or a.catalog_json or a.describe or a.identify is not None:
        if a.trial is not None or a.archive is not None:p.error("discovery does not take positional arguments")
        if a.identify is not None:
            try:r=identify(a.identify)
            except OSError:r={"status":"unavailable","reason":"read_failed","matches":[]}
            print(json.dumps(r,sort_keys=True))
            return 0 if r["status"]=="identified" else 2
        if a.catalog_json:
            print(json.dumps({"version":1,"trial_count":len(CATALOG),"trials":[describe(name) for name in CATALOG]},sort_keys=True))
        elif a.describe:print(json.dumps(describe(a.describe),sort_keys=True))
        else:
            for name in CATALOG:print(f"{name:<28} {PROBLEMS[name]}")
        return 0
    if a.trial is None or a.archive is None:p.error("select a trial and the downloaded ZIP, or use --list")

    try:r=trial(a.trial,a.archive)
    except (OSError,ValueError,BadZipFile,subprocess.TimeoutExpired,RecursionError,TypeError):
        p.exit(2,"trial unavailable or exact archive pin mismatch\n")
    print(json.dumps(r,sort_keys=True))
    return 2 if r["matched"] is None else int(not r["matched"])

if __name__=="__main__":raise SystemExit(main())
