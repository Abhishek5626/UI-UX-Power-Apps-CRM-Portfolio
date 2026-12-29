(async()=>{const R=__rt,W=R.world(),i=W.islands[0],G=R.G,out=[];
const T=[['tree',-11.6,3.0],['lantern',-0.6,-4.4],['jars',2.2,-7.8]];
for(const [n,lx,ly] of T){
 let best=null,bd=1e9;for(const c of W.colliders){const d=Math.hypot(c[0]-lx,c[1]-ly),d2=Math.hypot(c[0]-(i.c[0]+lx),c[1]-(i.c[1]+ly));const m=Math.min(d,d2);if(m<bd){bd=m;best=c}}
 const gx=best[0],gy=best[1];
 for(const [dx,dy] of [[0,-3],[3,0]]){G.hero.x=gx+dx;G.hero.y=gy+dy;await new Promise(r=>setTimeout(r,600));const s0=[G.hero.x,G.hero.y];G.path=[[G.hero.x,G.hero.y],[gx,gy]];G.follow=true;G.view="hero";
  await new Promise(r=>setTimeout(r,5000));
  const ex=Math.abs(G.hero.x-gx)-best[3],ey=Math.abs(G.hero.y-gy)-best[4];
  out.push(`${n} col@${gx.toFixed(1)},${gy.toFixed(1)} half ${best[3].toFixed(2)}x${best[4].toFixed(2)} from ${s0.map(v=>v.toFixed(1))}: hero ${G.hero.x.toFixed(2)},${G.hero.y.toFixed(2)} gap ${Math.max(ex,ey).toFixed(2)} ${Math.max(ex,ey)>0?'BLOCKED':'INSIDE'}`);}
}
return out.join(' | ')})()
