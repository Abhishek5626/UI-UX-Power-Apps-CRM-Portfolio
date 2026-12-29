#!/bin/bash
# zoomshot.sh <tag> : desktop 1440x900 Look around, then 2 taps on the + zoom button -> final/parity/raw_kit/d_<tag>z/zoom2.jpg (for tools/measure.py)
T=$1; P=${P:-9456}; C=/c/Users/Kuki/Downloads/portfolio-studio/city-src; cd $C
URL=http://127.0.0.1:5207/city-src/island/index.html; PROF=$(cygpath -w $C/final/tmp_chrome_$P)
CP=$(powershell -NoProfile -Command "(Start-Process -FilePath 'C:\Program Files\Google\Chrome\Application\chrome.exe' -ArgumentList '--headless=new','--remote-debugging-port=$P','--user-data-dir=$PROF','--mute-audio','--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--no-first-run','about:blank' -PassThru).Id" | tr -d '\r'); sleep 4
W="t:1394,696"
CDP_PORT=$P node island/refshot.mjs final/parity/raw_kit/d_${T}z 1440x900 $URL "e:localStorage.clear(),sessionStorage.clear(),location.href" "g:$URL" w:9000 "c:look around" w:2500 "$W" w:900 "$W" w:2500 s:zoom2 2>&1 | tail -1
taskkill //PID $CP //T //F > /dev/null 2>&1
