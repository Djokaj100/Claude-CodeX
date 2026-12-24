const {chromium}=require('playwright'); const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
const dir=process.argv[2]; const srv=require('http').createServer((q,r)=>{const f=path.join(dir,decodeURIComponent(q.url.split('?')[0]));require('fs').readFile(f,(e,d)=>{if(e){r.statusCode=404;r.end();return;}r.end(d);});}).listen(8765);
await p.goto('http://localhost:8765/index.html'); await p.waitForTimeout(25000);
const res=await p.evaluate(async()=>{const tl=window.__timelines.main, D=window.__DATA, B=D.B; const out=[]; const prev={}; const R=e=>e.getBoundingClientRect();
 const ov=(a,b)=>!(a.right<b.left||b.right<a.left||a.bottom<b.top||b.bottom<a.top);
 const outroT=D.SEG[D.SEG.length-1].start;
 for(let t=0;t<D.DUR;t+=0.25){tl.seek(t,false); window.__mapDraw(t);
  const L=B.map((b,i)=>{const e=document.getElementById('L'+i);const c=e.firstElementChild;return {i,op:+e.style.opacity||0,r:R(c)};});
  const act=B.findIndex(b=>t>=b.seg&&t<b.end);
  const vis=L.filter(x=>x.op>0.5);
  for(let a=0;a<vis.length;a++)for(let c=a+1;c<vis.length;c++) if(ov(vis[a].r,vis[c].r)) out.push(['logo-logo',t.toFixed(2),B[vis[a].i].name,B[vis[c].i].name]);
  if(act>=0){const A=L[act]; if(A.op>0.5){
    for(const el of document.querySelectorAll('.card,.pt')){const st=getComputedStyle(el); if(+st.opacity<0.3)continue;
      const kids=el.classList.contains('pt')?[...el.querySelectorAll('.pi,.rl')].filter(k=>+getComputedStyle(k).opacity>0.3):[el];
      for(const k of kids){let r=R(k); if(k===el&&el.classList.contains('card')) r={left:r.left-46,right:r.right+20,top:r.top-26,bottom:r.bottom+26}; if(ov(A.r,r)) out.push(['logo-'+(el.classList.contains('pt')?'proizvod':'kartica'),t.toFixed(2),B[act].name]);}}}}
  if(t<outroT) for(const x of L){ const cx=(x.r.left+x.r.right)/2, cy=(x.r.top+x.r.bottom)/2, on=cx>0&&cx<1920&&cy>0&&cy<1080; if(on && prev[x.i]>0.3 && x.op<0.12 && x.i!==act) out.push(['nestaje',t.toFixed(2),B[x.i].name]); if(on) prev[x.i]=Math.max(prev[x.i]||0,x.op); else prev[x.i]=0;}
 } return out;});
const agg={}; for(const r of res){const k=r[0]+' | '+r.slice(2).join(' / '); (agg[k]=agg[k]||[]).push(r[1]);}
for(const [k,v] of Object.entries(agg)) console.log(k,'  @',v.slice(0,4).join(','),v.length>4?`(+${v.length-4})`:'');
console.log('ukupno',res.length); await b.close(); srv.close();})();
