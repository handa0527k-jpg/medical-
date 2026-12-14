// node lm.js render unit out.png '{"ids":[...],"reg":[0,1],"views":[...]}'
// node lm.js pick unit picks.json out.json   picks: [{t,ids,reg,view,x,y}]
// node lm.js verify unit pts.json out.png '{"ids":[],"reg":[],"views":[]}'
const {chromium}=require('playwright');const fs=require('fs');const {execFileSync}=require('child_process');
const S='/tmp/claude-0/s/745602630672/scratchpad/b3/';
(async()=>{const [cmd,unit,a1,a2,a3]=process.argv.slice(2);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:800,height:800}});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8765/harness.html');await p.waitForFunction(()=>window.ready);await p.evaluate(u=>load(u),unit);
const panels=async(o,out,pts)=>{const files=[];
  for(const v of o.views){await p.evaluate(([i,v,r,h,c,z])=>show(i,v,1.06,h,r,c,z),[o.ids,v,o.reg||null,o.hl||null,o.clip??null,o.zoom||null]);
    let lab=[];if(pts){await p.evaluate(ps=>pins(ps.map(q=>[q.p,0xd01020])),pts);lab=await p.evaluate(ps=>ps.map(q=>proj(q.p)),pts);}
    const f=`${S}tmp_${v}.png`;await p.screenshot({path:f});files.push([f,v,lab]);}
  execFileSync('python3',[S+'comp.py',out,JSON.stringify(files.map(([f,v,l])=>[f,v,l])),JSON.stringify(pts?pts.map(q=>q.n):[])]);};
if(cmd==='render'){await panels(JSON.parse(a2),a1);}
if(cmd==='pick'){const P=JSON.parse(fs.readFileSync(a1));const res=[];
  for(const q of P){await p.evaluate(([i,v,r,c,z])=>show(i,v,1.06,null,r,c,z),[q.ids,q.view,q.reg||null,q.clip??null,q.zoom||null]);const h=await p.evaluate(([x,y,o])=>pick(x,y,o),[q.x,q.y,!!q.hole]);
    if(!h)console.log('MISS',q.t);res.push({...q,hit:h});}
  fs.writeFileSync(a2,JSON.stringify(res,null,0));}
if(cmd==='verify'){const O=JSON.parse(a3);const P=JSON.parse(fs.readFileSync(a1)).filter(q=>q.hit&&O.ids.includes(q.hit.b)&&(!O.only||O.only.includes(q.i))).map((q,i)=>({p:q.hit.p,n:String(q.i??i+1)}));await panels(JSON.parse(a3),a2,P);}
await b.close();})();
