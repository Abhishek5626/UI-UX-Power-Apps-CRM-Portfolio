(async()=>{const R=__rt,G=R.G,h=G.hero,S=ms=>new Promise(r=>setTimeout(r,ms));
async function run(key,ride,ms){h.vx=h.vy=0;G.shift=ride;await S(300);G.keys.add(key);let mx=0,drops=0,last=0,t0=performance.now();const s0=[h.x,h.y];
 while(performance.now()-t0<ms){await S(50);const s=h.speed;mx=Math.max(mx,s);if(last-s>1.5){drops++;let b=null,bd=1e9;for(const c of R.world().colliders){const d=Math.max(Math.abs(h.x-c[0])-c[3],Math.abs(h.y-c[1])-c[4]);if(d<bd){bd=d;b=c}}hits.push(`${key[3]}${ride?'R':''} sp${last.toFixed(1)}->${s.toFixed(1)} pos${h.x.toFixed(1)},${h.y.toFixed(1)} ${b[3]}x${b[4]}@${b[0]},${b[1]} gap${bd.toFixed(2)} floor${(R.G.hero.z).toFixed(1)}`)}last=s;}
 G.keys.delete(key);G.shift=false;await S(700);return `${key}${ride?'+ride':''} max ${mx.toFixed(1)} drops ${drops} moved ${Math.hypot(h.x-s0[0],h.y-s0[1]).toFixed(1)}`}
const sp=[h.x,h.y,h.z],res=[],hits=[];
for(const k of ['KeyW','KeyD','KeyS','KeyA']){h.x=sp[0];h.y=sp[1];h.z=sp[2];res.push(await run(k,false,2500));}
for(const k of ['KeyW','KeyD','KeyA']){h.x=sp[0];h.y=sp[1];h.z=sp[2];res.push(await run(k,true,4000));}
return res.join(' | ')+' HITS '+[...new Set(hits)].join(' ; ')+' fps '+R.stats.fps})()
