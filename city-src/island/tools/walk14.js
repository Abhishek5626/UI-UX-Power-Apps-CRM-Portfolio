(async()=>{const R=__rt,W=R.world(),i=W.islands[0],G=R.G,out=[],z=n=>new Promise(r=>setTimeout(r,n));
const T=[['lanSW',-7.6,-7.2],['lanSE',0.6,-7.2],['lanNW',-7.6,-3.6],['lanNE',0.6,-3.6],['plantW',-5.4,-3.6],['plantE',-1.6,-3.6],['planter',-0.3,-1.6],['lan3.4',3.4,-3.8]];
for(const [n,lx,ly] of T){
 let best=null,bd=1e9;for(const c of W.colliders){const m=Math.hypot(c[0]-(i.c[0]+lx),c[1]-(i.c[1]+ly));if(m<bd){bd=m;best=c}}
 if(bd>0.6){out.push(`${n} NO COLLIDER near (nearest ${bd.toFixed(2)})`);continue}
 const gx=best[0],gy=best[1];
 for(const [dx,dy] of [[0,2.5],[2.5,0],[-2.5,0]]){G.hero.x=gx+dx;G.hero.y=gy+dy;G.hero.vx=G.hero.vy=0;await z(500);const s0=[G.hero.x,G.hero.y];G.path=[[G.hero.x,G.hero.y],[gx,gy]];G.follow=true;G.view="hero";
  await z(3500);
  const ex=Math.abs(G.hero.x-gx)-best[3],ey=Math.abs(G.hero.y-gy)-best[4],g=Math.max(ex,ey);
  out.push(`${n} [${dx},${dy}] gap ${g.toFixed(2)} ${g>0?'ok':'INSIDE'}`);}
}
const c=i.c;G.hero.x=c[0]-3.5;G.hero.y=c[1]-5;G.hero.vx=G.hero.vy=0;await z(500);G.path=[[G.hero.x,G.hero.y],[c[0]-3.5,c[1]+0.0]];await z(5000);
out.push(`steps: hero local ${(G.hero.x-c[0]).toFixed(2)},${(G.hero.y-c[1]).toFixed(2)} z ${G.hero.z.toFixed(2)}`);
G.path=[[G.hero.x,G.hero.y],[c[0]-10,c[1]+0.0],[c[0]-10,c[1]+7.5]];await z(9000);
out.push(`westlawn: hero local ${(G.hero.x-c[0]).toFixed(2)},${(G.hero.y-c[1]).toFixed(2)} z ${G.hero.z.toFixed(2)}`);
return out.join(' | ')})()
