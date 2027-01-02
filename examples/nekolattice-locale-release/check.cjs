// Replay only the small helper functions from the exact public v0.2.1 source.
// No app installer, live browser, account, storage or network is involved.
const fs = require("node:fs");
const vm = require("node:vm");
const { createHash } = require("node:crypto");
const { stripTypeScriptTypes } = require("node:module");

const SHA = "ed6a77dea2bbe79373a7935e7eccf5f7d48c260998671af85c9bf89295ec0881";
if (process.argv.length !== 3) throw new Error("usage: node check.cjs exact-index.ts");
const raw = fs.readFileSync(process.argv[2]);
if (createHash("sha256").update(raw).digest("hex") !== SHA) throw new Error("Pinned source SHA-256 mismatch");
const s = raw.toString("utf8");
const a = s.indexOf("export const LOCALE_STORAGE_KEY");
const b = s.indexOf("/** 简体是原文");
const c = s.indexOf("export function normalizeLocale");
const d = s.indexOf("function interpolate");
if (!(a >= 0 && a < b && b < c && c < d)) throw new Error("Pinned source structure mismatch");
const code = stripTypeScriptTypes(s.slice(a,b) + s.slice(c,d), {mode:"strip"}).replace(/\bexport\s+/g,"");
const cases = [
  {saved:"ja",languages:["zh-HK","en-US"],language:"ko",want:"ja"},
  {saved:"invalid",languages:["zz-ZZ","zh-HK"],language:"en",want:"zh-TW"},
  {saved:null,languages:["zz-ZZ","zh-HK"],language:"en",want:"zh-TW"},
  {saved:null,languages:["zz-ZZ","fr-CA"],language:"zh-CN",want:"fr"},
  {saved:"invalid",languages:["zz-ZZ"],language:"zh-CN",want:"en"},
  {saved:null,languages:[],language:"zh-Hant",want:"zh-TW"},
  {saved:null,languages:[],language:undefined,want:"zh-CN"},
  {saved:null,languages:["pt-PT","en"],language:"en",want:"pt-BR"}
];
let checked = 0;
for (const test of cases) for (const readBlocked of [false,true]) for (const writeBlocked of [false,true]) {
  const events = [];
  const doc = {documentElement:{lang:"initial"}};
  const context = vm.createContext({
    document:doc,
    window:{
      navigator:{languages:test.languages,language:test.language},
      localStorage:{
        getItem(){if(readBlocked)throw new Error("mock read blocked");return test.saved;},
        setItem(k,v){events.push([k,v,doc.documentElement.lang]);if(writeBlocked)throw new Error("mock write blocked");}
      }
    }
  });
  vm.runInContext(code,context,{timeout:1000});
  const actual = vm.runInContext("readInitialLocale()",context,{timeout:1000});
  const expected = readBlocked && test.saved === "ja" ? "zh-TW" : test.want;
  if (actual !== expected) throw new Error(JSON.stringify({test,readBlocked,actual,expected}));
  vm.runInContext('writeLocale("zh-TW")',context,{timeout:1000});
  if (doc.documentElement.lang !== "zh-TW" || events[0]?.[2] !== "zh-TW") throw new Error("write sequence");
  checked++;
}
console.log(JSON.stringify({checked,sourceSha256:SHA},null,2));
