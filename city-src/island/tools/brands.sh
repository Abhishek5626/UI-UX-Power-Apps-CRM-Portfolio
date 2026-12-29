#!/bin/bash
# brands.sh <round> : live page (port 9455) framed on Starbucks + Nike on the brands island, 1440x900
R=$1; C=/c/Users/Kuki/Downloads/portfolio-studio/city-src; cd $C
URL=http://127.0.0.1:5207/city-src/island/index.html
PROF=$(cygpath -w $C/final/tmp_chrome_9455)
CP=$(powershell -NoProfile -Command "(Start-Process -FilePath 'C:\Program Files\Google\Chrome\Application\chrome.exe' -ArgumentList '--headless=new','--remote-debugging-port=9455','--user-data-dir=$PROF','--mute-audio','--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--disable-background-timer-throttling','--disable-renderer-backgrounding','--no-first-run','about:blank' -PassThru).Id" | tr -d '\r'); sleep 4
F(){ echo "e:(()=>{const R=__rt,i=R.world().islands[3];R.G.view='world';R.G.follow=false;R.G.glide={t:[i.c[0]+($1),i.top+3,-(i.c[1]+($2))],dist:30,ms:600};return i.name})()"; }
CDP_PORT=9455 node island/refshot.mjs final/parity/raw_kit/brands_$R 1440x900 about:blank "g:$URL" w:9000 "c:look around" w:2500 "$(F -11.4 5.6)" w:2500 s:starbucks "$(F 8.3 5.6)" w:2500 s:nike 2>&1 | tail -3
taskkill //PID $CP //T //F > /dev/null 2>&1
