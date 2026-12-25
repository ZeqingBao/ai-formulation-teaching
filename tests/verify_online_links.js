const fs=require("fs"), vm=require("vm"), assert=require("assert"), path=require("path");
const root=path.join(__dirname,"..");
const script=fs.readFileSync(path.join(root,"assets/online.js"),"utf8");
const base="https://colab.research.google.com/github/ZeqingBao/ai-formulation-teaching/blob/";
const liteBase="https://zeqingbao.github.io/ai-formulation-teaching/play/lab/index.html";
const notebook="04_active-learning-and-bo.ipynb";
const staticURL=base+"main/online/colab/"+notebook;
const modules=fs.readdirSync(path.join(root,"modules")).filter(x=>x.endsWith(".html"));
assert.equal(modules.length,7);
for(const name of modules) {
  const html=fs.readFileSync(path.join(root,"modules",name),"utf8");
  const nb=name.replace(/\.html$/,".ipynb");
  assert(html.includes('href="'+base+'main/online/colab/'+nb+'"'));
  assert(html.includes('href="'+liteBase+'?path='+nb+'"'));
  assert(!/Download Colab-ready|Upload in Colab|Download independent notebook|Local Jupyter notebook|Local preview:/.test(html));
  assert.equal((html.match(/class="button (?:primary colab-launch|secondary lite-launch)"/g)||[]).length,2);
}
const index=fs.readFileSync(path.join(root,"index.html"),"utf8");
assert(index.includes('href="'+liteBase+'"'));
assert(!/Open Colab upload page|Download local course pack|upload it in Colab/.test(index));
async function test(protocol, config) {
  const colab={href:staticURL};
  const block={dataset:{notebook},querySelector:()=>colab};
  const location=new URL(protocol==="file:" ? "file:///tmp/teaching/modules/test.html" : "https://zeqingbao.github.io/ai-formulation-teaching/modules/test.html");
  let calls=0;
  vm.runInNewContext(script,{URL,location, document:{
    currentScript:{dataset:{courseRoot:"../"}},
    querySelectorAll:()=>[block]
  }, fetch:async(url)=> {calls++; assert(String(url).endsWith("/deployment.json")); return {ok:!!config,json:async()=>config};}});
  await new Promise(resolve=>setImmediate(resolve));
  return {colab,calls};
}
(async()=>{
 const commit="a".repeat(40);
 const fallback=await test("file:",null);
 assert.equal(fallback.calls,0); assert.equal(fallback.colab.href,staticURL);
 const staticOnly=await test("https:",null);
 assert.equal(staticOnly.colab.href,staticURL);
 const deployed=await test("https:",{repository:"ZeqingBao/ai-formulation-teaching",commit,repository_public:true,jupyterlite_built:true});
 assert.equal(deployed.colab.href,base+commit+"/online/colab/"+notebook);
 const bad=await test("https:",{repository:"other/project",commit,repository_public:true,jupyterlite_built:true});
 assert.equal(bad.colab.href,staticURL);
 console.log("Seven lessons: exactly two direct launch buttons, no intermediate download/upload. Static links and deployed commit pinning passed.");
})().catch(e=>{console.error(e);process.exit(1)});
