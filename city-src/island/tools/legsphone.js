(async()=>{const R=__rt,h=R.G.hero,S=ms=>new Promise(r=>setTimeout(r,ms));const v=new R.scene.position.constructor();let f;R.scene.traverse(o=>{if(o.isBone&&o.name==='foot_l')f=o});
const ys=[],sp=[];const t0=performance.now();while(performance.now()-t0<1500){await S(30);f.getWorldPosition(v);ys.push(v.y);sp.push(h.speed)}
return `phone tap-walk: foot lift ${(Math.max(...ys)-Math.min(...ys)).toFixed(3)} max speed ${Math.max(...sp).toFixed(1)} path ${!!R.G.path} fps ${R.stats.fps}`})()
