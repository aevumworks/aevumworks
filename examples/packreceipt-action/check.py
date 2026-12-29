from pathlib import Path
import hashlib,json,os
PIN="6fef030cabc3e42f80aaf08542f0af4de88d2f314317554b57e90cc2743662a8"
BATCH_PIN="221d00e2fafa141e99a79a272b5bee3deaa320c5018f34e3eb859afd1adf3e11"
root=Path("pack-demo")
expected={"BATCH_UNAVAILABLE":"2","BATCH_UNAVAILABLE_VERDICT":"unavailable","BATCH_UNAVAILABLE_OUTCOME":"failure",
          "PACK_UNAVAILABLE":"2","PACK_UNAVAILABLE_VERDICT":"unavailable","PACK_UNAVAILABLE_OUTCOME":"failure",
          "BATCH_EXACT":"0","BATCH_MISSING":"1","BATCH_MISSING_OUTCOME":"failure",
          "BATCH_CHANGED":"0","CHANGED_CODE":"1","CHANGED_OUTCOME":"failure", "EXACT_CODE":"0","EXACT_VERDICT":"matched","MISSING_CODE":"1","MISSING_VERDICT":"differs","MISSING_OUTCOME":"failure"}
if not all(os.environ.get(k)==v for k,v in expected.items()):raise SystemExit("Unexpected action outcomes")
assert hashlib.sha256(Path("examples/packreceipt-action/approved.json").read_bytes()).hexdigest()==PIN
a=json.loads((root/"reports/exact.json").read_text(encoding="utf8"))
b=json.loads((root/"reports/missing.json").read_text(encoding="utf8"))
assert a["matches"] is True and b["matches"] is False
assert b["counts"]["removed"]==1
assert [r["before"]["path"] for r in b["files"] if r["status"]=="removed"]==[".index"]
assert a["verified_manifest_sha256"]==b["verified_manifest_sha256"]==PIN
assert (root/"exact/.index").read_bytes()==b"required metadata\n"
assert not (root/"missing/.index").exists()
assert (root/"exact/result.txt").read_bytes()==b"approved fixture\n"
assert (root/"missing/result.txt").read_bytes()==b"approved fixture\n"
assert hashlib.sha256(Path("examples/packreceipt-action/contract.json").read_bytes()).hexdigest()==BATCH_PIN
for name in ("exact","missing","changed"):
    receipt=json.loads((root/f"reports/batch-{name}.json").read_bytes())
    assert receipt["contract_sha256"]==BATCH_PIN and receipt["producer_executed"] is False
    assert receipt["artifacts_match"] is (name!="missing")
    assert receipt["retry_candidates"]==(["metadata"] if name=="missing" else [])
changed=json.loads((root/"reports/changed.json").read_bytes())
assert changed["matches"] is False and changed["counts"]["modified"]==1
assert [r["before"]["path"] for r in changed["files"] if r["status"]=="modified"]==["result.txt"]
assert changed["verified_manifest_sha256"]==PIN
assert (root/"changed/result.txt").read_bytes()==b"altered! fixture\n"
assert len((root/"changed/result.txt").read_bytes())==len((root/"exact/result.txt").read_bytes())
assert (root/"changed/.index").read_bytes()==b"required metadata\n"
for name,pin in (("manifest.json",PIN),("contract.json",BATCH_PIN)):
    preserved=(root/"approval-checkout/preserved"/name).read_bytes()
    plain=(root/"approval-checkout/plain"/name).read_bytes()
    if hashlib.sha256(preserved).hexdigest()!=pin or hashlib.sha256(plain).hexdigest()==pin:
        raise SystemExit("Approval checkout pin verdict changed")
    if plain!=preserved.replace(b"\n",b"\r\n") or json.loads(plain)!=json.loads(preserved):
        raise SystemExit("Approval checkout was not solely a line-ending change")
print("Both gates refuse the converted approval as unavailable and match the exact LF approval.")
print("Both gates match exact delivery; missing input localized; equal-size replacement fails byte identity only; inputs unchanged.")
