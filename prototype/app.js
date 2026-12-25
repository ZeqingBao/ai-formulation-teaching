(() => {
'use strict';
const $=id=>document.getElementById(id),data=window.EDA_DATA, E=window.EDA;
const valid=data.filter(d=>d["Formulation Quality"]===1),failed=data.filter(d=>d["Formulation Quality"]===0);
const fields={Drug:"Drug fraction",SL_1:"Solid lipid 1 fraction",SL_2:"Solid lipid 2 fraction",SL_3:"Solid lipid 3 fraction",LL_1:"Liquid lipid 1 fraction",LL_2:"Liquid lipid 2 fraction",LL_3:"Liquid lipid 3 fraction",P_1:"Polymer 1 fraction",P_2:"Polymer 2 fraction",P_3:"Polymer 3 fraction",S_1:"Surfactant 1 fraction",S_2:"Surfactant 2 fraction",S_3:"Surfactant 3 fraction",Water:"Water fraction",Size:"Particle size (nm)",PDI:"Polydispersity index"};
const courseNames={foundations:"AI and Data-Driven Problem Solving in Pharmaceutical Sciences",advanced:"Autonomous Formulation Development and Self-Driving Laboratories"};
const courseWeeks={foundations:["Pharmaceutical problems and AI","Data foundations and reproducibility","Representations and exploratory analysis","Unsupervised learning: PCA and clustering","Supervised learning: regression","Supervised learning: classification","Model selection and validation","Interpretability and uncertainty","LLMs and scientific reasoning","Active learning and experimental design","Bayesian optimization and SDLs","Integration and project presentations"],advanced:["Formulation design and scientific objectives","Design space, constraints and experimental design","High-throughput measurement and data quality","Surrogate modeling and uncertainty","Active learning","Bayesian optimization","Constrained optimization","Multi-objective optimization","Lab automation and characterization","SDL architecture and orchestration","LLMs and multimodal experimental data","Campaign evaluation and demonstrations"]};
const teal="#216769",rust="#b16636",dark="#22343d",muted="#697981",grid="#dce1de";
const fmt=(x,d=2)=>Number.isFinite(x)?Number(x.toFixed(d)).toLocaleString("en-CA"):"—";
const value=(id)=>$(id).value;
const values=(key)=>valid.map(r=>r[key]);
let course=document.body.dataset.course==="advanced"?"advanced":"foundations",week=course==="foundations"?2:0,demonstration="distribution",unlocked=false;
const isDemo=()=>course==="foundations"&&week===2;
function renderSchedule(){
  $("course-name").textContent=courseNames[course];document.querySelector(".syllabus-head .eyebrow").textContent=course==="foundations"?"Course 01":"Course 02";
  document.querySelectorAll(".course-switch").forEach(b=>{b.classList.toggle("active",b.dataset.course===course);b.setAttribute("aria-current",b.dataset.course===course?"page":"false")});
  $("weeks").replaceChildren(...courseWeeks[course].map((title,i)=>{
    const b=document.createElement("button");b.type="button";b.className="week-button"+(i===week?" active":"");b.setAttribute("aria-current",i===week?"page":"false");
    const demo=course==="foundations"&&i===2;
    for(const [cls,txt] of [["week-num",String(i+1).padStart(2,"0")],["week-title",title],["week-lock",demo?(unlocked?"✓":"▣"):"—"]]){const s=document.createElement("span");s.className=cls;s.textContent=txt;b.append(s)}
    b.setAttribute("aria-label","Week "+(i+1)+": "+title+(demo?(unlocked?", unlocked":", locked"):", not implemented"));b.addEventListener("click",()=>{week=i;renderSchedule();renderLesson();$("lesson").focus({preventScroll:true})});return b;
  }));
}
function renderLesson(){
  const show=isDemo()&&unlocked;$("eda-lesson").hidden=!show;$("locked").hidden=show;
  $("locked-week").textContent="Week "+String(week+1).padStart(2,"0");
  $("locked-title").textContent=courseWeeks[course][week];$("unlock-form").hidden=!isDemo();$("not-built").hidden=isDemo();
  $("locked-description").textContent=isDemo()?"This lesson is locked until your instructor announces the access code.":"This lesson is scheduled but not included in the current prototype.";
  $("unlock-error").textContent="";$("password").value="";
  if(show)drawActive();
}

$("unlock-form").addEventListener("submit",ev=>{ev.preventDefault();if($("password").value==="EDA-demo"){unlocked=true;renderSchedule();renderLesson();$("lesson").focus({preventScroll:true})}else{$("unlock-error").textContent="Incorrect access code. Try again.";$("password").focus()}});
$("relock").addEventListener("click",()=>{unlocked=false;renderSchedule();renderLesson();$("password").focus()});
function populate(id,def){const el=$(id);for(const [key,label] of Object.entries(fields)){const opt=document.createElement("option");opt.value=key;opt.textContent=label;el.append(opt)}el.value=def}
populate("dist-feature","Size");populate("scatter-x","Drug");populate("scatter-y","Size");populate("scale-a","Drug");populate("scale-b","Size");
function selectDemo(id){demonstration=id;document.querySelectorAll("[data-demo]").forEach(b=>{const on=b.dataset.demo===id;b.setAttribute("aria-selected",on);b.tabIndex=on?0:-1;$("panel-"+b.dataset.demo).hidden=!on});drawActive()}
document.querySelectorAll("[data-demo]").forEach(b=>{b.addEventListener("click",()=>selectDemo(b.dataset.demo));b.addEventListener("keydown",e=>{if(!["ArrowLeft","ArrowRight","Home","End"].includes(e.key))return;e.preventDefault();const a=["distribution","relationship","scaling"];let i=a.indexOf(b.dataset.demo);i=e.key==="Home"?0:e.key==="End"?2:(i+(e.key==="ArrowRight"?1:2))%3;selectDemo(a[i]);$("tab-"+a[i]).focus()})});
document.querySelectorAll(".reveal").forEach(b=>{b.setAttribute("aria-expanded","true");b.addEventListener("click",()=>{const pane=$("explain-"+b.dataset.reveal);pane.hidden=!pane.hidden;b.textContent=pane.hidden?"Explain this view":"Hide explanation";b.setAttribute("aria-expanded",!pane.hidden)})});
$("discussion-button").addEventListener("click",()=>{const p=$("discussion-prompts");p.hidden=!p.hidden;$("discussion-button").textContent=p.hidden?"Reveal discussion prompts":"Hide discussion prompts";$("discussion-button").setAttribute("aria-expanded",!p.hidden)});
$("reset").addEventListener("click",()=>{for(const [id,v] of Object.entries({"dist-feature":"Size","bins":"12","scatter-x":"Drug","scatter-y":"Size","group":"none","scale-a":"Drug","scale-b":"Size"}))$(id).value=v;$("include-failed").checked=false;$("trend").checked=false;document.querySelector('[name="scaling"][value="raw"]').checked=true;document.querySelectorAll(".reveal").forEach(b=>{ $("explain-"+b.dataset.reveal).hidden=false;b.textContent="Hide explanation";b.setAttribute("aria-expanded","true")});$("discussion-prompts").hidden=true;$("discussion-button").textContent="Reveal discussion prompts";$("discussion-button").setAttribute("aria-expanded","false");selectDemo("distribution")});
for(const id of ["dist-feature","bins","include-failed","scatter-x","scatter-y","group","trend","scale-a","scale-b"])$(id).addEventListener("input",drawActive);
document.querySelectorAll('[name="scaling"]').forEach(el=>el.addEventListener("change",drawActive));
window.addEventListener("resize",drawActive);
function canvas(id){const el=$(id),rect=el.getBoundingClientRect();if(!rect.width)return null;const dpr=window.devicePixelRatio||1,w=rect.width,h=rect.height;el.width=Math.round(w*dpr);el.height=Math.round(h*dpr);const ctx=el.getContext("2d");ctx.scale(dpr,dpr);ctx.clearRect(0,0,w,h);ctx.font="11px -apple-system,BlinkMacSystemFont,Segoe UI,Arial,sans-serif";ctx.lineWidth=1;return {el,ctx,w,h}}
function line(c,x1,y1,x2,y2,color=grid){c.strokeStyle=color;c.beginPath();c.moveTo(x1,y1);c.lineTo(x2,y2);c.stroke()}
function label(c,text,x,y,align="left",color=muted,font){c.save();c.textAlign=align;c.fillStyle=color;if(font)c.font=font;c.fillText(text,x,y);c.restore()}
function domain(a){let l=Math.min(...a),h=Math.max(...a),p=(h-l)*.07||.1;return [l-p,h+p]}
function axis(c,x0,x1,y0,y1,xMin,xMax,yMin,yMax,xLabel,yLabel){for(let i=0;i<=5;i++){let x=x0+(x1-x0)*i/5,y=y1-(y1-y0)*i/5;line(c,x0,y,x1,y);label(c,fmt(yMin+(yMax-yMin)*i/5,2),x0-7,y+4,"right");label(c,fmt(xMin+(xMax-xMin)*i/5,2),x,y1+17,"center")}line(c,x0,y0,x0,y1,muted);line(c,x0,y1,x1,y1,muted);label(c,xLabel,(x0+x1)/2,y1+34,"center",dark);c.save();c.translate(12,(y0+y1)/2);c.rotate(-Math.PI/2);label(c,yLabel,0,0,"center",dark);c.restore()}
function histPlot(){const t=canvas("histogram");if(!t)return;const {ctx:c,w,h}=t;const key=value("dist-feature"),bins=Number(value("bins")),x=values(key),s=E.stats(x),hist=E.hist(x,bins),possible=["Size","PDI"].includes(key),show=possible&&$("include-failed").checked;$("include-failed").disabled=!possible;if(!possible)$("include-failed").checked=false;$("bins-label").value=bins;
 const left=48,right=w-(show?78:15),top=17,bottom=h-42,max=Math.ceil(Math.max(...hist.counts,show?failed.length:0)/5)*5;
 axis(c,left,right,top,bottom,hist.lo,hist.hi,0,max,fields[key],"Candidate count");
 const bw=(right-left)/bins;for(let i=0;i<bins;i++){const bh=(bottom-top)*hist.counts[i]/max;c.fillStyle=teal;c.fillRect(left+i*bw+1,bottom-bh,Math.max(1,bw-2),bh)}
 if(show){line(c,right+7,top,right+7,bottom,muted);const bh=(bottom-top)*failed.length/max;c.fillStyle=rust;c.fillRect(right+21,bottom-bh,32,bh);label(c,String(failed.length),right+37,bottom-bh-5,"center",rust);label(c,"Failure",right+37,bottom+15,"center",rust);label(c,"codes",right+37,bottom+28,"center",rust)}
 $("hist-title").textContent=fields[key];$("hist-count").textContent=valid.length+" measured-success records";
 $("hist-summary").textContent="Median "+fmt(s.median,3)+" · Range "+fmt(s.min,3)+"–"+fmt(s.max,3)+". "+(show?"The orange bar shows 43 failure codes separately; these are not observations in the histogram.":"43 quality failures excluded.");
 $("hist-code").textContent=JSON.stringify(key);$("hist-code-bins").textContent=bins;
}
function scatterPlot(){const t=canvas("scatter");if(!t)return;const {ctx:c,w,h,el}=t, kx=value("scatter-x"),ky=value("scatter-y"),x=values(kx),y=values(ky),r=E.relation(x,y),dx=domain(x),dy=domain(y);const l=52,rr=w-16,top=18,b=h-44;const px=v=>l+(v-dx[0])/(dx[1]-dx[0])*(rr-l),py=v=>b-(v-dy[0])/(dy[1]-dy[0])*(b-top);
 axis(c,l,rr,top,b,...dx,...dy,fields[kx],fields[ky]);c.save();c.beginPath();c.rect(l,top,rr-l,b-top);c.clip();
 if($("trend").checked&&r.slope!==null){c.setLineDash([5,4]);line(c,px(dx[0]),py(r.slope*dx[0]+r.intercept),px(dx[1]),py(r.slope*dx[1]+r.intercept),rust);c.setLineDash([])}
 const group=value("group")==="iteration";for(let i=0;i<x.length;i++){const iter=valid[i].iteration;c.fillStyle=group?`hsl(${192-iter*13},49%,43%)`:teal;c.globalAlpha=.64;c.beginPath();c.arc(px(x[i]),py(y[i]),3.4,0,Math.PI*2);c.fill()}c.restore();
 if(group){for(let i=0;i<=10;i++){c.fillStyle=`hsl(${192-i*13},49%,43%)`;c.fillRect(rr-99+i*9,3,8,6)}label(c,"0",rr-100,17,"left");label(c,"10",rr,17,"right")}
 $("corr").textContent="Pearson r = "+fmt(r.r,3);$("scatter-summary").textContent=valid.length+" paired successful records. "+(kx===ky?"Identical variables correlate perfectly when nonconstant. ":r.r===null?"Correlation is undefined for a constant variable. ":"Pearson r = "+fmt(r.r,3)+". ")+(group?"Colour runs from iteration 0 (blue) to 10 (green/yellow). ":"")+"A relationship is not a mechanistic conclusion.";
 $("scatter-code-x").textContent=JSON.stringify(kx);$("scatter-code-y").textContent=JSON.stringify(ky);$("corr-code").textContent=[kx,ky].map(k=>JSON.stringify(k)).join(", ");
 el.onpointermove=e=>{const rect=el.getBoundingClientRect(),mx=e.clientX-rect.left,my=e.clientY-rect.top;let j=-1,best=100;for(let i=0;i<x.length;i++){let q=(mx-px(x[i]))**2+(my-py(y[i]))**2;if(q<best){j=i;best=q}}el.title=j>=0?`Candidate ${valid[j].trial_index}: ${fmt(x[j],3)}, ${fmt(y[j],3)}; iteration ${valid[j].iteration}`:""}
}
function scalingPlot(){const t=canvas("scaleChart");if(!t)return;const {ctx:c,w,h}=t,ka=value("scale-a"),kb=value("scale-b"),m=document.querySelector('[name="scaling"]:checked').value,a=E.scale(values(ka),m),b=E.scale(values(kb),m),sa=E.stats(a),sb=E.stats(b),[lo,hi]=domain([...a,...b]),left=15,right=w-18,top=18,bottom=h-38,px=v=>left+(v-lo)/(hi-lo)*(right-left);
 for(let i=0;i<=5;i++){const x=left+(right-left)*i/5;line(c,x,top,x,bottom);label(c,fmt(lo+(hi-lo)*i/5,2),x,bottom+17,"center")}line(c,left,bottom,right,bottom,muted);
 const arrs=[[a,sa,ka,teal,67],[b,sb,kb,rust,157]];
 for(const [v,s,k,col,y] of arrs){label(c,fields[k],left,y-29,"left",dark,"600 12px -apple-system,BlinkMacSystemFont,Segoe UI,Arial");for(let i=0;i<v.length;i++){c.globalAlpha=.25;c.fillStyle=col;c.beginPath();c.arc(px(v[i]),y+((i*37)%31-15),2,0,Math.PI*2);c.fill()}c.globalAlpha=1;line(c,px(s.min),y,px(s.max),y,col);line(c,px(s.min),y-9,px(s.min),y+9,col);line(c,px(s.max),y-9,px(s.max),y+9,col);c.fillStyle=col;c.globalAlpha=.18;c.fillRect(px(s.q1),y-12,Math.max(1,px(s.q3)-px(s.q1)),24);c.globalAlpha=1;c.strokeStyle=col;c.strokeRect(px(s.q1),y-12,Math.max(1,px(s.q3)-px(s.q1)),24);line(c,px(s.median),y-12,px(s.median),y+12,col)}
 label(c,m==="raw"?"Numeric value (original units differ)":"Transformed value",(left+right)/2,bottom+34,"center",dark);
 const title={raw:"Raw values on a shared axis",standard:"Standardized values",minmax:"Min–max scaled values",robust:"Robust scaled values"};
 const expl={raw:"Raw values preserve units, but Euclidean distances can be dominated by variables with larger numerical scales.",standard:"Standardization subtracts the mean and divides by the population standard deviation. A nonconstant feature has mean zero and standard deviation one.",minmax:"Min–max scaling maps the observed minimum and maximum to 0 and 1. A single extreme observation can compress the rest.",robust:"Robust scaling subtracts the median and divides by the interquartile range, reducing the effect of extreme values on the scaling parameters."};
 const klass={standard:"StandardScaler",minmax:"MinMaxScaler",robust:"RobustScaler"};
 $("scale-title").textContent=title[m];$("scale-summary").textContent="Box: interquartile range; line: median; whiskers: full range; dots: individual observations.";
 $("scaling-explainer").textContent=expl[m];
 $("scale-stats").replaceChildren(...[[ka,sa],[kb,sb]].map(([k,s])=>{const tr=document.createElement("tr");for(const v of [fields[k],fmt(s.mean,3),fmt(s.sd,3),fmt(s.median,3),fmt(s.iqr,3)]){const td=document.createElement("td");td.textContent=v;tr.append(td)}return tr}));
 const pair=JSON.stringify([ka,kb]);$("scale-code").textContent=m==="raw"?`X = valid[${pair}]\nX_scaled = X.copy()`:`from sklearn.preprocessing import ${klass[m]}\nX_scaled = ${klass[m]}().fit_transform(valid[${pair}])`;
}
function drawActive(){if($("eda-lesson").hidden)return;if(demonstration==="distribution")histPlot();else if(demonstration==="relationship")scatterPlot();else scalingPlot()}
renderSchedule();renderLesson();
})();
