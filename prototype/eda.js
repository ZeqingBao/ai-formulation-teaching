/* Numerical functions used by the teaching plots. No external libraries. */
(function(root){
  const mean=x=>x.reduce((a,b)=>a+b,0)/x.length;
  const quantile=(x,q)=>{const a=x.slice().sort((a,b)=>a-b),p=(a.length-1)*q,i=Math.floor(p);return a[i]+(a[Math.min(i+1,a.length-1)]-a[i])*(p-i)};
  const stats=x=>{const m=mean(x),q1=quantile(x,.25),q3=quantile(x,.75);return {mean:m,sd:Math.sqrt(mean(x.map(v=>(v-m)**2))),median:quantile(x,.5),q1,q3,iqr:q3-q1,min:Math.min(...x),max:Math.max(...x)}};
  const scale=(x,method)=>{const s=stats(x);if(method==='standard') return x.map(v=>(v-s.mean)/(s.sd||1));if(method==='minmax')return x.map(v=>(v-s.min)/((s.max-s.min)||1));if(method==='robust')return x.map(v=>(v-s.median)/(s.iqr||1));return x.slice()};
  function hist(x,bins){const lo=Math.min(...x),max=Math.max(...x),hi=max===lo?lo+1:max,w=(hi-lo)/bins;const counts=Array(bins).fill(0);for(const v of x)counts[Math.max(0,Math.min(bins-1,Math.floor((v-lo)/w))) ]++;return {lo,hi,w,counts}}
  function relation(x,y){const a=stats(x),b=stats(y),cov=mean(x.map((v,i)=>(v-a.mean)*(y[i]-b.mean)));return {r:a.sd&&b.sd?cov/(a.sd*b.sd):null,slope:a.sd?cov/(a.sd*a.sd):null,intercept:a.sd?b.mean-cov/(a.sd*a.sd)*a.mean:null}}
  const api={mean,quantile,stats,scale,hist,relation};
  if(typeof module!=='undefined')module.exports=api;else root.EDA=api;
})(typeof window!=='undefined'?window:globalThis);
