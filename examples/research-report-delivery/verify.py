"""Read-only local research report gate; no scientific packages or network."""
import argparse
import hashlib
import json
from pathlib import Path
from weekday_date_receipt import review,unique
from extreme_coordinate_receipt import expected,matches
from binomial_interval_receipt import receipt


def check(plan, delivered):
    groups={"dates","extrema","intervals"}
    if not isinstance(plan,dict) or not isinstance(delivered,dict) or set(plan)!=groups or set(delivered)!=groups:
        raise ValueError("missing or unexpected report group")
    dates=review(plan["dates"],delivered["dates"])
    output={"dates":{"accepted":dates["records"]-len(dates["mismatch_ids"]),"total":dates["records"],
                      "mismatch_ids":dates["mismatch_ids"]}}
    for group in ("extrema","intervals"):
        a,b=plan[group],delivered[group]
        if not isinstance(a,dict) or not a or not isinstance(b,dict) or a.keys()!=b.keys():
            raise ValueError("report roster mismatch")
        failed=[]
        for key,case in a.items():
            if group=="extrema":
                ok=matches(expected(case),b[key])
            else:
                if case["method"]!="beta":
                    raise ValueError("only exact beta intervals")
                ok=receipt(case["count"],case["nobs"],case["alpha"],case["alternative"],b[key])["accepted"]
            if not ok: failed.append(key)
        output[group]={"accepted":len(a)-len(failed),"total":len(a),"mismatch_ids":failed}
    return {"matched":all(not v["mismatch_ids"] for v in output.values()),"groups":output}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan",type=Path)
    p.add_argument("delivered",type=Path)
    p.add_argument("--plan-sha256",required=True)
    a=p.parse_args()
    try:
        raw=a.plan.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=a.plan_sha256:
            raise ValueError("approved plan digest")
        plan=json.loads(raw,object_pairs_hook=unique)
        delivered=json.loads(a.delivered.read_bytes(),object_pairs_hook=unique)
        report=check(plan,delivered)
    except (ValueError,TypeError,OSError,KeyError):
        p.exit(2,"invalid or unavailable report evidence\n")
    print(json.dumps(report,sort_keys=True,ensure_ascii=True))
    return int(not report["matched"])


if __name__=="__main__":
    raise SystemExit(main())
