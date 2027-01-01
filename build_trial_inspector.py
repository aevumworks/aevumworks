"""Build static, network-free browser inventory from the existing reviewed pins."""
import argparse
import json
from pathlib import Path
from verify_trial import CATALOG

ROOT=Path(__file__).resolve().parent

def rendered():
    entries=[{"trial":name,"repository":row.get("repository",name),"commit":row["commit"],"sha256":row["sha256"]} for name,row in sorted(CATALOG.items())]
    template=(ROOT/"trial-inspector.template.html").read_text(encoding="utf-8")
    assert template.count("__CATALOG__")==1
    data=json.dumps(entries,ensure_ascii=True,separators=(",",":")).replace("<","\\u003c")
    return template.replace("__CATALOG__",data)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--check",action="store_true");args=p.parse_args()
    out=ROOT/"trial-inspector.html"
    if args.check:
        if not out.is_file() or out.read_text(encoding="utf-8")!=rendered():raise SystemExit("catalog output stale")
    else:out.write_text(rendered(),encoding="utf-8",newline="\n")
