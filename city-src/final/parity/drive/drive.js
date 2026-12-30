(async()=>{const R=__rt,G=R.G,h=G.hero,S=ms=>new Promise(r=>setTimeout(r,ms)),W=R.world(),RT=__ROUTES__;
const segd=(x,y,a,b)=>{const dx=b[0]-a[0],dy=b[1]-a[1],L=dx*dx+dy*dy||1;let t=((x-a[0])*dx+(y-a[1])*dy)/L;t=Math.max(0,Math.min(1,t));return Math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)};
const near=(x,y)=>{let b=null,bd=1e9;for(const c of W.colliders){const d=Math.max(Math.abs(x-c[0])-c[3],Math.abs(y-c[1])-c[4]);if(d<bd){bd=d;b=c}}return [bd,b]};
try{R.ui.getState().set({ride:true})}catch(e){} G.shift=true; const out=[];
for(const r of RT){const p=r.pts;h.x=p[0][0];h.y=p[0][1];h.vx=h.vy=0;h.yaw=Math.atan2(p[1][0]-p[0][0],p[1][1]-p[0][1]);await S(400);
 h.x=p[0][0];h.y=p[0][1];G.path=p.map(q=>[q[0],q[1]]);G.path.unshift([h.x,h.y]);G.follow=true;
 let L=0;for(let i=1;i<p.length;i++)L+=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);
 const t0=performance.now(),hist=[],ev=[];let mx=0,dev=0,stop=0;
 while(G.path&&performance.now()-t0<(L/4+8)*1000){await S(50);const s=h.speed;mx=Math.max(mx,s);hist.push(s);if(hist.length>12)hist.shift();
  let dv=1e9;for(let i=1;i<p.length;i++)dv=Math.min(dv,segd(h.x,h.y,p[i-1],p[i]));dev=Math.max(dev,dv);
  const ref=Math.max(...hist),dEnd=Math.hypot(h.x-p[p.length-1][0],h.y-p[p.length-1][1]);
  let dV=1e9;for(let i=1;i<p.length-1;i++)dV=Math.min(dV,Math.hypot(h.x-p[i][0],h.y-p[i][1]));
  if(ref>4&&s<0.7*ref&&dEnd>3){const [g,c]=near(h.x,h.y);ev.push(`${s.toFixed(1)}/${ref.toFixed(1)}@${h.x.toFixed(1)},${h.y.toFixed(1)} z${h.z.toFixed(2)} dev${dv.toFixed(2)} corner${dV.toFixed(1)} col${c?c[0]+','+c[1]+' '+c[3]+'x'+c[4]+' '+c[7]:''} gap${g.toFixed(2)}`);hist.length=0}
 }
 const end=p[p.length-1],miss=Math.hypot(h.x-end[0],h.y-end[1]);
 out.push(`${r.name} L${L.toFixed(0)} max${mx.toFixed(1)} t${((performance.now()-t0)/1000).toFixed(1)} miss${miss.toFixed(1)} dev${dev.toFixed(2)} drops${ev.length}${ev.length?' :: '+ev.join(' ; '):''}`)}
G.shift=false;window.__drv=out.join("\n")+"\nfps "+R.stats.fps;return out.join('\n')+'\nfps '+R.stats.fps})()
