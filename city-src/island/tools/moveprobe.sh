#!/bin/bash
# moveprobe.sh: headless (muted) live page; walk + ride 4 directions from spawn, max speed, speed drops (snags), distance
C=/c/Users/Kuki/Downloads/portfolio-studio/city-src; cd $C
URL=http://127.0.0.1:5207/city-src/island/index.html
PROF=$(cygpath -w $C/final/tmp_chrome_9456)
CP=$(powershell -NoProfile -Command "(Start-Process -FilePath 'C:\Program Files\Google\Chrome\Application\chrome.exe' -ArgumentList '--headless=new','--remote-debugging-port=9456','--user-data-dir=$PROF','--mute-audio','--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--disable-background-timer-throttling','--disable-renderer-backgrounding','--no-first-run','about:blank' -PassThru).Id" | tr -d '\r'); sleep 4
CDP_PORT=9456 node island/refshot.mjs final/parity/raw_kit/moveprobe 1440x900 about:blank "g:$URL" w:9000 "c:look around" w:1500 "e:$(cat island/tools/moveprobe.js)" 2>&1 | grep -v "^shot\|^click" | tail -5
taskkill //PID $CP //T //F > /dev/null 2>&1
