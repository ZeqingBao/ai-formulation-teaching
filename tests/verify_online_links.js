const fs=require("fs"), vm=require("vm"), assert=require("assert"), path=require("path");
const script=fs.readFileSync(path.join(__dirname,"../assets/online.js"),"utf8");
async function test(protocol, config) {
  const colab={href:"https://colab.research.google.com/",textContent:"Open Google Colab"};
  const lite={hidden:true}, home={hidden:true}, status={}, note={};
  const block={dataset:{notebook:"04_active-learning-and-bo.ipynb"},querySelector:(sel)=>({".colab-launch":colab,".lite-launch":lite,".online-status":note}[sel])};
  const location=new URL(protocol==="file:" ? "file:///tmp/teaching/modules/test.html" : "https://zeqingbao.github.io/ai-formulation-teaching/modules/test.html");
  let calls=0;
  vm.runInNewContext(script,{URL,location, document:{
    currentScript:{dataset:{courseRoot:"../"}},
    querySelectorAll:(sel)=>({".lite-home":[home],"[data-lite-status]":[status],".online-actions[data-notebook]":[block]}[sel]||[])
  }, fetch:async(url)=> {calls++; assert(String(url).endsWith("/deployment.json")); return {ok:!!config,json:async()=>config};}});
  await new Promise(resolve=>setImmediate(resolve));
  return {colab,lite,home,calls};
}
(async()=>{
 const commit="a".repeat(40);
 const fallback=await test("file:",null);
 assert.equal(fallback.calls,0); assert.equal(fallback.colab.href,"https://colab.research.google.com/");assert(fallback.lite.hidden);
 const staticOnly=await test("https:",null);
 assert(staticOnly.lite.hidden);assert.equal(staticOnly.colab.href,"https://colab.research.google.com/");
 const deployed=await test("https:",{repository:"ZeqingBao/ai-formulation-teaching",commit,repository_public:true,jupyterlite_built:true});
 assert(deployed.colab.href.endsWith("/blob/"+commit+"/online/colab/04_active-learning-and-bo.ipynb"));
 assert.equal(deployed.lite.hidden,false);
 assert.equal(deployed.lite.href,"https://zeqingbao.github.io/ai-formulation-teaching/play/lab/index.html?path=04_active-learning-and-bo.ipynb");
 assert.equal(deployed.home.hidden,false);
 const bad=await test("https:",{repository:"other/project",commit,repository_public:true,jupyterlite_built:true});
 assert(bad.lite.hidden);
 console.log("Online link checks passed: local fallback, missing marker, deployed links, unexpected target rejected.");
})().catch(e=>{console.error(e);process.exit(1)});
