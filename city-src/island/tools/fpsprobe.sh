#!/bin/bash
# fpsprobe.sh : headless Chrome (muted) on our island, desktop + phone, prints window.__rt.stats.fps after load and after "look around"
P=${P:-9468}; C=/c/Users/Kuki/Downloads/portfolio-studio/city-src; cd $C
U=${OURS:-http://127.0.0.1:5207/city-src/island/index.html}; PROF=$(cygpath -w $C/final/tmp_chrome_$P)
CP=$(powershell -NoProfile -Command "(Start-Process -FilePath 'C:\Program Files\Google\Chrome\Application\chrome.exe' -ArgumentList '--headless=new','--remote-debugging-port=$P','--user-data-dir=$PROF','--mute-audio','--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--disable-background-timer-throttling','--disable-renderer-backgrounding','--no-first-run','about:blank' -PassThru).Id" | tr -d '\r'); sleep 4
for sz in 1440x900 390x844; do
  CDP_PORT=$P DPR=2 node island/refshot.mjs final/tmp_fps $sz about:blank "g:$U" w:12000 "e:'$sz load fps '+window.__rt?.stats?.fps" "c:look around" w:5000 "e:'$sz look fps '+window.__rt?.stats?.fps" 2>&1 | grep fps
done
taskkill //PID $CP //T //F > /dev/null 2>&1
