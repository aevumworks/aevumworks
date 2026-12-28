import hashlib
import json
import os
from pathlib import Path
root=Path("branch-demo")
base=Path("examples/agent-branch-delivery")
pins={"branch-contract.json":"0e641ccff725bc970d35a53ea9b589809a18e4abd45440a631760d248193eb4d",
      "batch-contract.json":"7b60968488b3b83580d9d5e00e50d3d70a9499a0dcc4ecb6dcbfd49651c009d3",
      "approved-manifest.json":"9aa24a406d0f0e415a8609bce5fcc7ea415c584c7933e017fd9ec499204a6e31"}
for name,pin in pins.items():assert hashlib.sha256((base/name).read_bytes()).hexdigest()==pin
assert all(os.environ[k]=="0" for k in ("BATCH_EXACT","BATCH_WRONG","PACK_EXACT","PACK_WRONG"))
for label in ("exact","wrong"):
    b=json.loads((root/f"reports/{label}-batch.json").read_bytes())
    p=json.loads((root/f"reports/{label}-pack.json").read_bytes())
    assert b["artifacts_match"] and b["producer_executed"] is False
    assert b["contract_sha256"]==pins["batch-contract.json"]
    assert p["matches"] and p["verified_manifest_sha256"]==pins["approved-manifest.json"]
a=json.loads((root/"reports/exact-lineage.json").read_bytes())
b=json.loads((root/"reports/wrong-parent-lineage.json").read_bytes())
assert a["matched"] and not b["matched"] and b["reasons"]==["wrong_parent"]
payload=(root/"exact/prefix.json").read_bytes()
assert payload==(root/"wrong-parent/prefix.json").read_bytes()
assert hashlib.sha256(payload).hexdigest()==json.loads((base/"approved-manifest.json").read_bytes())["files"][0]["sha256"]
print(json.dumps({"exact":{"inventory":True,"bytes":True,"lineage":True},
                  "wrong_parent":{"inventory":True,"bytes":True,"lineage":False},
                  "identical_artifact_sha256":hashlib.sha256(payload).hexdigest()},sort_keys=True))
