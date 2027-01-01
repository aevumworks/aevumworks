import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {runInNewContext} from "node:vm";
import {spawnSync} from "node:child_process";
const html=readFileSync(new URL("./guide-search.html",import.meta.url),"utf8");
const rows=JSON.parse(html.match(/<script id="index" type="application\/json">([\s\S]*?)<\/script>/)[1]);
const src=html.match(/<script id="app">([\s\S]*?)<\/script>/)[1];
const context={};runInNewContext(src,context);
const {search,sourceUrl}=context.GuideSearch;
const key=r=>r.repo+"/"+r.path;
const references=[...new Set(rows.flatMap(r=>r.refs))].sort();
assert.equal(rows.length,277);assert.equal(references.length,300);
const queries=references.map(q=>({q:"https://github.com/"+q,mode:"issue"}));
for(const q of ["text ink","pdf","scene transition","duration","nonexistent-example"])queries.push({q,mode:"title"});
const py=spawnSync("python",["-S","-B","-c",
 "import json,sys; from guide_reference_index import search; rows=json.load(open('guide-references.json')); print(json.dumps([[r['repo']+'/'+r['path'] for r in search(rows,q['q'],q['mode'])] for q in json.load(sys.stdin)]))"],
 {input:JSON.stringify(queries),encoding:"utf8"});
assert.equal(py.status,0,py.stderr);const expected=JSON.parse(py.stdout);
for(let i=0;i<queries.length;i++){const q=queries[i],got=search(rows,q.q,q.mode);assert.equal(got.valid,true);assert.equal(JSON.stringify(got.rows.map(key)),JSON.stringify(expected[i]));}
assert.equal(search(rows,"4770","issue").valid,false);
assert.equal(search(rows,"py-pdf/pypdf/issues/47700","issue").rows.length,0);
assert.equal(search(rows,"py-pdf/pypdf/issues/4770","issue","digitwitness").rows.length,0);
assert.equal(search(rows,"py-pdf/pypdf/issues/4770","issue","batchreceipt").rows.length,2);
for(const r of rows)assert.ok(sourceUrl(r).startsWith("https://github.com/aevumworks/"+r.repo+"/blob/"+r.sha+"/"));
console.log(JSON.stringify({actual_queries:queries.length,issue_keys:references.length,source_urls:rows.length,parity:true}));
