"""Render the deterministic, offline HTML view from the pinned citation index."""
import argparse
import hashlib,json
from pathlib import Path
from guide_reference_index import INDEX_SHA256

ROOT=Path(__file__).resolve().parent

def rendered():
    raw=(ROOT/'guide-references.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=INDEX_SHA256:raise ValueError('index digest differs')
    template=(ROOT/'guide-search.template.html').read_text(encoding='utf-8')
    if template.count('__GUIDES__')!=1:raise ValueError('template marker')
    data=json.dumps(json.loads(raw),ensure_ascii=True,separators=(',',':')).replace('<','\\u003c')
    return template.replace('__GUIDES__',data)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args()
    path=ROOT/'guide-search.html';content=rendered()
    if a.check:
        if path.read_text(encoding='utf-8')!=content:raise SystemExit('generated guide-search.html stale')
    else:path.write_text(content,encoding='utf-8',newline='\n')
