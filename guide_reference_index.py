"""Find guide citations in six fixed public source snapshots; never contacts GitHub."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys
from urllib.parse import quote
from zipfile import ZipFile, BadZipFile

ROOT=Path(__file__).resolve().parent
SOURCES={
 "batchreceipt":("d2c75d6598995769326d97b162d8c7d2f4f96251","36e5c2cd185b5b3afd0e00075c57b253e033d9d6379ae4d9cbe036ee8bc17ff4"),
 "cadencewitness":("8750181c017ebee47b02647a12f67e80c0c13f38","b24b01dc351c28899969c6e7597e3689fb46db4f260676c101d110062a8b1abf"),
 "digitwitness":("e36852e5cb853000f7117b97ec479483dd058c7a","4b8f9125d1d850c51de05fc34724c7324595960118e85ef21dba8d74a721f46d"),
 "handoffcut":("99229c4aa46eea45e46ab90af935f1ee22215967","632dc6f8ca9b058c385e393d8a0d66d23e0d1db46513fbe28126e2cd880c5885"),
 "pathfidelity":("7ac7a5cdf02355c72dc88d7d3bce2d6f13373e64","649715d65d04f0d3f0e587725f24479053182de183444468c387c0c81aa1b78f"),
 "ranklineage":("b8a76fad446e4e8b793a69bdddc93c52ed4fe1d8","8606c871b883d6627ad5351e06ab9d32e438cbd80e64bd71f76eb7e26760afd8"),
}
ISSUE=re.compile(r'https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/issues/([1-9][0-9]*)(?=$|[?#)\s>/\"\x27\]])',re.I)
QUERY=re.compile(r'(?:https://github\.com/)?([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/issues/([1-9][0-9]*)/?(?:#[A-Za-z0-9_-]+)?',re.I)

def read_bytes(path,limit):
    with path.open('rb') as f: raw=f.read(limit+1)
    if len(raw)>limit:raise ValueError('file exceeds limit')
    return raw

def rebuild(directory):
    records=[]
    for repo,(sha,digest) in sorted(SOURCES.items()):
        archive=directory/(repo+'.zip')
        raw=read_bytes(archive,128*1024*1024)
        if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError(f'archive digest differs: {repo}')
        import io
        with ZipFile(io.BytesIO(raw)) as z:
            prefix=repo+'-'+sha+'/'
            names=z.namelist()
            if len(names)!=len(set(names)):raise ValueError('duplicate archive paths')
            for name in sorted(names):
                if not name.startswith(prefix):raise ValueError('unexpected archive root')
                path=name[len(prefix):]
                if not path.endswith('.md'):continue
                if not path or '..' in PurePosixPath(path).parts or '\\' in path:raise ValueError('unexpected guide path')
                inf=z.getinfo(name)
                if inf.file_size>512*1024:raise ValueError('guide exceeds bound')
                rawdoc=z.read(inf);body=rawdoc.decode('utf-8')
                refs=sorted({m.group(1).lower()+'/issues/'+m.group(2) for m in ISSUE.finditer(body)})
                if not refs:continue
                title=next((line[2:].strip() for line in body.splitlines() if line.startswith('# ')),path)
                records.append(dict(repo=repo,sha=sha,path=path,title=title,refs=refs,doc_sha256=hashlib.sha256(rawdoc).hexdigest()))
    return records

def encode(records):return (json.dumps(records,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
def search(records,query,mode='issue'):
    if mode=='issue':
        match=QUERY.fullmatch(query.strip())
        if match is None:raise ValueError('expected owner/repo/issues/number or exact GitHub issue URL')
        key=match.group(1).lower()+'/issues/'+match.group(2)
        rows=[r for r in records if key in r['refs']]
    else:
        key=query.strip().casefold()
        if not key:raise ValueError('nonempty title substring required')
        rows=[r for r in records if key in r['title'].casefold() or key in r['path'].casefold()]
    return [{**r,'url':f"https://github.com/aevumworks/{r['repo']}/blob/{r['sha']}/{quote(r['path'])}"} for r in rows]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True);g.add_argument('--issue');g.add_argument('--title');g.add_argument('--rebuild',type=Path);g.add_argument('--summary',action='store_true')
    a=p.parse_args()
    try:
        if a.rebuild is not None:
            sys.stdout.buffer.write(encode(rebuild(a.rebuild)));return 0
        raw=read_bytes(ROOT/'guide-references.json',2*1024*1024)
        if hashlib.sha256(raw).hexdigest()!=INDEX_SHA256:raise ValueError('index bytes differ')
        records=json.loads(raw)
        if a.summary:
            result={'snapshots':len(SOURCES),'documents':len(records),'distinct_issue_refs':len({ref for r in records for ref in r['refs']})}
        else:
            rows=search(records,a.issue if a.issue is not None else a.title,'issue' if a.issue is not None else 'title')
            result={'matches':rows,'coverage':'explicit issue URL references in fixed selected Markdown snapshots; not a fix or status claim'}
        print(json.dumps(result,ensure_ascii=True,sort_keys=True));return 0
    except (OSError,ValueError,KeyError,TypeError,BadZipFile) as exc:
        print(json.dumps({'status':'unavailable','reason':str(exc)}));return 2

INDEX_SHA256='7ed13ff2dfd2ee4fd0f284c6d946c71a97d6b03e55188a8ab4aa3a1d7bb206f3'
if __name__=='__main__':raise SystemExit(main())
