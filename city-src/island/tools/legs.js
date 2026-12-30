(async()=>{const R=__rt,G=R.G,h=G.hero,S=ms=>new Promise(r=>setTimeout(r,ms));const v=new R.scene.position.constructor();
const bones=[];R.scene.traverse(o=>{if(o.isBone&&/foot/i.test(o.name))bones.push(o)});
const names=[...new Set(bones.map(b=>b.name))].slice(0,4);
const f=bones.find(b=>/foot.?l|l.?foot|footl/i.test(b.name))||bones[0];
async function samp(ms){const ys=[];const t0=performance.now();while(performance.now()-t0<ms){await S(30);f.getWorldPosition(v);ys.push(v.y)}return (Math.max(...ys)-Math.min(...ys)).toFixed(3)}
const idle=await samp(800);G.keys.add('KeyW');await S(400);const walk=await samp(1200);G.keys.delete('KeyW');
return `bones ${bones.length} ${names} | foot lift idle ${idle} walk ${walk}`})()
