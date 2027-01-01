import assert from "node:assert/strict";
import {readFileSync,readdirSync,statSync} from "node:fs";
import {resolve} from "node:path";
import {runInNewContext} from "node:vm";
import {webcrypto} from "node:crypto";
const raw=readFileSync(new URL("./trial-inspector.html",import.meta.url),"utf8");
const data=raw.match(/<script id="catalog-data" type="application\/json">([^<]+)<\/script>/)[1];
const source=raw.match(/<script>\n([\s\S]+?)<\/script>/)[1];
class Element{
  constructor(tag="div"){this.tag=tag;this.children=[];this.handlers={};this.value="";this.textContent="";this.disabled=false;this.files=[];}
  append(...nodes){this.children.push(...nodes)}
  replaceChildren(...nodes){this.children=[...nodes]}
  addEventListener(name,handler){this.handlers[name]=handler}
}
const ids=new Map();
const document={createElement:tag=>new Element(tag),getElementById:id=>{if(!ids.has(id))ids.set(id,new Element());return ids.get(id)}};
const $=document.getElementById;$("catalog-data").textContent=data;
runInNewContext(source,{document,crypto:webcrypto,Uint8Array,Array,Map,Set,JSON});
assert.equal($("catalog-count").textContent,"(43/43)");
$("search").value="model-input";$("search").handlers.input();
assert.equal($("catalog").children.length,1);
const folder=process.argv[2];const paths=readdirSync(folder).filter(n=>n.endsWith(".zip")).sort().map(n=>resolve(folder,n));
assert.ok(paths.length>0);
function file(name,bytes){return {name,size:bytes.length,arrayBuffer:async()=>Uint8Array.from(bytes).buffer};}
const selection=paths.map(p=>file(p.split("/").at(-1),readFileSync(p)));
async function run(selected){$("files").files=selected;$("files").handlers.change();await $("inspect").handlers.click();return ["matched","unique","duplicates","unknown"].map(k=>Number($(k).textContent));}
assert.deepEqual(await run(selection),[paths.length,paths.length,0,0]);
const bytes=readFileSync(paths[0]),bad=Buffer.from(bytes);bad[0]^=1;
assert.deepEqual(await run([file("rename.zip",bytes),file("中文.zip",bytes),file("<img src=x>.zip",bad),{name:"huge.zip",size:32*1024*1024+1,arrayBuffer:()=>{throw Error("must not read")}}]),[2,1,1,2]);
assert.equal($("results").children[2].children[0].textContent,"<img src=x>.zip");
assert.deepEqual(await run(Array.from({length:101},()=>file("many.zip",bytes))),[0,0,0,0]);
assert.match($("progress").textContent,/Too many/);
$("clear").handlers.click();assert.equal($("results").children.length,0);assert.equal($("inspect").disabled,true);
console.log(JSON.stringify({scope:"node-webcrypto and synthetic DOM; not a browser",files:paths.length,bytes:paths.reduce((n,p)=>n+statSync(p).size,0),matched:paths.length,controls:[2,1,1,2],limit:100,catalog:43}));
