#!/bin/bash
# walkprobe.sh : headless live page on port 9455; south-start teleport test + 5 s WASD walks from spawn
C=/c/Users/Kuki/Downloads/portfolio-studio/city-src; cd $C
URL=http://127.0.0.1:5207/city-src/island/index.html
PROF=$(cygpath -w $C/final/tmp_chrome_9455)
CP=$(powershell -NoProfile -Command "(Start-Process -FilePath 'C:\Program Files\Google\Chrome\Application\chrome.exe' -ArgumentList '--headless=new','--remote-debugging-port=9455','--user-data-dir=$PROF','--mute-audio','--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--disable-background-timer-throttling','--disable-renderer-backgrounding','--no-first-run','about:blank' -PassThru).Id" | tr -d '\r'); sleep 4
P='(()=>{const h=__rt.G.hero;return [h.x,h.y,h.z].map(v=>v.toFixed(2)).join(",")+" g"+h.grounded})()'
SP="e:(()=>{const h=__rt.G.hero;h.x=window.__sp[0];h.y=window.__sp[1];h.z=window.__sp[2];h.vx=h.vy=0;return 1})()"
ARGS=("g:$URL" w:9000 "e:(()=>{const h=__rt.G.hero;window.__sp=[h.x,h.y,h.z];return 'spawn '+$P})()" "e:(async()=>{const u=n=>performance.getEntriesByType('resource').map(e=>e.name).find(x=>x.includes('/src/'+n));const S=await import(u('store.ts')),P=await import(u('path.ts'));const I=__rt.world().islands[0];window.__I=[I.c,I.top,I.r||I.rad||Object.keys(I).join('/')];return [[-56.6,10.5],[-56.6,13.5],[-42.8,-0.3],[-42.8,2.7],[-53.6,13.5],[-56.6,11.5],[-56.6,12.5],[-42.8,0.7],[-42.8,1.5]].map(([x,y])=>x+','+y+' f='+S.floorAt(x,y)+' w='+P.walkable(x,y)).join(' | ')+' isl0 '+JSON.stringify(window.__I)})()" "e:$(cat island/tools/walk.js)" "e:'after walk.js '+$P" "c:look around" w:2500 "e:'phase '+__rt.ui.getState().phase")
for k in KeyW KeyA KeyS KeyD; do ARGS+=("$SP" w:800 "e:'$k from '+$P" "D:$k" w:5000 "U:$k" w:400 "e:'$k to '+$P"); done
CDP_PORT=9455 node island/refshot.mjs final/parity/raw_kit/walkprobe 1440x900 about:blank "${ARGS[@]}" 2>&1 | grep -v "^shot\|^click"
taskkill //PID $CP //T //F > /dev/null 2>&1
