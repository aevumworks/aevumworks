from pathlib import Path
import hashlib,json,os
PIN="6fef030cabc3e42f80aaf08542f0af4de88d2f314317554b57e90cc2743662a8"
root=Path("pack-demo")
expected={"EXACT_CODE":"0","EXACT_VERDICT":"matched","MISSING_CODE":"1","MISSING_VERDICT":"differs","MISSING_OUTCOME":"failure"}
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
print("Exact recipient matched; missing required hidden member rejected; inputs unchanged.")
