(async()=>{const R=__rt,G=R.G,h=G.hero,S=ms=>new Promise(r=>setTimeout(r,ms)),out={};
out.defaultSound=R.ui.getState().sound;R.ui.getState().setSound(true);await S(4000);
const p0=R.snd.probe();Object.assign(out,{state:p0.state,master:p0.master,bus:p0.bus,music:p0.music,bed:p0.bed,len:p0.len});
const st=()=>{const p=R.snd.probe().plays;return (p.stone||0)+(p.wood||0)};
let a=st();G.keys.add('KeyW');await S(3000);G.keys.delete('KeyW');out.stepsKeys3s=st()-a;await S(600);
a=st();R.ui.setState({joy:{x:0,y:-1,mag:1}});await S(3000);R.ui.setState({joy:{x:0,y:0,mag:0}});out.stepsJoy3s=st()-a;await S(600);
a=st();try{R.walkTo(h.x+5,h.y+5)}catch(e){out.walkErr=String(e)}await S(3000);out.stepsTap3s=st()-a;
const pp=()=>R.snd.probe().plays.pop||0;a=pp();G.shift=true;await S(1500);G.shift=false;out.popOnMount=pp()-a;
out.plays=R.snd.probe().plays;out.decoded=R.snd.decoded();return JSON.stringify(out)})()
